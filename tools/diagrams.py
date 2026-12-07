# Generates the architecture diagrams used by the case studies.
#   python3 tools/diagrams.py   →   public/diagrams/<name>-<lang>.svg
#
# Rules (same as the other projects):
# - Arrows follow the request / data flow.
# - Lines are straight segments, they don't cross, and labels never sit on a line.
# - Each SVG carries its own light/dark colours (prefers-color-scheme), because pages
#   embed it with <img> and page CSS can't reach inside.
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "public" / "diagrams"
LANGS = ("ja", "en")

STYLE = """
<style>
  text { font-family: system-ui, -apple-system, "Segoe UI", "Hiragino Sans", "Noto Sans JP", sans-serif; fill: #1a2230; }
  .bg { fill: #ffffff; }
  .box { fill: #ffffff; stroke: #c3cad4; stroke-width: 1.5; }
  .hl { fill: #e8eef7; stroke: #1f4e8c; stroke-width: 2; }
  .grp { fill: none; stroke: #aab3bf; stroke-width: 1.5; stroke-dasharray: 7 5; }
  .zone { fill: #f4f6f9; stroke: none; }
  .ln { fill: none; stroke: #7d8794; stroke-width: 1.8; }
  .dash { stroke-dasharray: 6 5; }
  .ah { fill: #7d8794; }
  .t { font-size: 16px; font-weight: 700; }
  .s { font-size: 13px; fill: #5a6577; }
  .lb { font-size: 13px; fill: #3d4654; }
  .gl { font-size: 13px; font-weight: 700; fill: #5a6577; }
  .ti { font-size: 18px; font-weight: 700; }
  @media (prefers-color-scheme: dark) {
    text { fill: #e6eaf0; }
    .bg { fill: #0f141b; }
    .box { fill: #161d27; stroke: #35404f; }
    .hl { fill: #1a2738; stroke: #7fb0f0; }
    .grp { stroke: #4a5566; }
    .zone { fill: #141a23; }
    .ln { stroke: #8e99a8; }
    .ah { fill: #8e99a8; }
    .s, .gl { fill: #9aa5b4; }
    .lb { fill: #c3cad4; }
  }
</style>
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class D:
    def __init__(self, lang, w, h, title):
        self.lang, self.w, self.h = lang, w, h
        self.items = []
        self.title = self.tr(title)

    def tr(self, v):
        if isinstance(v, str):
            return v
        return v[0] if self.lang == "ja" else v[1]

    # A box with a bold title and smaller lines under it.
    def box(self, x, y, w, h, title, sub=(), hl=False):
        self.items.append(f'<rect class="{"hl" if hl else "box"}" x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>')
        lines = [self.tr(title)] + [self.tr(s) for s in sub]
        total = 20 + 18 * (len(lines) - 1)
        y0 = y + (h - total) / 2 + 15
        for k, s in enumerate(lines):
            cls = "t" if k == 0 else "s"
            yy = y0 if k == 0 else y0 + 6 + 18 * k
            self.items.append(f'<text class="{cls}" x="{x + w / 2}" y="{yy}" text-anchor="middle">{esc(s)}</text>')

    # Dashed group frame with a label in its top-left (or bottom-right) corner.
    def group(self, x, y, w, h, label, corner="tl"):
        self.items.append(f'<rect class="grp" x="{x}" y="{y}" width="{w}" height="{h}" rx="12"/>')
        lb = esc(self.tr(label))
        if corner == "tl":
            self.items.append(f'<text class="gl" x="{x + 12}" y="{y + 20}">{lb}</text>')
        elif corner == "tr":
            self.items.append(f'<text class="gl" x="{x + w - 12}" y="{y + 20}" text-anchor="end">{lb}</text>')
        else:
            self.items.append(f'<text class="gl" x="{x + w - 12}" y="{y + h - 10}" text-anchor="end">{lb}</text>')

    def zone(self, x, y, w, h):
        self.items.append(f'<rect class="zone" x="{x}" y="{y}" width="{w}" height="{h}" rx="12"/>')

    def text(self, x, y, s, cls="lb", anchor="start"):
        for k, part in enumerate(self.tr(s).split("|")):
            self.items.append(f'<text class="{cls}" x="{x}" y="{y + k * 17}" text-anchor="{anchor}">{esc(part)}</text>')

    # Polyline with an arrow head at the end (and optionally at the start).
    def arrow(self, pts, label=None, lx=0, ly=0, dash=False, both=False, anchor="start"):
        d = " ".join(f"{x},{y}" for x, y in pts)
        cls = "ln dash" if dash else "ln"
        ms = ' marker-start="url(#s)"' if both else ""
        self.items.append(f'<polyline class="{cls}" points="{d}" marker-end="url(#e)"{ms}/>')
        if label:
            self.text(lx, ly, label, anchor=anchor)

    def svg(self):
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
            f'role="img" aria-label="{esc(self.title)}">'
            f"<title>{esc(self.title)}</title>{STYLE}"
            '<defs>'
            '<marker id="e" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path class="ah" d="M0,0 L10,5 L0,10 z"/></marker>'
            '<marker id="s" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path class="ah" d="M10,0 L0,5 L10,10 z"/></marker>'
            '</defs>'
            f'<rect class="bg" width="{self.w}" height="{self.h}"/>'
            f'<text class="ti" x="24" y="36">{esc(self.title)}</text>'
        )
        return head + "".join(self.items) + "</svg>\n"


# ───────────────────────── this site ─────────────────────────
def this_site(lang):
    d = D(lang, 900, 790, ("huangzy.cc の構成", "How huangzy.cc is built"))
    d.box(40, 70, 220, 64, ("ブラウザ", "Browser"))
    d.box(320, 70, 260, 64, "Cloudflare DNS", [("DNS のみ（プロキシなし）", "DNS only (no proxy)")])
    d.arrow([(260, 102), (312, 102)], ("名前解決", "lookup"), 262, 92)

    d.group(20, 170, 860, 150, ("グローバル（エッジ）", "Global (edge)"), corner="tr")
    d.box(40, 200, 560, 100, "CloudFront", [
        ("ACM 証明書（us-east-1）· HTTP/2・3", "ACM cert (us-east-1) · HTTP/2 & 3"),
        ("CloudFront Function：www → apex、URL 整形", "CloudFront Function: www → apex, clean URLs"),
        ("マネージドのセキュリティヘッダー（HSTS など）", "Managed security headers (HSTS, nosniff, …)")], hl=True)
    d.arrow([(150, 134), (150, 192)], "HTTPS", 160, 168)
    d.box(640, 200, 220, 100, ("CloudWatch アラーム", "CloudWatch alarms"), [("5xx 率 · アクセス急増", "5xx rate · traffic spike"), ("→ SNS → メール", "→ SNS → email")])
    d.arrow([(600, 250), (632, 250)], dash=True)

    d.group(20, 350, 860, 255, ("東京リージョン（ap-northeast-1）", "Tokyo region (ap-northeast-1)"), corner="br")
    d.box(40, 390, 240, 90, "S3", [("非公開バケット · SSE-S3", "private bucket · SSE-S3"), ("静的ページ（Astro）", "static pages (Astro)")])
    d.box(330, 390, 240, 90, "API Gateway", [("HTTP API · /api/visits", "HTTP API · /api/visits"), ("5 件/秒、超過は 429", "5 req/s, then 429")])
    d.box(330, 500, 240, 64, "Lambda", [("Java 21 · SnapStart · 最小権限", "Java 21 · SnapStart · least privilege")], hl=True)
    d.box(620, 500, 240, 64, "DynamoDB", [("訪問数（アトミック ADD）", "visit count (atomic ADD)")])
    d.box(620, 390, 240, 90, ("CloudWatch Logs", "CloudWatch Logs"), [("30 日保存", "kept 30 days"), ("+ Lambda エラーのアラーム", "+ Lambda error alarm")])
    d.arrow([(160, 300), (160, 382)], ("/*（OAC 署名）", "/* (OAC signed)"), 170, 340)
    d.arrow([(450, 300), (450, 382)], ("/api/* + 秘密ヘッダー", "/api/* + secret header"), 460, 336)
    d.arrow([(450, 480), (450, 492)])
    d.arrow([(570, 545), (612, 545)])
    d.arrow([(570, 515), (595, 515), (595, 435), (612, 435)], dash=True)

    d.group(20, 635, 860, 130, ("デプロイ（長期キーなし）", "Deploy (no long-lived keys)"))
    d.box(40, 670, 220, 76, "GitHub Actions", [("main に push → テスト・ビルド", "push to main → test, build")])
    d.box(330, 670, 240, 76, "IAM role", [("OIDC · このリポジトリの main のみ", "OIDC · this repo's main only"), ("S3 同期 + キャッシュ無効化だけ", "S3 sync + invalidation only")], hl=True)
    d.box(640, 670, 220, 76, "Terraform", [("全リソースをコードで管理", "every resource as code"), ("state：S3 + ロック", "state: S3 + lock")])
    d.arrow([(260, 708), (322, 708)], "OIDC", 276, 697)
    return d


# ───────────────────────── order entry SaaS ─────────────────────────
def order_saas(lang):
    d = D(lang, 900, 640, ("AI 受注入力 SaaS の現在の構成", "AI order entry SaaS: current architecture"))
    d.box(40, 70, 220, 64, ("ブラウザ", "Browser"))
    d.box(40, 166, 220, 56, ("Cognito", "Cognito"), [("マネージドログイン", "managed login")])
    d.box(640, 70, 220, 64, ("注文メール", "Order emails"), [("FAX 転送・添付ファイル", "forwarded FAX, attachments")])
    d.arrow([(150, 134), (150, 158)], ("ログイン", "login"), 160, 152)

    d.box(320, 70, 260, 100, "CloudFront", [("静的ファイル + /api/*", "static files + /api/*"), ("オリジンへ秘密ヘッダーを付与", "adds secret origin header")], hl=True)
    d.arrow([(260, 102), (312, 102)], "HTTPS", 266, 92)

    d.group(20, 260, 860, 360, ("東京リージョン", "Tokyo region"))
    d.box(40, 300, 220, 90, "S3", [("React アプリ・紹介ページ", "React app, landing page"), ("アップロード（署名付き URL）", "uploads (presigned URLs)")])
    d.box(320, 300, 260, 150, "EC2 (t4g.small)", [
        ("SG：CloudFront からのみ", "SG: CloudFront only"),
        ("Caddy：秘密ヘッダーを確認", "Caddy: checks secret header"),
        ("Docker Compose：", "Docker Compose:"),
        ("Spring Boot · MySQL · Redis", "Spring Boot · MySQL · Redis")], hl=True)
    d.box(640, 300, 220, 90, ("SES 受信", "SES inbound"), [("→ S3 に保存", "→ stored in S3"), ("→ キュー（DLQ 付き）", "→ queue (with DLQ)")])
    d.arrow([(360, 170), (360, 242), (280, 242), (280, 345), (268, 345)])
    d.text(290, 300, ("/*", "/*"))
    d.arrow([(450, 170), (450, 292)], ("/api/*", "/api/*"), 460, 240)
    d.arrow([(750, 134), (750, 292)], ("MX", "MX"), 760, 240)
    d.arrow([(580, 345), (632, 345)], ("取得", "poll"), 590, 336)

    d.box(320, 490, 260, 64, ("AI（OpenAI 互換 API）", "AI (OpenAI-compatible API)"), [("会社ごとの日次上限", "daily limit per company")])
    d.arrow([(450, 450), (450, 482)])
    d.box(40, 490, 220, 100, ("運用", "Operations"), [("ECR + SSM でデプロイ（SSH なし）", "deploy via ECR + SSM (no SSH)"), ("Terraform で全体を管理", "all managed by Terraform")])
    d.box(640, 490, 220, 100, ("監視", "Monitoring"), [("CloudWatch → SNS → メール", "CloudWatch → SNS → email"), ("5xx · 急増 · CPU · DLQ", "5xx · spikes · CPU · DLQ"), ("障害時の自動復旧", "auto-recovery")])
    return d


# ───────────────────────── export invoice pipeline ─────────────────────────
def invoice(lang):
    d = D(lang, 900, 600, ("輸出インボイス処理：企業ごとに分割して並列実行", "Export invoices: split per company, run in parallel"))
    d.box(40, 80, 220, 76, ("管理画面", "Admin console"), [("オペレーターがバッチ作成", "operator creates a batch")])
    d.box(330, 80, 240, 76, ("データ処理サービス", "Data processing service"), [("企業ごとに 1 メッセージ", "one message per company")], hl=True)
    d.box(640, 80, 220, 76, "Kafka", [("トピック · 複数パーティション", "topic · many partitions")])
    d.arrow([(260, 118), (322, 118)])
    d.arrow([(570, 118), (632, 118)])

    d.group(20, 200, 860, 210, ("コンシューマーグループ · 本番 18 Pod", "Consumer group · 18 pods in prod"), corner="tr")
    for k, x in enumerate((40, 250, 460)):
        d.box(x, 240, 190, 150, f"Pod {k + 1}" if k < 2 else "Pod 18", [
            ("冪等チェック", "idempotency check"),
            ("インボイス生成", "generate invoices"),
            ("1 件ずつ保存", "save one by one"),
            ("合計を 1 回書く", "write totals once")])
    d.text(447, 320, "…", cls="t", anchor="middle")
    d.box(670, 240, 190, 150, ("ウォッチドッグ", "Watchdog"), [("30 秒ごとハートビート", "heartbeat every 30 s"), ("30 分止まったら", "no heartbeat 30 min"), ("→ 再送", "→ send again")])
    d.arrow([(750, 156), (750, 190), (135, 190), (135, 232)])
    d.arrow([(345, 190), (345, 232)])
    d.arrow([(555, 190), (555, 232)])

    d.box(40, 470, 380, 100, "Redis", [("生成済みインボイス（gzip）→ 再開ポイント", "generated invoices (gzip) → resume point"), ("Redisson ロック（集計の書き込み）", "Redisson lock (writing totals)")])
    d.box(480, 470, 380, 100, "MySQL", [("タスク状態 · インボイス · 集計", "task state · invoices · totals"), ("バッチ関連テーブル（大量 UPDATE なし）", "batch link table (no mass UPDATE)")])
    d.arrow([(135, 390), (135, 462)])
    d.arrow([(345, 390), (345, 430), (600, 430), (600, 462)])
    d.arrow([(765, 390), (765, 462)], dash=True)
    d.text(775, 430, ("更新時刻を更新", "refreshes task time"))
    return d


# ───────────────────────── config center ─────────────────────────
def config_center(lang):
    d = D(lang, 900, 630, ("多階層の設定センター：設定は下へ、利用状況は上へ", "Multi-level config center: config flows down, usage flows up"))
    d.zone(20, 60, 860, 140)
    d.text(40, 84, ("クラウド", "Cloud"), cls="gl")
    d.box(250, 96, 400, 84, ("管理コンソール + 中央サーバー", "Console + central server"), [("リリース · ロールバック · 権限 · 利用状況", "release · rollback · permissions · usage")], hl=True)

    cols = (40, 330, 620)
    names = (("省 A のネットワーク", "Province A network"), ("省 B のネットワーク", "Province B network"), ("省 C のネットワーク", "Province C network"))
    for x, nm in zip(cols, names):
        d.group(x - 20, 250, 280, 320, nm, corner="br")
        d.box(x, 290, 240, 84, ("地域設定ノード", "Regional config node"), [("親だけを知っている", "knows only its parent")])
        d.box(x, 450, 110, 84, "App", [("SDK", "SDK")])
        d.box(x + 130, 450, 110, 84, "App", [("SDK", "SDK")])
        d.arrow([(x + 55, 374), (x + 55, 442)], dash=False)
        d.arrow([(x + 185, 442), (x + 185, 374)], dash=True)
    # node pulls from cloud (request goes up), usage report goes up too
    d.arrow([(160, 282), (160, 240), (330, 240), (330, 188)])
    d.arrow([(450, 282), (450, 188)])
    d.arrow([(740, 282), (740, 240), (570, 240), (570, 188)])
    d.text(462, 226, ("10 秒ごとに取得（RSA / SM4）", "pull every 10 s (RSA / SM4)"))
    d.text(40, 598, ("実線：アプリはロングポーリングで設定を取得（変更時すぐ応答）|点線：アプリは使用中の設定項目を報告し、各階層が親へ転送", "Solid: apps long-poll for config (answered at once on change)|Dashed: apps report which config items they use; each level forwards it up"), cls="s")
    return d


# ───────────────────────── monitoring across networks ─────────────────────────
def monitoring(lang):
    d = D(lang, 900, 470, ("中央から入れないネットワークを Prometheus で監視", "Prometheus monitoring for networks the centre can't reach"))
    d.group(20, 70, 400, 370, ("中央ネットワーク", "Central network"))
    d.group(480, 70, 400, 370, ("省のネットワーク（外向き通信のみ）", "Province network (outbound only)"))
    d.box(40, 110, 170, 70, "Prometheus", [("pull 型", "pull model")])
    d.box(230, 110, 170, 70, "Alertmanager")
    d.box(40, 230, 360, 84, ("中央エージェント", "Central agent"), [("/metrics/{topic}/{host}/{port}", "/metrics/{topic}/{host}/{port}"), ("アラートの重複を除去", "removes duplicate alerts")], hl=True)
    d.box(40, 350, 360, 70, "RocketMQ", [("省ごとのトピック · RPC メッセージ", "one topic per province · RPC messages")])
    d.box(500, 230, 360, 84, ("省エージェント", "Province agent"), [("MQ へ外向きに接続", "connects out to MQ"), ("/metrics を呼び gzip で返す", "calls /metrics, returns gzip")], hl=True)
    d.box(500, 110, 170, 70, ("アプリ・VM・DB", "Apps, VMs, DBs"), [("/metrics", "/metrics")])
    d.box(690, 110, 170, 70, ("アラート Webhook", "Alert webhook"))
    d.arrow([(125, 180), (125, 222)], "scrape", 135, 208)
    d.arrow([(315, 180), (315, 222)], "webhook", 325, 208)
    d.arrow([(220, 314), (220, 342)])
    d.arrow([(680, 314), (680, 385), (408, 385)], ("外向き接続（受信ポートなし）", "outbound connection (no inbound port)"), 520, 410)
    d.arrow([(585, 230), (585, 188)])
    d.arrow([(775, 230), (775, 188)])
    return d


# ───────────────────────── workflow engine ─────────────────────────
def workflow(lang):
    d = D(lang, 900, 560, ("ワークフローエンジン：定義からノードを組み立て、状態は DB に", "Workflow engine: build nodes from a definition, keep state in the DB"))
    d.box(40, 80, 220, 84, ("フロー定義", "Flow definition"), [("ノードと遷移（DB）", "nodes and transitions (DB)")])
    d.box(320, 70, 260, 104, ("ビルダー", "Builder"), [("種別 → NodeHandler のマップ", "type → NodeHandler map"), ("MyBatis の XMLScriptBuilder と", "same idea as MyBatis'"), ("同じ考え方", "XMLScriptBuilder")], hl=True)
    d.box(640, 80, 220, 84, ("ノードのグラフ", "Graph of nodes"), [("条件 · ループ · HTTP · MQ …", "condition · loop · HTTP · MQ …")])
    d.arrow([(260, 122), (312, 122)])
    d.arrow([(580, 122), (632, 122)])

    d.group(20, 220, 860, 130, ("全ノード共通のライフサイクル", "Same lifecycle for every node"))
    d.box(60, 260, 200, 64, "create")
    d.box(350, 260, 200, 64, "start", [("ノード固有の処理", "node's own logic")], hl=True)
    d.box(640, 260, 200, 64, "finish", [("次のノードへ", "go to next node")])
    d.arrow([(260, 292), (342, 292)])
    d.arrow([(550, 292), (632, 292)])

    d.box(60, 420, 260, 100, ("MQ ノード", "MQ node"), [("メッセージ送信後、待機", "sends a message, then waits"), ("メモリには何も持たない", "keeps nothing in memory")])
    d.box(380, 420, 200, 100, "MySQL", [("タスクインスタンス", "task instances"), ("状態 · 変数", "state · variables")])
    d.box(640, 420, 220, 100, ("コールバック", "Callback"), [("どのインスタンスでも可", "on any instance"), ("→ ノードを再構築 → finish()", "→ rebuild node → finish()")], hl=True)
    d.arrow([(320, 470), (372, 470)], ("状態保存", "save"), 326, 460)
    d.arrow([(640, 470), (588, 470)], ("読み込み", "load"), 594, 460)
    d.arrow([(750, 420), (750, 332)], dash=True)
    return d


DIAGRAMS = {
    "this-site": this_site,
    "order-entry-saas": order_saas,
    "export-invoice-pipeline": invoice,
    "multi-level-config-center": config_center,
    "observability-performance": monitoring,
    "workflow-engine": workflow,
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        for lang in LANGS:
            p = OUT / f"{name}-{lang}.svg"
            p.write_text(fn(lang).svg(), encoding="utf-8")
            print(p.relative_to(OUT.parent.parent))
