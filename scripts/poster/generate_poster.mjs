import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';

const root = process.cwd();
const out = path.join(root, 'docs', 'poster', 'generated');
fs.mkdirSync(out, { recursive: true });

function dataUri(file, mime = 'image/png') {
  return `data:${mime};base64,${fs.readFileSync(path.join(root, file)).toString('base64')}`;
}

function bufferUri(buffer, mime) {
  return `data:${mime};base64,${buffer.toString('base64')}`;
}

const bg = dataUri('docs/figures/generated/v2/C-F00_星地智调主题背景_v1.png');
const loop = dataUri('docs/figures/generated/v4/final/previews/300dpi/F02_AI6G闭环图.png');
const uiBuffer = await sharp(path.join(root, 'docs/evidence/B/unified_release_2026-11-12/published_ui.png'))
  .flatten({ background: '#04131f' })
  .jpeg({ quality: 94, chromaSubsampling: '4:4:4' })
  .toBuffer();
const ui = bufferUri(uiBuffer, 'image/jpeg');

const defs = (suffix) => `
  <defs>
    <linearGradient id="shade-${suffix}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#03111d" stop-opacity="0.96"/>
      <stop offset="0.52" stop-color="#071c2d" stop-opacity="0.90"/>
      <stop offset="1" stop-color="#0b2438" stop-opacity="0.95"/>
    </linearGradient>
    <linearGradient id="cyan-${suffix}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#2bc4d9"/>
      <stop offset="1" stop-color="#8de7f1"/>
    </linearGradient>
    <linearGradient id="gold-${suffix}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#d89a2b"/>
      <stop offset="1" stop-color="#f2c76f"/>
    </linearGradient>
    <filter id="shadow-${suffix}" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="10" stdDeviation="16" flood-color="#000814" flood-opacity="0.42"/>
    </filter>
    <filter id="glow-${suffix}" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="loopClip-${suffix}"><rect rx="24" ry="24" x="0" y="0" width="1000" height="600"/></clipPath>
    <clipPath id="uiClip-${suffix}"><rect rx="22" ry="22" x="0" y="0" width="1000" height="600"/></clipPath>
  </defs>`;

const style = `
  <style>
    .sans{font-family:"Noto Sans CJK SC","Source Han Sans SC","Microsoft YaHei",sans-serif}
    .mono{font-family:"JetBrains Mono","Cascadia Mono","Microsoft YaHei",monospace}
    .kicker{font-size:18px;font-weight:700;letter-spacing:3px;fill:#8de7f1}
    .h1{font-size:78px;font-weight:900;letter-spacing:2px;fill:#ffffff}
    .h2{font-size:30px;font-weight:700;fill:#d9f8fc}
    .section{font-size:25px;font-weight:800;fill:#ffffff}
    .body{font-size:18px;font-weight:500;fill:#c9dbe6}
    .small{font-size:14px;font-weight:500;fill:#a7bcc9}
    .number{font-size:44px;font-weight:900;fill:#ffffff}
    .metricLabel{font-size:15px;font-weight:700;fill:#9fb8c7}
    .card{fill:#071b2a;fill-opacity:.91;stroke:#2d7181;stroke-opacity:.74;stroke-width:1.5}
    .cardSoft{fill:#0b2335;fill-opacity:.84;stroke:#3b8290;stroke-opacity:.55;stroke-width:1.2}
    .chip{fill:#103348;stroke:#3b8c9c;stroke-width:1}
  </style>`;

function landscapeSvg() {
  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="841mm" height="594mm" viewBox="0 0 1682 1188">
${defs('l')}${style}
<image href="${bg}" x="0" y="0" width="1682" height="1188" preserveAspectRatio="xMidYMid slice"/>
<rect width="1682" height="1188" fill="url(#shade-l)"/>
<circle cx="1435" cy="130" r="170" fill="#2bc4d9" opacity=".08" filter="url(#glow-l)"/>

<!-- Header -->
<g class="sans">
  <text x="68" y="72" class="kicker">AI + 6G · HEALTH-AWARE COMMUNICATION SCHEDULING</text>
  <text x="62" y="156" class="h1">星地智调</text>
  <text x="442" y="151" class="h2">AI+6G 健康感知通信调度</text>
  <text x="68" y="196" class="body">让有限星地窗口优先服务关键任务，让 AI 的每一次参与可约束、可验证、可追溯。</text>
  <g transform="translate(1340 66)">
    <rect width="276" height="92" rx="22" fill="#071b2a" fill-opacity=".86" stroke="#55d7e6"/>
    <text x="24" y="34" class="small" fill="#8de7f1">作品定位</text>
    <text x="24" y="68" font-size="22" font-weight="800" fill="#fff">空天地一体化场景设计</text>
  </g>
</g>

<!-- Left: scene need -->
<g transform="translate(60 236)" class="sans" filter="url(#shadow-l)">
  <rect width="350" height="442" rx="26" class="card"/>
  <rect x="0" y="0" width="8" height="442" rx="4" fill="url(#gold-l)"/>
  <text x="30" y="46" class="kicker" fill="#f2c76f">WHY NOW · 场景需求</text>
  <text x="30" y="88" class="section">连接范围扩大</text>
  <text x="30" y="116" class="body">资源约束仍然存在</text>
  <g transform="translate(28 147)">
    <rect width="294" height="60" rx="16" class="cardSoft"/><circle cx="30" cy="30" r="11" fill="#2bc4d9"/>
    <text x="54" y="26" font-size="17" font-weight="800" fill="#fff">可见窗口有限</text><text x="54" y="47" class="small">错过窗口，任务失去当轮机会</text>
  </g>
  <g transform="translate(28 218)">
    <rect width="294" height="60" rx="16" class="cardSoft"/><circle cx="30" cy="30" r="11" fill="#38d39f"/>
    <text x="54" y="26" font-size="17" font-weight="800" fill="#fff">星上能量受限</text><text x="54" y="47" class="small">当前发送会影响后续关键任务</text>
  </g>
  <g transform="translate(28 289)">
    <rect width="294" height="60" rx="16" class="cardSoft"/><circle cx="30" cy="30" r="11" fill="#f2b84b"/>
    <text x="54" y="26" font-size="17" font-weight="800" fill="#fff">链路波动与丢包</text><text x="54" y="47" class="small">速率、ACK 与重传改变传输代价</text>
  </g>
  <rect x="28" y="365" width="294" height="54" rx="14" fill="#2c2414" fill-opacity=".95" stroke="#f2b84b" stroke-opacity=".65"/>
  <text x="44" y="387" font-size="13" font-weight="700" fill="#f2c76f">依据 · IMT-2030(6G)推进组</text>
  <text x="44" y="406" font-size="12" fill="#d6c8a5">《6G总体愿景与潜在关键技术》</text>
  <text x="270" y="406" font-size="12" text-anchor="end" fill="#d6c8a5">2021 · pp.22–23</text>
</g>

<!-- Center: mechanism -->
<g transform="translate(438 236)" class="sans" filter="url(#shadow-l)">
  <rect width="774" height="442" rx="26" fill="#f6fafc" stroke="#7adbe6" stroke-width="2"/>
  <text x="28" y="42" font-size="16" font-weight="800" letter-spacing="2" fill="#0b7184">CORE LOOP · 核心技术闭环</text>
  <text x="28" y="75" font-size="27" font-weight="900" fill="#112b40">健康状态进入通信价值，AI 参与但不越权</text>
  <g transform="translate(24 92)">
    <image href="${loop}" x="0" y="0" width="726" height="312" preserveAspectRatio="xMidYMid meet"/>
  </g>
  <rect x="28" y="398" width="718" height="26" rx="13" fill="#e6f4f7"/>
  <text x="387" y="417" text-anchor="middle" font-size="14" font-weight="700" fill="#0c6273">AI 估值 → Guard 约束 → Gateway 执行 → ACK/重传 → 状态回写</text>
</g>

<!-- Right: evidence -->
<g transform="translate(1240 236)" class="sans" filter="url(#shadow-l)">
  <rect width="382" height="442" rx="26" class="card"/>
  <text x="26" y="45" class="kicker">FORMAL EVIDENCE</text>
  <text x="26" y="78" class="section">正式发布证据</text>
  <g transform="translate(24 102)"><rect width="334" height="83" rx="18" class="cardSoft"/>
    <text x="20" y="29" class="metricLabel">完整运行</text><text x="20" y="68" class="number">540/540</text><text x="308" y="65" text-anchor="end" class="small">180 输入 × 3 策略</text></g>
  <g transform="translate(24 197)"><rect width="158" height="91" rx="18" fill="#0c3440" stroke="#2bc4d9"/>
    <text x="16" y="27" class="metricLabel">VALUE</text><text x="16" y="68" font-size="35" font-weight="900" fill="#8de7f1">51.15%</text></g>
  <g transform="translate(200 197)"><rect width="158" height="91" rx="18" fill="#0c2d39" stroke="#5daab7"/>
    <text x="16" y="27" class="metricLabel">EDF</text><text x="16" y="68" font-size="35" font-weight="900" fill="#d7edf0">46.54%</text></g>
  <g transform="translate(24 302)"><rect width="334" height="112" rx="18" fill="#321b24" stroke="#f26d78" stroke-opacity=".8"/>
    <text x="18" y="29" font-size="15" font-weight="800" fill="#ff9ca4">LEARNED · 0%</text>
    <text x="18" y="58" font-size="20" font-weight="900" fill="#fff">未通过准入</text>
    <text x="18" y="83" class="small">2160/2160 次决策选择 idle</text>
    <text x="18" y="101" class="small">负结果保留 · 规则策略维持服务</text></g>
</g>

<!-- Bottom left platform -->
<g transform="translate(60 714)" class="sans" filter="url(#shadow-l)">
  <rect width="650" height="368" rx="26" class="card"/>
  <text x="26" y="42" class="kicker">ENGINEERING PLATFORM · 工程平台</text>
  <text x="26" y="75" class="section">配置、运行、比较、追溯形成一条真实业务链</text>
  <g transform="translate(24 96)">
    <rect width="602" height="226" rx="18" fill="#02101a" stroke="#3c7888"/>
    <image href="${ui}" x="0" y="0" width="602" height="226" preserveAspectRatio="xMidYMid slice"/>
  </g>
  <g transform="translate(24 332)">
    <rect width="132" height="24" rx="12" class="chip"/><text x="66" y="17" text-anchor="middle" font-size="12" font-weight="700" fill="#bff5fa">参数化交互</text>
    <rect x="144" width="132" height="24" rx="12" class="chip"/><text x="210" y="17" text-anchor="middle" font-size="12" font-weight="700" fill="#bff5fa">真实后端运行</text>
    <rect x="288" width="132" height="24" rx="12" class="chip"/><text x="354" y="17" text-anchor="middle" font-size="12" font-weight="700" fill="#bff5fa">事件级回放</text>
    <rect x="432" width="170" height="24" rx="12" class="chip"/><text x="517" y="17" text-anchor="middle" font-size="12" font-weight="700" fill="#bff5fa">版本与证据追溯</text>
  </g>
</g>

<!-- Bottom middle capabilities -->
<g transform="translate(738 714)" class="sans" filter="url(#shadow-l)">
  <rect width="474" height="368" rx="26" class="card"/>
  <text x="26" y="42" class="kicker">FOUR CAPABILITIES</text>
  <text x="26" y="75" class="section">四项可复用机制</text>
  <g transform="translate(24 100)">
    <g><circle cx="28" cy="28" r="28" fill="#0e5260"/><text x="28" y="36" text-anchor="middle" font-size="22" font-weight="900" fill="#8de7f1">01</text><text x="72" y="22" font-size="18" font-weight="800" fill="#fff">健康 × 链路联合估值</text><text x="72" y="47" class="small">风险状态真正改变通信价值</text></g>
    <g transform="translate(0 72)"><circle cx="28" cy="28" r="28" fill="#173d57"/><text x="28" y="36" text-anchor="middle" font-size="22" font-weight="900" fill="#8de7f1">02</text><text x="72" y="22" font-size="18" font-weight="800" fill="#fff">评分与执行解耦</text><text x="72" y="47" class="small">AI 提建议，硬约束掌握执行权</text></g>
    <g transform="translate(0 144)"><circle cx="28" cy="28" r="28" fill="#174b45"/><text x="28" y="36" text-anchor="middle" font-size="22" font-weight="900" fill="#7be7bd">03</text><text x="72" y="22" font-size="18" font-weight="800" fill="#fff">协议事件闭环</text><text x="72" y="47" class="small">ACK、重传、去重与能耗回写</text></g>
    <g transform="translate(0 216)"><circle cx="28" cy="28" r="28" fill="#4b3514"/><text x="28" y="36" text-anchor="middle" font-size="22" font-weight="900" fill="#f2c76f">04</text><text x="72" y="22" font-size="18" font-weight="800" fill="#fff">证据绑定上线门禁</text><text x="72" y="47" class="small">坏模型不进入正式服务</text></g>
  </g>
</g>

<!-- Bottom right route -->
<g transform="translate(1240 714)" class="sans" filter="url(#shadow-l)">
  <rect width="382" height="368" rx="26" class="card"/>
  <text x="26" y="42" class="kicker">ROADMAP · 落地路径</text>
  <text x="26" y="75" class="section">从原型到受控试点</text>
  <line x1="53" y1="115" x2="53" y2="278" stroke="#2bc4d9" stroke-width="4"/>
  <g transform="translate(28 101)"><circle cx="25" cy="25" r="20" fill="#2bc4d9"/><text x="25" y="31" text-anchor="middle" font-size="14" font-weight="900" fill="#04121d">1</text><text x="63" y="20" font-size="17" font-weight="800" fill="#fff">登记合成闭环</text><text x="63" y="43" class="small">平台、协议、评估、复现</text></g>
  <g transform="translate(28 176)"><circle cx="25" cy="25" r="20" fill="#38d39f"/><text x="25" y="31" text-anchor="middle" font-size="14" font-weight="900" fill="#04121d">2</text><text x="63" y="20" font-size="17" font-weight="800" fill="#fff">真实数据影子运行</text><text x="63" y="43" class="small">不影响业务地校准决策</text></g>
  <g transform="translate(28 251)"><circle cx="25" cy="25" r="20" fill="#f2b84b"/><text x="25" y="31" text-anchor="middle" font-size="14" font-weight="900" fill="#04121d">3</text><text x="63" y="20" font-size="17" font-weight="800" fill="#fff">硬件在环与受控试点</text><text x="63" y="43" class="small">逐级扩展外部有效性</text></g>
  <rect x="24" y="316" width="334" height="32" rx="16" fill="#132c3d" stroke="#f2b84b" stroke-opacity=".6"/>
  <text x="191" y="337" text-anchor="middle" font-size="12" font-weight="700" fill="#f1d9a6">适用范围：登记合成域 · 非真实在轨性能</text>
</g>

<text x="60" y="1141" class="sans small">证据口径：18 类工况 × 10 条轨迹；零丢包训练域之外、含随机丢包的登记合成域。</text>
<text x="1622" y="1141" text-anchor="end" class="sans small">AIC-2026-22938744 · 对对队</text>
</svg>`;
}

function portraitSvg() {
  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="594mm" height="841mm" viewBox="0 0 1188 1682">
${defs('p')}${style}
<image href="${bg}" x="0" y="0" width="1188" height="1682" preserveAspectRatio="xMidYMid slice"/>
<rect width="1188" height="1682" fill="url(#shade-p)"/>
<rect x="0" y="0" width="1188" height="360" fill="#03121e" fill-opacity=".42"/>

<!-- Header -->
<g class="sans">
  <text x="62" y="70" class="kicker">AI + 6G · HEALTH-AWARE COMMUNICATION SCHEDULING</text>
  <text x="58" y="166" font-size="92" font-weight="900" fill="#fff">星地智调</text>
  <text x="62" y="217" font-size="35" font-weight="800" fill="#d9f8fc">AI+6G 健康感知通信调度</text>
  <text x="62" y="263" font-size="20" font-weight="500" fill="#c9dbe6">有限窗口优先服务关键任务 · AI 参与全程可约束、可验证、可追溯</text>
  <g transform="translate(62 294)">
    <rect width="1064" height="48" rx="24" fill="#0b2938" fill-opacity=".9" stroke="#4bb8c9"/>
    <text x="532" y="31" text-anchor="middle" font-size="16" font-weight="700" fill="#bff5fa">健康风险 + 任务价值 + 窗口/链路/能量 → 任务 × 通信模式</text>
  </g>
</g>

<!-- Scene need -->
<g transform="translate(58 382)" class="sans" filter="url(#shadow-p)">
  <rect width="1072" height="190" rx="26" class="card"/>
  <text x="26" y="42" class="kicker" fill="#f2c76f">WHY NOW · 6G 空天地一体化场景需求</text>
  <text x="26" y="78" class="section">连接范围扩大，但关键通信资源依然稀缺</text>
  <g transform="translate(24 98)">
    <rect width="246" height="64" rx="16" class="cardSoft"/><circle cx="30" cy="32" r="11" fill="#2bc4d9"/><text x="52" y="28" font-size="17" font-weight="800" fill="#fff">可见窗口</text><text x="52" y="49" class="small">错过即失去当轮机会</text>
    <g transform="translate(260 0)"><rect width="246" height="64" rx="16" class="cardSoft"/><circle cx="30" cy="32" r="11" fill="#38d39f"/><text x="52" y="28" font-size="17" font-weight="800" fill="#fff">星上能量</text><text x="52" y="49" class="small">发送影响后续关键任务</text></g>
    <g transform="translate(520 0)"><rect width="246" height="64" rx="16" class="cardSoft"/><circle cx="30" cy="32" r="11" fill="#f2b84b"/><text x="52" y="28" font-size="17" font-weight="800" fill="#fff">链路波动</text><text x="52" y="49" class="small">丢包与重传改变代价</text></g>
    <g transform="translate(780 0)"><rect width="244" height="64" rx="16" fill="#2c2414" stroke="#f2b84b"/><text x="16" y="25" font-size="13" font-weight="800" fill="#f2c76f">IMT-2030 白皮书</text><text x="16" y="46" font-size="11" fill="#d6c8a5">2021 · pp.22–23</text></g>
  </g>
</g>

<!-- Mechanism -->
<g transform="translate(58 596)" class="sans" filter="url(#shadow-p)">
  <rect width="1072" height="424" rx="26" fill="#f6fafc" stroke="#7adbe6" stroke-width="2"/>
  <text x="28" y="44" font-size="17" font-weight="800" letter-spacing="2" fill="#0b7184">CORE LOOP · AI+6G 核心技术闭环</text>
  <text x="28" y="82" font-size="30" font-weight="900" fill="#112b40">健康状态进入通信价值，AI 评分与安全执行解耦</text>
  <image href="${loop}" x="24" y="98" width="1024" height="292" preserveAspectRatio="xMidYMid meet"/>
  <rect x="28" y="382" width="1016" height="28" rx="14" fill="#e6f4f7"/>
  <text x="536" y="402" text-anchor="middle" font-size="14" font-weight="700" fill="#0c6273">联合观测 → 候选估值 → Guard 裁决 → Gateway 执行 → ACK/重传 → 状态回写</text>
</g>

<!-- Platform -->
<g transform="translate(58 1044)" class="sans" filter="url(#shadow-p)">
  <rect width="1072" height="300" rx="26" class="card"/>
  <text x="26" y="42" class="kicker">ENGINEERING PLATFORM · 少演示，多交互，多真实</text>
  <text x="26" y="76" class="section">参数可修改、后端真实运行、事件可回放、证据可导出</text>
  <g transform="translate(24 96)">
    <rect width="638" height="178" rx="18" fill="#02101a" stroke="#3c7888"/>
    <image href="${ui}" x="0" y="0" width="638" height="178" preserveAspectRatio="xMidYMid slice"/>
  </g>
  <g transform="translate(686 96)">
    <rect width="362" height="178" rx="18" class="cardSoft"/>
    <text x="20" y="31" class="metricLabel">正式运行完整性</text><text x="20" y="82" class="number">540/540</text>
    <text x="20" y="111" class="small">18 类工况 × 10 条轨迹 × 3 策略</text>
    <line x1="20" y1="127" x2="342" y2="127" stroke="#315164"/>
    <text x="20" y="151" font-size="13" font-weight="700" fill="#8de7f1">运行失败 0 · 缺失 0 · 重试 0</text>
  </g>
</g>

<!-- Metrics -->
<g transform="translate(58 1368)" class="sans" filter="url(#shadow-p)">
  <rect width="1072" height="160" rx="26" class="card"/>
  <g transform="translate(24 24)"><rect width="248" height="112" rx="18" fill="#0c3440" stroke="#2bc4d9"/><text x="18" y="31" class="metricLabel">VALUE</text><text x="18" y="81" font-size="43" font-weight="900" fill="#8de7f1">51.15%</text><text x="18" y="101" class="small">加权按时交付率</text></g>
  <g transform="translate(290 24)"><rect width="248" height="112" rx="18" fill="#0c2d39" stroke="#5daab7"/><text x="18" y="31" class="metricLabel">EDF</text><text x="18" y="81" font-size="43" font-weight="900" fill="#d7edf0">46.54%</text><text x="18" y="101" class="small">可解释规则基线</text></g>
  <g transform="translate(556 24)"><rect width="492" height="112" rx="18" fill="#321b24" stroke="#f26d78"/><text x="18" y="31" font-size="15" font-weight="800" fill="#ff9ca4">LEARNED · 0%</text><text x="18" y="63" font-size="23" font-weight="900" fill="#fff">未通过准入，规则策略维持服务</text><text x="18" y="90" class="small">2160/2160 次决策选择 idle · 负结果完整保留</text></g>
</g>

<!-- Capability & route footer -->
<g transform="translate(58 1552)" class="sans">
  <rect width="1072" height="84" rx="22" fill="#071b2a" fill-opacity=".93" stroke="#3c7888"/>
  <text x="22" y="30" font-size="14" font-weight="800" fill="#8de7f1">四项能力</text>
  <text x="22" y="57" font-size="15" font-weight="700" fill="#fff">联合估值 · 评分/执行解耦 · 协议事件闭环 · 证据绑定上线门禁</text>
  <text x="1048" y="30" text-anchor="end" font-size="14" font-weight="800" fill="#f2c76f">落地路线</text>
  <text x="1048" y="57" text-anchor="end" font-size="15" font-weight="700" fill="#fff">登记合成闭环 → 真实数据影子运行 → 硬件在环与受控试点</text>
  <text x="22" y="77" font-size="10.5" fill="#9fb2bd">结论仅适用于零丢包训练域之外、含随机丢包的登记合成域，不代表真实卫星、真实 6G 网络或在轨性能。</text>
</g>

<text x="58" y="1662" class="sans small">AIC-2026-22938744 · 对对队</text>
<text x="1130" y="1662" text-anchor="end" class="sans small">星地智调 · AI+6G 健康感知通信调度</text>
</svg>`;
}

const landscapePath = path.join(out, '星地智调_国赛海报_A1横版_2026-11-29.svg');
const portraitPath = path.join(out, '星地智调_国赛海报_A1竖版_2026-11-29.svg');
const landscapePng = path.join(out, '星地智调_国赛海报_A1横版_200dpi_2026-11-29.png');
const portraitPng = path.join(out, '星地智调_国赛海报_A1竖版_200dpi_2026-11-29.png');

fs.writeFileSync(landscapePath, landscapeSvg(), 'utf8');
fs.writeFileSync(portraitPath, portraitSvg(), 'utf8');

await sharp(landscapePath, { density: 200 }).resize(6622, 4677, { fit: 'fill' }).png({ compressionLevel: 9 }).toFile(landscapePng);
await sharp(portraitPath, { density: 200 }).resize(4677, 6622, { fit: 'fill' }).png({ compressionLevel: 9 }).toFile(portraitPng);

console.log(`Generated: ${path.relative(root, landscapePath)}`);
console.log(`Generated: ${path.relative(root, landscapePng)}`);
console.log(`Generated: ${path.relative(root, portraitPath)}`);
console.log(`Generated: ${path.relative(root, portraitPng)}`);

