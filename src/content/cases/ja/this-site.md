---
title: "このサイト：AWS をコードで構築"
summary: "S3 と CloudFront の静的サイトに、Java の小さなサーバーレス API。リソースはすべて Terraform、サイトのデプロイは GitHub Actions＋OIDC で長期キーなし。Lambda SnapStart で Java のコールドスタートを約 4.5 秒から 0.6 秒に短縮。ソースコードは公開しています。"
period: "2026-12 –"
role: "設計・構築・運用のすべて"
stack: ["AWS S3", "CloudFront (OAC)", "ACM", "CloudFront Functions", "API Gateway", "Lambda（Java 21・SnapStart）", "DynamoDB", "IAM", "CloudWatch", "AWS Budgets", "Terraform", "GitHub Actions (OIDC)", "AWS SDK for Java v2", "JUnit 5", "Astro"]
metrics:
  - { value: "100%", label: "Terraform で管理" }
  - { value: "0", label: "CI の長期 AWS キー" }
  - { value: "4.5 秒 → 0.6 秒", label: "SnapStart による Java のコールドスタート" }
  - { value: "< $1", label: "月額" }
order: 10
kind: cloud
---

## 目的

- 言葉だけでなく、実際に開いて確認できるものでクラウドのスキルを示す。
- 低コスト、デフォルトで安全、完全に再現可能にする。

## 構成

[![このサイトの構成図](/diagrams/this-site-ja.svg)](/diagrams/this-site-ja.svg)

## 主な判断

- **非公開 S3 バケット＋Origin Access Control。** バケットは公開せず、この CloudFront ディストリビューションだけが読めます。
- **アクセスキーではなく OIDC。** GitHub Actions は 1 つの IAM ロールの短期認証情報だけを取得します。対象はこのリポジトリの main ブランチと、必要なデプロイ操作に限定しています。
- **最小権限。** Lambda のロールは DynamoDB テーブル 1 つの読み取り・更新と、自分のログの書き込みだけができます。
- **ガードレール。** 5xx と Lambda エラーの CloudWatch アラーム、月額が小さな上限を超えたときの AWS Budgets 通知、API Gateway のスロットリング。
- **すべてコードで。** `terraform apply` 1 回で全体を作成し、コンソールでの手作業はありません。

- **API のオリジン保護。** CloudFront が秘密のヘッダーを付け、Lambda はそれがないリクエストを拒否します。API Gateway の URL を直接呼んでも使えません。
- **デプロイ前のテスト。** パイプラインで Lambda の単体テスト（JUnit 5）とサイトのビルドを実行し、失敗したらデプロイしません。

## なぜ小さな関数に Java を使ったか

正直に言えば、アクセスカウンターには Node.js や Python の方が向いています。コードは数 KB、メモリは 128 MB で足り、コールドスタートも速いからです。それでも Java を選んだのは、AWS 上の Java 開発が私の目指す仕事であり、ここのコードでそれを示したかったからです：パッケージの分割、AWS SDK for Java v2、JUnit のテスト、Maven のビルド。

Lambda で Java を使うときの代償はコールドスタートです。次のように対処しました。

- **Lambda SnapStart。** バージョンを発行すると、Lambda が初期化コードを 1 回実行して JVM のスナップショットを取り、新しい実行環境はそこから復元します。API Gateway は、常に最新のスナップショット付きバージョンを指すエイリアスを呼びます。
- **スナップショット前のプライミング。** CRaC の `beforeCheckpoint` フックで DynamoDB を 1 回読み、SDK のクラス（シリアライズ、リクエスト署名、HTTP）を読み込み・ウォームアップした状態でスナップショットに含めます。読み取りだけなので、カウントは変わりません。
- **依存を最小限に。** Netty や Apache HTTP ではなく軽量な `UrlConnectionHttpClient` を使い、フレームワークも使いません。クライアントは初期化フェーズで 1 回だけ作ります。
- **C1 コンパイラのみ**（`-XX:TieredStopAtLevel=1`）：短命な関数で JIT の負荷を減らします。

この関数での実測値（512 MB、arm64、読み取りリクエスト）：

| | 初期化 / 復元 | 最初のリクエスト | 合計 |
|---|---|---|---|
| SnapStart なし（強制コールドスタート 5 回） | 1.3〜1.6 秒 | 2.9〜3.1 秒 | 約 4.3〜4.8 秒 |
| SnapStart あり（新しい実行環境 6 回） | 0.26〜0.44 秒 | 0.23〜0.29 秒 | 約 0.5〜0.7 秒 |
| ウォーム | — | 30〜90 ms | — |

なお、ページの表示はこの API を待ちません。訪問数はページに表示せず、ブラウザのセッションごとに 1 回、ページ表示後にバックグラウンドで送るだけです。

## コスト

このアクセス量ならほぼすべて AWS の無料枠内で、月 1 USD を大きく下回ります。問題になる前に予算アラートが通知します。
