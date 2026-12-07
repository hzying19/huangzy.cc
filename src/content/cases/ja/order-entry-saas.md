---
title: "AWS 上の AI 受注入力 SaaS"
summary: "卸売業向けの個人開発 SaaS：FAX・メールの注文 → AI で下書き → 人が確認 → CSV 出力。Cognito、SES のメール受信、CloudFront、Terraform で AWS 上に構築・稼働中。"
period: "2026-12 –"
role: "個人開発：企画・設計・バックエンド・フロントエンド・インフラ"
stack: ["Java 21", "Spring Boot", "MyBatis", "MySQL", "Redis", "React", "AWS EC2", "CloudFront", "S3", "Cognito", "SES", "ECR", "SSM", "CloudWatch", "SNS", "Terraform"]
metrics:
  - { value: "稼働中", label: "AWS 上" }
  - { value: "約 $22", label: "現在の月額" }
  - { value: "1 コマンド", label: "でデプロイ" }
order: 11
kind: cloud
---

## 何をするサービスか

日本の卸売業では、今も FAX・メール・写真で注文を受け、手で入力している会社が多くあります。このサービスは AI で注文を読み取り、商品を照合し、原本と下書きを並べて表示するので、人が素早く確認できます。結果は各卸売業者のシステムに合わせた形式の CSV で出力します。

副業として、企画からバックエンド、フロントエンド、AWS まで一人で開発しています。

*デモは面接時にお見せできます。*

## 現在の構成

[![受注入力 SaaS の現在の構成図](/diagrams/order-entry-saas-ja.svg)](/diagrams/order-entry-saas-ja.svg)

- **オリジン保護。** EC2 のセキュリティグループは CloudFront からの通信だけを許可し、Caddy は秘密のオリジンヘッダーがないリクエストを拒否します。
- **Infrastructure as Code。** ネットワーク、EC2、Cognito、SES、S3、DNS、アラームはすべて Terraform。
- **デプロイ。** スクリプト 1 つでイメージをビルドして ECR へプッシュし、SSH を使わず SSM 経由で EC2 上で起動します。フロントエンドだけの変更は無停止です。
- **監視。** CloudWatch アラーム → SNS：アクセス急増、5xx、CPU クレジット、受信メールのデッドレターキュー、ハードウェア障害時の自動復旧。
- **コスト管理。** 会社ごとの AI 呼び出し回数の日次上限を設け、画面にも表示。

## まず EC2 1 台にした理由

十分に安全な最小構成（月約 22 USD）を選び、実際の顧客向けの目標構成も文書化しました：
CloudFront → 内部 ALB → ECS Fargate、RDS、ElastiCache、GitHub Actions＋OIDC からのデプロイ（月約 110 USD）。有料ユーザーがいない段階ではコストを抑え、2 つの構成の間でアプリのコードは変わりません。

## 学んだこと

- 安全性を保てる最も安い設計から始め、移行の道筋を文書に残す。
- デモ用のロジックは通常のロジックと分け、専用のパッケージに置く。
- コストの上限は AWS の請求だけでなく、製品の中にも組み込む。
