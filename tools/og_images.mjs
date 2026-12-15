// Link preview images (og:image, 1200×630) for the home/resume pages and every case study.
//   node tools/og_images.mjs   →   public/og/<home|case slug>-<ja|en>.png
// Titles and numbers come from src/i18n.ts and the case front matter, so the images
// never say anything the pages don't. Needs Node 23+ (runs the .ts file) and Chrome.
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { t } from '../src/i18n.ts';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const OUT = join(ROOT, 'public/og');
const CHROME = process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';

// The main path of each system, as [ja, en] or one string for both.
const FLOWS = {
  'this-site': ['CloudFront', 'API Gateway', 'Lambda · Java 21', 'DynamoDB'],
  'order-entry-saas': [['FAX・メール', 'FAX / email'], 'Amazon SES', 'Spring Boot + AI', 'CSV'],
  'export-invoice-pipeline': [['管理画面', 'Admin console'], 'Kafka', '18 Pods', 'MySQL / Redis'],
  'multi-level-config-center': [['クラウド', 'Cloud'], ['地域ノード', 'Regional node'], 'App SDK'],
  'observability-performance': ['Prometheus', ['中央 Agent', 'Central agent'], 'RocketMQ', ['省 Agent', 'Province agent']],
  'workflow-engine': [['フロー定義', 'Definition'], ['ビルダー', 'Builder'], ['ノード', 'Nodes'], 'MySQL'],
};
const CHIPS = ['Java', 'Spring Boot', 'Kafka', 'AWS', 'Terraform', 'Kubernetes'];

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

const CSS = `
*{box-sizing:border-box;margin:0}
html,body{width:1200px;height:630px;overflow:hidden}
body{background:#fff;color:#1a2230;font-family:system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;
  border-left:18px solid #1f4e8c;padding:56px 60px 48px 58px;display:flex;flex-direction:column}
.k{font-size:27px;font-weight:700;color:#1f4e8c}
h1{font-size:62px;line-height:1.2;letter-spacing:-.01em;margin-top:18px;text-wrap:balance;word-break:auto-phrase}
h1.name{font-size:88px}
.role{font-size:37px;font-weight:600;color:#1f4e8c;margin-top:14px}
.mid{flex:1;display:flex;align-items:center}
.flow{display:flex;align-items:center;width:100%}
.n{flex:1;text-align:center;border:3px solid #1f4e8c;background:#e8eef7;border-radius:14px;padding:20px 8px;font-size:27px;line-height:36px;font-weight:700;white-space:nowrap}
.a{flex:0 0 50px;text-align:center;font-size:34px;color:#7d8794}
.chips{display:flex;gap:14px}
.chips span{font-size:27px;font-weight:600;background:#e8eef7;color:#1f4e8c;border-radius:99px;line-height:36px;padding:9px 24px}
.m{display:flex;gap:44px}
.v{font-size:44px;font-weight:800;color:#1a2230;line-height:1.15;white-space:nowrap}
.l{font-size:22px;color:#5a6577;margin-top:4px}
.f{margin-top:26px;font-size:24px;color:#5a6577;font-weight:600}
`;

const chipsHtml = (cs) => `<div class="chips">${cs.map((c) => `<span>${esc(c)}</span>`).join('')}</div>`;
const metricsHtml = (ms) =>
  `<div class="m">${ms.map((m) => `<div><div class="v">${esc(m.value)}</div><div class="l">${esc(m.label)}</div></div>`).join('')}</div>`;

function page(lang, head, mid, metrics) {
  return `<!doctype html><html lang="${lang}"><meta charset="utf-8"><style>${CSS}</style><body>${head}<div class="mid">${mid}</div>${metricsHtml(metrics)}<div class="f">huangzy.cc</div></body></html>`;
}

function homePage(lang) {
  const s = t(lang);
  return page(
    lang,
    `<h1 class="name">${esc(s.name)}</h1><div class="role">${esc(s.role)}</div>`,
    chipsHtml(CHIPS),
    s.stats,
  );
}

function casePage(lang, slug) {
  const s = t(lang);
  const front = readFileSync(join(ROOT, `src/content/cases/${lang}/${slug}.md`), 'utf8').split('---')[1];
  const title = front.match(/^title: "(.+)"$/m)[1];
  const metrics = [...front.matchAll(/- \{ value: "(.+?)", label: "(.+?)" \}/g)].map(([, value, label]) => ({ value, label }));
  const stack = JSON.parse(front.match(/^stack: (\[.+\])$/m)[1]); // shown when a case has no flow
  const flow = (FLOWS[slug] ?? []).map((n) => esc(typeof n === 'string' ? n : n[lang === 'ja' ? 0 : 1]));
  return page(
    lang,
    `<div class="k">${esc(s.name)}</div><h1>${esc(title)}</h1>`,
    flow.length ? `<div class="flow">${flow.map((n) => `<div class="n">${n}</div>`).join('<div class="a">→</div>')}</div>` : chipsHtml(stack.slice(0, 6)),
    metrics,
  );
}

const tmp = mkdtempSync(join(tmpdir(), 'og-'));
mkdirSync(OUT, { recursive: true });
for (const lang of ['ja', 'en']) {
  const slugs = readdirSync(join(ROOT, `src/content/cases/${lang}`)).filter((f) => f.endsWith('.md')).map((f) => f.slice(0, -3));
  for (const name of ['home', ...slugs]) {
    const html = join(tmp, `${name}-${lang}.html`);
    writeFileSync(html, name === 'home' ? homePage(lang) : casePage(lang, name));
    execFileSync(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-color-profile=srgb',
      '--window-size=1200,630', `--screenshot=${join(OUT, `${name}-${lang}.png`)}`, `file://${html}`], { stdio: 'ignore' });
    console.log(`public/og/${name}-${lang}.png`);
  }
}
rmSync(tmp, { recursive: true });
