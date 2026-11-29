import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { copyFile, mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const sharp = require('sharp');
const { chromium } = require('playwright');
const root = fileURLToPath(new URL('../', import.meta.url));
const pack = 'docs/figures/generated/v4/final';
const delivery = '晋级之路/Final_Product/06_实验数据与证据/图件包';
const registryPath = 'docs/report/claim_values.json';
const releasePath = 'docs/evidence/B/unified_release_2026-11-12/release.json';
const publicPath = 'frontend/public/data/formal_v2_release.json';
const designPath = 'docs/report/report_v3.md';
const termsPath = 'docs/materials/appendix_CD_terminology_claims_2026-11-04.md';
const scope = '范围｜登记合成仿真；真实卫星数据、真实 6G、飞行硬件、在轨验证及通用泛化均不在本图证据范围。';
const generatedAt = '2026-11-28';
const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');
const json = data => JSON.stringify(data, null, 2) + '\n';
const read = file => readFile(join(root, file));
const readJSON = async file => JSON.parse(await read(file));
const [registry, releaseBytes, release] = await Promise.all([
  readJSON(registryPath), read(releasePath), readJSON(publicPath),
]);
const signed = id => {
  const claim = registry.claims[id];
  if (claim.status !== 'signed_off' || claim.source !== releasePath || claim.sha256 !== sha256(releaseBytes)) {
    throw new Error('Invalid signed release binding for ' + id);
  }
  return claim.value;
};
const matrix = signed('claim-X1');
const ruling = signed('claim-X2');
const admission = signed('claim-X3');
const analysis = release.analysis;
const published = JSON.parse(releaseBytes);
const sourceRelease = 'formal-v2-release-20261112-v1';
if (release.release_version !== sourceRelease || published.release_version !== sourceRelease ||
    release.release_status !== 'released' || analysis.result_signoff !== 'accepted') {
  throw new Error('Expected the reviewed formal release');
}
const equal = (actual, expected, field) => {
  if (actual !== expected) throw new Error('Signed and published facts differ: ' + field);
};
for (const field of ['completed_policy_runs', 'expected_policy_runs', 'failed_policy_runs', 'missing_policy_runs']) {
  equal(matrix[field], analysis[field], field);
}
for (const policy of analysis.policy_ids) {
  equal(matrix.policy_weighted_on_time_rate[policy], release.policy_weighted_on_time_rate[policy], policy);
}
for (const [id, comparison] of Object.entries(analysis.comparisons)) {
  equal(ruling.comparisons[id].formal_verdict, comparison.formal_verdict, id);
  equal(matrix.registered_inputs, comparison.paired_count, id);
  equal(matrix.cell_count, comparison.cells.length, id);
  for (const cell of comparison.cells) equal(matrix.trajectories_per_cell, cell.n, cell.cell_id);
}
equal(admission.learned_decisions, analysis.inference.requests, 'Learned decisions');
equal(admission.fallback_count, analysis.inference.fallback_count, 'fallback');

const colors = {
  white: '#FFFFFF', ink: '#172E43', muted: '#496274', border: '#C9D7DF', pale: '#F4F7F9',
  cyan: '#116E88', sky: '#E7F5F8', green: '#137154', mint: '#E8F5EE',
  amber: '#83520B', sand: '#FCF3DF', red: '#A62839', rose: '#FBECEF',
};
const styles = {
  neutral: ['pale', 'ink'], link: ['sky', 'cyan'], safe: ['mint', 'green'],
  limit: ['sand', 'amber'], reject: ['rose', 'red'],
};
const escape = value => String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
const rect = (x, y, w, h, fill, stroke = fill) =>
  '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+colors[fill]+'" stroke="'+colors[stroke]+'" stroke-width="2"/>';
const line = (x, y, value, size = 26, { ink = 'ink', bold = false, anchor = 'start' } = {}) =>
  '<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="'+colors[ink]+'" font-weight="'+(bold ? 700 : 400)+'" text-anchor="'+anchor+'">'+escape(value)+'</text>';
const route = (points, ink = 'cyan', arrow = true) =>
  '<polyline points="'+points.map(pair => pair.join(',')).join(' ')+'" fill="none" stroke="'+colors[ink]+'" stroke-width="3" stroke-linejoin="round"'+(arrow?' marker-end="url(#'+ink+')"':'')+'/>';
const arrow = (x1, y1, x2, y2, ink) => route([[x1,y1],[x2,y2]],ink);
const strip = (x,y,w,h,label,details,tone='neutral') => {
  const [fill,ink] = styles[tone];
  return rect(x,y,w,h,fill,'border') + line(x+24,y+37,label,26,{ink,bold:true}) +
    details.map((detail,i)=>line(x+24,y+71+i*33,detail,23)).join('');
};
const box = (x,y,w,h,{title,lines,tone='neutral'}) => {
  const [fill,ink] = styles[tone];
  return rect(x,y,w,h,fill,'border') + rect(x,y,5,h,ink) +
    line(x+24,y+43,title,28,{ink,bold:true}) +
    lines.map((value,i)=>line(x+24,y+85+i*34,value,24)).join('');
};
const figure = (id,title,subtitle,evidence,source_paths,caption) => ({
  id,title,subtitle,evidence,source_paths,caption,scope,numeric_labels:[],
});
const mark = (fig,text,source_path,claim_id) => {
  fig.numeric_labels.push({text,source_path,scope,...(claim_id ? {claim_id} : {})});
  return text;
};
const figures = [];

const f01 = figure('F01_业务冲突图','有限窗口内，多个遥测任务争抢同一条星地链路','任务价值、截止时间和载荷共同决定有限窗口内的传输取舍',
  '证据｜业务任务分型与典型权重 · 场景设计示意', [designPath],
  '异常摘要、周期遥测与历史批量先汇入同一候选队列，再竞争短时可见窗口。权重来自场景设计表，载荷和期限为相对描述。健康状态改变告警紧迫性或可用传输能量。');
f01.tasks = [
  {name:'异常摘要',weight:3.0,deadline:'短期限，尽快回传',payload:'小载荷 · 单块',need:'高价值健康告警'},
  {name:'周期遥测',weight:1.5,deadline:'按周期汇集',payload:'中等载荷 · 多块',need:'维持状态趋势'},
  {name:'历史批量',weight:1.0,deadline:'期限宽松，择机回传',payload:'大载荷 · 可分批',need:'补全历史记录'},
];
f01.body = () => {
  const xs = [64,564,1064];
  return f01.tasks.map((task,i)=>box(xs[i],190,472,168,{
    title:task.name,lines:[mark(f01,'典型权重 '+task.weight.toFixed(1)+' · '+task.need,designPath),'截止｜'+task.deadline,'载荷｜'+task.payload],
  })).join('') + xs.map(x=>route([[x+236,358],[x+236,386],[800,386],[800,414]],'cyan',false)).join('') +
    arrow(800,386,800,414,'cyan') +
    strip(360,414,880,82,'同一候选队列',['窗口、期限、链路余量与能量储备共同决定本轮可发送任务。'],'link') +
    '<path d="M120 760 Q800 555 1480 760" fill="'+colors.pale+'" stroke="'+colors.border+'" stroke-width="3"/>' +
    '<path d="M120 760 Q800 595 1480 760" fill="none" stroke="'+colors.cyan+'" stroke-width="2" stroke-dasharray="10 12"/>' +
    '<path d="M192 744 L232 642 L272 744 Z" fill="'+colors.muted+'"/>' +
    '<ellipse cx="232" cy="638" rx="60" ry="20" fill="'+colors.white+'" stroke="'+colors.ink+'" stroke-width="4"/>' +
    line(232,792,'地面网关',24,{bold:true,anchor:'middle'}) +
    '<ellipse cx="1350" cy="552" rx="48" ry="48" fill="'+colors.ink+'"/>' +
    '<rect x="1294" y="542" width="112" height="20" fill="'+colors.white+'"/>' +
    '<rect x="1244" y="527" width="50" height="50" fill="'+colors.muted+'"/>' +
    '<rect x="1406" y="527" width="50" height="50" fill="'+colors.muted+'"/>' +
    line(1350,624,'低轨卫星',24,{bold:true,anchor:'middle'}) +
    arrow(292,630,1285,565,'cyan') +
    strip(570,502,490,72,'可见窗口内建立发送链路',['窗口关闭后，未完成任务进入下一轮重排。'],'safe');
};
figures.push(f01);

const f02 = figure('F02_AI6G闭环图','AI 估值与星地通信闭环','从候选排序到接收结果，协议执行持续更新调度观测',
  '证据｜闭环接口设计 · 约束检查与 ACK 事件链', [designPath,termsPath],
  'Observation 汇集任务、链路与能量状态，Scorer 排序，Guard 判定可执行动作，Gateway 参与接收与确认，ACK 和重传结果进入后续观测。');
f02.steps = [
  {title:'Observation',lines:['任务队列与健康状态','链路、窗口、丢包、能量'],tone:'link'},
  {title:'Scorer',lines:['估计候选价值','输出任务 × 模式排序']},
  {title:'Guard',lines:['筛选可执行动作','按硬约束发送或等待'],tone:'limit'},
  {title:'下一次观测',lines:['更新任务进度与账本','更新在途、窗口及能量'],tone:'link'},
  {title:'ACK / 重传',lines:['确认推进任务状态','超时且可行时重传'],tone:'link'},
  {title:'Gateway',lines:['按协议接收数据块','接收去重并发送 ACK'],tone:'safe'},
];
f02.body = () => f02.steps.map((step,i)=>box(64+500*(i%3),200+305*Math.floor(i/3),472,130,step)).join('') +
  [536,1036].map(x=>arrow(x,265,x+28,265)).join('') +
  arrow(1300,330,1300,505,'green') + arrow(1064,570,1036,570) + arrow(564,570,536,570) +
  route([[64,570],[36,570],[36,265],[64,265]]) +
  strip(210,367,985,99,'链路与健康状态共同塑造候选集合',['可见窗口限制发送时机；速率、丢包和能量改变候选代价与可行性。'],'link') +
  strip(210,673,1180,96,'执行回写',['发送、等待、接收和超时事件更新能量账本、队列进度及协议状态。'],'safe');
figures.push(f02);

const f03 = figure('F03_评分约束协议分层图','评分、约束、协议与证据分层','AI 提供候选排序；可行性裁决与实际传输由确定性组件负责',
  '证据｜系统分层设计 · 术语登记与审计接口', [designPath,termsPath],
  'AI 只负责估分与排序。Guard 检查窗口可见性、数据位置、单在途、能量储备和字节配额；协议处理发送、确认、重传和去重；证据层记录运行标识、事件及哈希。');
f03.layers = [
  {title:'AI 评分层',lines:['可对任务 × 模式候选估分与排序。权限止于排序，禁止放宽硬约束或直接发送。']},
  {title:'Guard · 确定性约束层',lines:['窗口可见性　／　数据位置　／　单在途　／　能量储备　／　字节配额'],tone:'limit'},
  {title:'协议执行层',lines:['分块发送　／　ACK 确认　／　超时重传　／　接收去重'],tone:'safe'},
  {title:'证据记录层',lines:['run_id 关联运行　／　events 记录状态与结果　／　hash 绑定归档产物'],tone:'link'},
];
f03.body = () => f03.layers.map(({title,lines,tone},i)=>strip(64,199+i*146,1472,109,title,lines,tone)).join('') +
  [308,454,600].map(y=>arrow(800,y,800,y+37)).join('');
figures.push(f03);

const f04 = figure('F04_正式实验三策略裁决图','正式实验三策略裁决','登记输入冻结后并行运行策略，再按同一轨迹配对比较',
  '证据｜签核事实登记 · 已发布正式结果', [registryPath,releasePath,publicPath,designPath],
  '正式实验共 18 个工况，每工况 10 条轨迹，产生 180 个输入。三策略完成 540/540 次运行。EDF、Value、Learned 的平均加权按时交付率分别为 46.54%、51.15%、0%。Learned 对 EDF 和 Value 的配对裁决均为负。');
f04.facts = {matrix,comparisons:ruling.comparisons};
f04.body = () => {
  const fact = value => mark(f04,value,releasePath);
  const rates = ['edf','value','learned'].map(name=>{
    const value = matrix.policy_weighted_on_time_rate[name];
    return fact(value === 0 ? '0%' : (value*100).toFixed(2)+'%');
  });
  const policyBoxes = ['EDF','Value','Learned'].map((name,i)=>{
    const x = 64+i*500;
    const [fill,ink] = styles[i===2?'reject':'safe'];
    return rect(x,352,472,118,fill,'border') + line(x+24,395,name,28,{ink,bold:true}) +
      line(x+448,435,rates[i],43,{ink,bold:true,anchor:'end'}) + line(x+24,438,'平均加权按时交付率',23);
  }).join('');
  return strip(320,192,960,92,'冻结输入',[
    fact(matrix.cell_count+' 个工况 × '+matrix.trajectories_per_cell+' 条轨迹 = '+matrix.registered_inputs+' 个输入'),
  ],'link') + [300,800,1300].map(x=>route([[800,284],[800,317],[x,317],[x,352]])).join('') +
    policyBoxes + [300,800,1300].map(x=>route([[x,470],[x,486],[800,486],[800,503]],'cyan',false)).join('') +
    arrow(800,486,800,503) +
    strip(64,503,1472,100,'配对评估｜相同轨迹逐一比较，工况等权汇总',[
      fact(matrix.completed_policy_runs+'/'+matrix.expected_policy_runs+' 次运行完成　｜　失败 '+matrix.failed_policy_runs+'　缺失 '+matrix.missing_policy_runs),
    ],'link') +
    line(551,574,mark(f04,'重试 '+matrix.retries,registryPath,'claim-X1'),23) +
    strip(64,629,900,151,'四档裁决规则',['胜｜区间全为正　　等效｜区间含零，未检出稳定差异','负｜区间全为负　　未完成｜运行或复核尚未闭合']) +
    rect(990,629,546,151,'rose','border') + line(1014,667,'已发布裁决',26,{ink:'red',bold:true}) +
    ['EDF','Value'].map((name,i)=>line(1014,703+i*36,'Learned − '+name,25) +
      line(1500,703+i*36,ruling.comparisons['learned-'+name.toLowerCase()].formal_verdict,28,{ink:'red',bold:true,anchor:'end'})).join('');
};
figures.push(f04);

const f05 = figure('F05_模型上线门禁图','模型上线门禁','冻结模型经过登记域验证，模型准入与规则运行各有裁决',
  '证据｜签核事实登记 · Learned 决策记录及正式发布对象', [registryPath,releasePath,publicPath,designPath],
  'Learned 在本次登记域的 2160 次决策全部为空闲，fallback 为 0，模型准入被拒绝。规则策略可承担交付，观察结果未归因于单一机制。下一版补齐训练工况并独立留出评估。');
f05.facts = {learned_decisions:admission.learned_decisions,learned_idle_actions:admission.learned_idle_actions,fallback_count:admission.fallback_count};
f05.body = () => {
  const nodes = [
    {title:'冻结训练来源',lines:['保留冻结数据划分、','模型权重和来源记录']},
    {title:'离线审计',lines:['核查标签分布与动作覆盖、','评估划分和模型输出']},
    {title:'登记域评估',lines:[mark(f05,admission.learned_idle_actions+'/'+admission.learned_decisions+' 决策为空闲',registryPath,'claim-X3'),
      mark(f05,'fallback '+admission.fallback_count,releasePath)],tone:'link'},
  ];
  return nodes.map((node,i)=>box(64+500*i,195,472,138,node)).join('')+
    arrow(536,265,564,265)+arrow(1036,265,1064,265)+route([[1300,333],[1300,360],[800,360],[800,384]])+
    strip(553,384,494,100,'准入裁决',['结合登记域交付与空闲记录审查'],'limit')+
    route([[800,484],[800,508],[426,508],[426,530]],'red')+
    route([[800,484],[800,508],[1174,508],[1174,530]],'green')+
    strip(64,530,724,100,'拒绝 Learned 上线',['登记域观察尚未确定退化机制。'],'reject')+
    strip(812,530,724,100,'规则策略接管交付',['EDF / Value 保留可用基线能力。'],'safe')+
    route([[426,630],[426,652],[800,652],[800,672]],'cyan')+
    strip(64,672,1472,101,'下一版数据计划',['按来源划分，覆盖等待与发送严格占优、ACK／数据丢失、在途、重传与长时域；独立留出复评。'],'link');
};
figures.push(f05);

function svg(fig) {
  const markers = ['cyan','amber','green','red'].map(ink=>
    '<marker id="'+ink+'" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0 L10 5 L0 10 Z" fill="'+colors[ink]+'"/></marker>').join('');
  return '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" role="img" aria-label="'+escape(fig.title)+'">\n'+
    '<defs>'+markers+'</defs><g font-family="Microsoft YaHei, Noto Sans CJK SC, SimHei, sans-serif">'+rect(0,0,1600,900,'white')+
    rect(64,49,9,76,'cyan')+line(94,99,fig.title,53,{bold:true})+line(94,145,fig.subtitle,27,{ink:'muted'})+
    fig.body()+rect(64,807,1472,1,'border')+line(64,839,fig.evidence,21,{ink:'muted',bold:true})+
    line(64,872,fig.scope,20,{ink:'muted'})+'</g>\n</svg>\n';
}

async function writeArtifact(relative, contents) {
  const path = join(root,pack,relative);
  await mkdir(dirname(path),{recursive:true});
  await writeFile(path,contents);
}
function normalizePDF(pdf) {
  // Chromium adds the current time twice. Keep byte length and xref offsets intact.
  return Buffer.from(pdf.toString('latin1').replace(
    /(\x2f(?:CreationDate|ModDate)\s*\(D:)\d{14}/g, (_, prefix) => prefix+generatedAt.replaceAll('-','')+'000000',
  ),'latin1');
}

const browser = await chromium.launch({headless:true, executablePath:process.env.BROWSER_EXECUTABLE || undefined});
const files = {};
try {
  const page = await browser.newPage();
  for (const fig of figures) {
    const artwork = svg(fig);
    await page.setContent('<!doctype html><meta charset="utf-8"><style>@page{size:8in 4.5in;margin:0}html,body{margin:0}svg{display:block;width:8in;height:4.5in}</style>'+artwork);
    await page.evaluate(() => document.fonts.ready);
    const pdf = normalizePDF(await page.pdf({preferCSSPageSize:true,printBackground:true}));
    const {body,caption,...data} = fig;
    const outputs = {
      [fig.id+'.svg']:artwork,
      ['data/'+fig.id+'.json']:json(data),
      ['pdf/'+fig.id+'.pdf']:pdf,
    };
    for (const dpi of [300,600]) {
      outputs['previews/'+dpi+'dpi/'+fig.id+'.png'] = await sharp(Buffer.from(artwork),{density:dpi*8*72/1600})
        .resize(dpi*8,dpi*4.5)
        .withMetadata({density:dpi})
        .png({compressionLevel:9})
        .toBuffer();
    }
    for (const [file,bytes] of Object.entries(outputs)) {
      await writeArtifact(file,bytes);
      files[file] = sha256(bytes);
    }
  }
} finally {
  await browser.close();
}

const readme = '# 国赛技术图件包\n\n'+
  'SVG 为母版，PDF 为 8 × 4.5 英寸单页矢量印刷版。PNG 预览包含 300 和 600 DPI 两档，画布比例均为 16:9。完整图注见 CAPTIONS.md，逐图来源见 data 目录，SHA-256 校验见 manifest.json。\n\n'+
  '范围限登记合成仿真。正式发布对象为 '+sourceRelease+'。\n\n'+
  '再生成时运行 `node scripts/generate_national_final_figures.mjs`。依赖 sharp 和 Playwright。可通过 NODE_PATH 指向依赖目录，通过 BROWSER_EXECUTABLE 选择 Chromium 浏览器。\n';
const captions = '# 国赛技术图件图注\n\n'+figures.map(fig=>'## '+fig.id+'\n\n'+fig.caption+'\n').join('\n');
for (const [file,content] of Object.entries({'README.md':readme,'CAPTIONS.md':captions})) {
  await writeArtifact(file,content);
  files[file] = sha256(content);
}

const deliveryFiles = {};
async function copyArtifact(file) {
  const target = join(root,delivery,file);
  await mkdir(dirname(target),{recursive:true});
  await copyFile(join(root,pack,file),target);
  return sha256(await read(delivery+'/'+file));
}
for (const file of Object.keys(files).sort()) {
  const delivered = await copyArtifact(file);
  equal(delivered,files[file],file);
  deliveryFiles[delivery+'/'+file] = delivered;
}
await writeArtifact('manifest.json',json({
  generated_at:generatedAt,
  status:'final_for_national_review',
  source_release:sourceRelease,
  source_sha256:{[registryPath]:sha256(await read(registryPath)),[releasePath]:sha256(releaseBytes),[publicPath]:sha256(await read(publicPath))},
  figures:figures.map(fig=>fig.id),
  files:Object.fromEntries(Object.entries(files).sort(([a],[b])=>a<b?-1:1)),
  delivery_files:deliveryFiles,
}));
await copyArtifact('manifest.json');
console.log('Generated five figures and mirrored all 28 pack files.');
