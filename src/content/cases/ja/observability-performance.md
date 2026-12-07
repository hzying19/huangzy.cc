---
title: "性能改善と、外から入れないネットワークの監視"
summary: "主要 API が 5 秒以上かかっていた問題を、Arthas のフレームグラフでボトルネック特定し QPS 30% 以上向上。Prometheus が届かないネットワークにも監視を導入しました。"
period: "2021-08 – 2022-01"
role: "性能改善と監視基盤を主導"
stack: ["Java", "Spring Boot", "Arthas", "Prometheus", "Alertmanager", "Grafana", "RocketMQ", "ClickHouse", "Elasticsearch"]
metrics:
  - { value: "+30%", label: "システム全体の QPS" }
  - { value: "-30%", label: "ディスク（ES → ClickHouse）" }
  - { value: "0", label: "件のファイアウォール変更" }
order: 4
kind: work
---

## 背景

実名納税サービスのシステムで、主要 API の応答に **5 秒以上**かかっていました。監視も十分でなく、どこで時間がかかっているか分からない状態でした。

## 性能改善

稼働中のサービスに Arthas を使ってフレームグラフを取り、ホットパスを特定して 1 つずつ改善・再計測しました。**システム全体の QPS は 30% 以上向上しました。**

## 片方向ネットワークをまたぐ監視

Prometheus・Alertmanager・Grafana は中央のネットワークにあり、アプリ・VM・DB は各省のネットワークにありました。中央から省の中へは接続できませんが、Prometheus は **pull 型**で、各ターゲットの `/metrics` を呼ぶ必要があります。

そこで、メッセージキューを挟んだ 2 つの小さなエージェントを設計・実装しました。

[![中央エージェント・RocketMQ・省エージェント経由の Prometheus スクレイプ](/diagrams/observability-performance-ja.svg)](/diagrams/observability-performance-ja.svg)

- 中央エージェントは通常のスクレイプ先に見えます：`/metrics/{省トピック}/{ホスト}/{ポート}`。
- リクエストを RPC メッセージとしてその省のトピックへ送ります。
- 省エージェントは RocketMQ へ**外向き**に接続し、自ネットワーク内の `/metrics` を呼び、gzip 圧縮して返します。
- Prometheus から見ると、普通のスクレイプと変わりません。

アラートは逆方向です。Alertmanager が中央エージェントの Webhook を呼び、重複を除いてから同じ経路で各省へ送ります。

省の追加は、エージェントを 1 つ置き、トピックを設定し、スクレイプジョブを足すだけ。**ファイアウォールの変更は不要です。**

## ログ分析

API の Top-N 分析で Elasticsearch を ClickHouse に置き換える作業にも参加しました。同じデータ量・保持期間で**ディスク使用量が 30% 減りました**。

## 学んだこと

- まず計測する。推測よりフレームグラフ。
- ネットワークを変えられないなら経路を変える。新しい部分は、ツールが既に知っている形に見せる。
- エージェントはシンプルに。転送と圧縮だけを行い、本来の仕事は Prometheus に任せる。
- デプロイのたびに経路全体をテストする。手順書の最後は、省ごとに両エージェントを通す `curl` 1 本でした。
