export type Lang = 'ja' | 'en';

export const base = (lang: Lang) => (lang === 'ja' ? '/' : '/en/');
export const caseUrl = (lang: Lang, slug: string) => `${base(lang)}cases/${slug}/`;

// Contact email is not decided yet. When it is, set both parts (split so that
// simple scrapers of the HTML source don't pick it up); empty = not shown.
export const EMAIL_USER = 'contact';
export const EMAIL_DOMAIN = 'huangzy.cc';
export const GITHUB_URL = 'https://github.com/hzying19';
export const REPO_URL = 'https://github.com/hzying19/huangzy.cc';
export const LINKEDIN_URL = 'https://www.linkedin.com/in/zhongying-huang/';

const dict = {
  ja: {
    siteTitle: '黄 忠英｜バックエンド・クラウドエンジニア',
    name: '黄 忠英',
    nameSub: 'コウ ショウエイ / Zhongying Huang',
    role: 'Java バックエンド ＆ クラウドインフラエンジニア',
    tagline:
      '15 年以上、分散システムの設計・本番運用に携わってきました。月 2 億件のデータ処理、閉域ネットワークをまたぐ基盤設計、Kubernetes 上での運用、AWS 上での個人 SaaS 構築。設計の判断と、その理由を説明できるエンジニアです。',
    location: '大阪在住・東京勤務可',
    visa: '在留資格：技術・人文知識・国際業務（2028 年 7 月まで）',
    navWork: '実績',
    navCloud: 'クラウド',
    navResume: '経歴',
    navContact: '連絡先',
    stats: [
      { value: '15+', label: '年の開発経験' },
      { value: '2 億件', label: '月間データ処理' },
      { value: '18 Pod', label: 'Kubernetes 本番' },
      { value: '+30%', label: 'QPS 改善' },
    ],
    workTitle: '主な実績',
    workLead: '本番で動いたシステムから、設計の判断が大きかったものを選びました。',
    cloudTitle: 'クラウド・インフラ',
    cloudLead: '今動いていて、確認できるもの。このサイト自体も AWS の作品です。',
    readMore: '詳しく見る',
    howBuilt: 'このサイトの作り方',
    skillsTitle: 'スキル',
    skills: [
      { k: '言語', v: 'Java 8 / 17 / 21（主力）、SQL、Python、Bash、TypeScript' },
      { k: 'バックエンド', v: 'Spring Boot / Cloud、MyBatis、Netty、Kafka、RocketMQ、Redis、MySQL、TiDB' },
      { k: 'AWS', v: 'S3、CloudFront、Lambda、API Gateway、DynamoDB、EC2、Cognito、SES、IAM、CloudWatch' },
      { k: 'IaC・CI/CD', v: 'Terraform、GitHub Actions（OIDC）、Jenkins、Docker、Kubernetes' },
      { k: '監視', v: 'Prometheus、Grafana、Arthas、ClickHouse、ELK' },
      { k: 'ネットワーク', v: 'Linux、nftables、WireGuard、Tailscale、Cloudflare Tunnel、Proxmox' },
    ],
    contactTitle: '連絡先',
    contactLead: '採用に関するご連絡は、メールまたは LinkedIn のメッセージでお願いします。',
    email: 'メール',
    langLabel: 'English',
    backHome: '← トップへ',
    period: '期間',
    myRole: '担当',
    stackLabel: '技術',
    resumeTitle: '経歴',
    experience: '職歴',
    education: '学歴',
    languages: '言語',
    languagesText: '中国語（母語）、英語（B2・業務でのやり取り可）、日本語（初級・学習中）',
    footer: 'このサイトは AWS 上に Terraform で構築しています。',
    source: 'ソースコード',
    notFound: 'ページが見つかりません。',
  },
  en: {
    siteTitle: 'Zhongying Huang | Backend & Cloud Engineer',
    name: 'Zhongying Huang',
    nameSub: '黄 忠英',
    role: 'Java Backend & Cloud Infrastructure Engineer',
    tagline:
      '15+ years designing and running distributed systems in production: a pipeline that processes 200 million records a month, platforms that work across isolated networks, services on Kubernetes, and my own SaaS on AWS. I make design decisions and can explain why.',
    location: 'Based in Osaka, open to Tokyo',
    visa: 'Visa: Engineer / Specialist in Humanities / International Services (valid until July 2028)',
    navWork: 'Work',
    navCloud: 'Cloud',
    navResume: 'Resume',
    navContact: 'Contact',
    stats: [
      { value: '15+', label: 'years of development' },
      { value: '200M', label: 'records / month' },
      { value: '18 pods', label: 'on Kubernetes in prod' },
      { value: '+30%', label: 'QPS after tuning' },
    ],
    workTitle: 'Selected work',
    workLead: 'Production systems where the design decisions mattered most.',
    cloudTitle: 'Cloud & infrastructure',
    cloudLead: 'Running today, and you can check them. This site is itself an AWS project.',
    readMore: 'Read more',
    howBuilt: 'How this site is built',
    skillsTitle: 'Skills',
    skills: [
      { k: 'Languages', v: 'Java 8 / 17 / 21 (main), SQL, Python, Bash, TypeScript' },
      { k: 'Backend', v: 'Spring Boot / Cloud, MyBatis, Netty, Kafka, RocketMQ, Redis, MySQL, TiDB' },
      { k: 'AWS', v: 'S3, CloudFront, Lambda, API Gateway, DynamoDB, EC2, Cognito, SES, IAM, CloudWatch' },
      { k: 'IaC & CI/CD', v: 'Terraform, GitHub Actions (OIDC), Jenkins, Docker, Kubernetes' },
      { k: 'Observability', v: 'Prometheus, Grafana, Arthas, ClickHouse, ELK' },
      { k: 'Networking', v: 'Linux, nftables, WireGuard, Tailscale, Cloudflare Tunnel, Proxmox' },
    ],
    contactTitle: 'Contact',
    contactLead: 'For job opportunities, please email me or send a message on LinkedIn.',
    email: 'Email',
    langLabel: '日本語',
    backHome: '← Home',
    period: 'Period',
    myRole: 'My role',
    stackLabel: 'Stack',
    resumeTitle: 'Resume',
    experience: 'Experience',
    education: 'Education',
    languages: 'Languages',
    languagesText: 'Chinese (native), English (B2, used at work), Japanese (beginner, learning)',
    footer: 'This site runs on AWS and is built with Terraform.',
    source: 'Source code',
    notFound: 'Page not found.',
  },
} as const;

export const t = (lang: Lang) => dict[lang];

export interface Job {
  company: string;
  place: string;
  period: string;
  title: string;
  stack: string;
  points: string[];
}

export const jobs: Record<Lang, Job[]> = {
  ja: [
    {
      company: '株式会社ウツギ',
      place: '日本',
      period: '2025-07 – 2026-10',
      title: 'Java エンジニア（契約社員）',
      stack: 'Java, Spring Boot, Redis, Redisson, TiDB, Prometheus, Claude Code',
      points: [
        '要件分析と技術設計。過剰発行やキャッシュブレークダウンなどのリリースリスクを洗い出し',
        '主要 API の負荷試験で 3,000 QPS を達成、Prometheus で主要指標の監視とアラートを設定',
        '既存システムの入出金ロジックを他チームの決済センターへ移行（本システム側の処理と API 呼び出しを調整、Claude Code で既存コードを分析）',
        '2026 年 10 月、取引先の業務縮小により契約満了（更新なし）',
      ],
    },
    {
      company: 'CLPS Global',
      place: '中国',
      period: '2025-06 – 2025-07',
      title: 'Java エンジニア',
      stack: 'Java, Azure',
      points: ['英語でインド・中国のチームと協力し、Azure 上のシステム障害に対応', 'タイムゾーンをまたぐ機能開発と技術検討に参加', '日本の就労ビザ取得に伴い退職'],
    },
    {
      company: '離職期間',
      place: '中国',
      period: '2024-11 – 2025-05',
      title: '家族の手術に伴う付き添い',
      stack: '',
      points: [],
    },
    {
      company: '金財互聯数据服務有限公司（方欣科技の子会社）',
      place: '中国',
      period: '2022-04 – 2024-10',
      title: 'シニア Java エンジニア',
      stack: 'Spring Cloud, Netty, Kafka, Redis, MySQL, Jenkins, Docker, Kubernetes, Nacos',
      points: [
        '主要プロジェクトのアーキテクチャ設計と技術選定、コアモジュールの開発',
        'Netty ベースの分散 HTTP 転送ゲートウェイを主担当（独自プロトコル、地域単位のクラスタ、オフヒープメモリリークの特定・修正）。本番規模：10 以上の省に 4,000 超のクライアント、1 日 3,000 万リクエスト超',
        '月 2 億件以上を処理するサブシステムを担当、Jenkins → Docker → Kubernetes でリリース',
        '本番の重大障害（DB トランザクションタイムアウト、CPU 100%、Redis データ消失）を解決',
        '新人 2 名の指導と技術面接官',
      ],
    },
    {
      company: '方欣科技有限公司',
      place: '中国',
      period: '2018-09 – 2022-03',
      title: 'シニア Java 開発エンジニア',
      stack: 'Spring Boot, Kafka, Redis, Apollo, Prometheus, Grafana, ClickHouse',
      points: [
        'システム設計と基盤コンポーネント（設定センター、ログ・メッセージ・ストレージのミドルウェア）の開発',
        '監視基盤の構築：独自の指標収集エージェント、Prometheus + Grafana のダッシュボードとアラート',
        'Alibaba Cloud 上のアプリケーションのデプロイ・運用・監視',
      ],
    },
    {
      company: '複数社',
      place: '中国',
      period: '2010-10 – 2018-08',
      title: 'ソフトウェアエンジニア / Java 開発者',
      stack: 'Java',
      points: ['通信・医療・EC・業務システムの Java 開発、コアモジュールの開発とリリース'],
    },
  ],
  en: [
    {
      company: 'Utsugi Co., Ltd.',
      place: 'Japan',
      period: '2025-07 – 2026-10',
      title: 'Java Engineer (Contract)',
      stack: 'Java, Spring Boot, Redis, Redisson, TiDB, Prometheus, Claude Code',
      points: [
        'Requirements analysis and technical design; found release risks such as over-issuing and cache breakdown',
        'Load-tested key APIs to 3,000 QPS; set up Prometheus monitoring and alerts for key metrics',
        "Moved deposit and withdrawal logic to another team's payment center (adjusted this system's flows and API calls; used Claude Code to analyze the legacy code)",
        "Contract ended in Oct 2026 and was not renewed because the client's business shrank",
      ],
    },
    {
      company: 'CLPS Global',
      place: 'China',
      period: '2025-06 – 2025-07',
      title: 'Java Engineer',
      stack: 'Java, Azure',
      points: ['Handled incidents of systems on Azure together with teams in India and China, in English', 'Feature development and technical discussions across time zones', 'Left after receiving a Japanese work visa'],
    },
    {
      company: 'Career break',
      place: 'China',
      period: '2024-11 – 2025-05',
      title: 'Family care (a family member\'s surgery)',
      stack: '',
      points: [],
    },
    {
      company: 'Jincai Hulian Data Services (subsidiary of Fangxin Technology)',
      place: 'China',
      period: '2022-04 – 2024-10',
      title: 'Senior Java Engineer',
      stack: 'Spring Cloud, Netty, Kafka, Redis, MySQL, Jenkins, Docker, Kubernetes, Nacos',
      points: [
        'Architecture design and technology choices for key projects; core module development',
        'Main developer of a Netty-based distributed HTTP forwarding gateway (custom protocol, region-based clustering, found and fixed an off-heap memory leak); in production: 4,000+ agents across 10+ provinces, 30M+ requests per day',
        'Owned a subsystem processing 200M+ records a month, released via Jenkins → Docker → Kubernetes',
        'Solved critical production incidents: DB transaction timeouts, CPU at 100%, lost Redis data',
        'Mentored 2 new developers; technical interviewer',
      ],
    },
    {
      company: 'Fangxin Technology',
      place: 'China',
      period: '2018-09 – 2022-03',
      title: 'Senior Java Developer',
      stack: 'Spring Boot, Kafka, Redis, Apollo, Prometheus, Grafana, ClickHouse',
      points: [
        'System design and platform components: config center, logging / messaging / storage middleware',
        'Built monitoring: in-house metrics agent, Prometheus + Grafana dashboards and alerts',
        'Deployed, operated and monitored applications on Alibaba Cloud',
      ],
    },
    {
      company: 'Various companies',
      place: 'China',
      period: '2010-10 – 2018-08',
      title: 'Software Engineer / Java Developer',
      stack: 'Java',
      points: ['Java development for telecom, healthcare, e-commerce and enterprise software; core modules and delivery'],
    },
  ],
};

export const education: Record<Lang, { school: string; period: string; degree: string }[]> = {
  ja: [
    { school: '広西民族師範学院', period: '2014-01 – 2016-07', degree: '学士（数学・応用数学）' },
    { school: '広西民族師範学院', period: '2008-09 – 2011-07', degree: '短期大学（ソフトウェア技術）' },
  ],
  en: [
    { school: 'Guangxi Normal University for Nationalities', period: '2014-01 – 2016-07', degree: "Bachelor's degree, Mathematics and Applied Mathematics" },
    { school: 'Guangxi Normal University for Nationalities', period: '2008-09 – 2011-07', degree: 'Associate degree, Software Technology' },
  ],
};
