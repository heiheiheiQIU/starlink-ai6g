import assert from 'node:assert/strict';
import fs from 'node:fs';
import test from 'node:test';

const report = fs.readFileSync(new URL('../docs/report/report_v3.md', import.meta.url), 'utf8');
const thesis = '健康状态改变信息价值，6G链路状态改变可传方式，AI在二者联合状态上估值。';

function between(start, end) {
  const from = report.indexOf(start);
  const to = report.indexOf(end, from + start.length);
  assert.ok(from >= 0 && to > from, `missing report section: ${start} ... ${end}`);
  return report.slice(from + start.length, to);
}

test('introduction defines the value chain before the model boundary', () => {
  const introduction = between('## 作品简介', '## 一、场景概述');
  const chineseCharacters = introduction.match(/[\u3400-\u9fff]/g)?.length ?? 0;
  assert.ok(chineseCharacters >= 300 && chineseCharacters <= 500, `introduction has ${chineseCharacters} Chinese characters`);
  for (const phrase of ['健康感知', 'task×mode', '约束解码', '540/540']) {
    assert.match(introduction, new RegExp(phrase), `introduction missing ${phrase}`);
  }
  assert.doesNotMatch(introduction, /2160|95%置信区间|全idle|全 idle/);
  assert.match(introduction, /域外|上线校验|适用边界/);
});

test('the same thesis frames the introduction and the design principles', () => {
  assert.ok(between('## 作品简介', '## 一、场景概述').includes(thesis));
  assert.ok(between('## 三、场景方案设计', '### （二）总体架构与业务流程').includes(thesis));
});

test('the report binds the five national-final figures among twelve labeled figures', () => {
  const figures = [...report.matchAll(/<!-- (fig:[\w-]+) \| ([^\n]+?) -->\n!\[\]\(([^)]+)\)/g)];
  assert.equal(figures.length, 12);
  assert.equal(new Set(figures.map(([, label]) => label)).size, 12);
  const expected = {
    'fig:business-conflict': 'F01_业务冲突图.svg',
    'fig:ai6g-coupling': 'F02_AI6G闭环图.svg',
    'fig:architecture': 'F03_评分约束协议分层图.svg',
    'fig:formal-protocol': 'F04_正式实验三策略裁决图.svg',
    'fig:model-gate': 'F05_模型上线门禁图.svg',
  };
  for (const [label, name] of Object.entries(expected)) {
    const figure = figures.find(([, candidate]) => candidate === label);
    assert.equal(figure?.[3], `docs/figures/generated/v4/final/${name}`);
    assert.ok(fs.existsSync(new URL(`../${figure[3]}`, import.meta.url)));
  }
});

test('an unnumbered architecture strip immediately precedes the signed F03 figure', () => {
  const architecture = between('### （二）总体架构与业务流程', '### （三）六步流程展开');
  assert.match(architecture, /::: \{custom-style="Architecture Strip"\}\s*业务观测 → AI估值 → 安全约束 → 协议执行与证据\s*:::\s*<!-- fig:architecture \|/);
});

test('current capabilities and planned validation are compared side by side', () => {
  const maturity = between('### （一）技术成熟度与依赖条件', '### （二）实施路径与里程碑');
  assert.match(maturity, /\| 当前能力 \| 规划能力 \|/);
  for (const phrase of ['登记合成仿真', '离线工程复现', '证据链复核', '半实物联调', '在轨影子运行与试点验证']) {
    assert.ok(maturity.includes(phrase), `maturity comparison missing ${phrase}`);
  }
});

test('semantic cross-references resolve and appendices are peer chapters', () => {
  const definitions = [...report.matchAll(/<!-- ((?:eq|tab|fig):[\w-]+)(?: \| [^\n]+?)? -->/g)]
    .map(([, label]) => label);
  assert.equal(new Set(definitions).size, definitions.length);
  for (const [, label] of report.matchAll(/(?:式|表|图)\(((?:eq|tab|fig):[\w-]+)\)/g)) {
    assert.ok(definitions.includes(label), `missing label ${label}`);
  }
  assert.deepEqual([...report.matchAll(/^## 附录([AB])：/gm)].map(([, letter]) => letter), ['A', 'B']);
  assert.deepEqual([...report.matchAll(/^\[(\d+)\]/gm)].map(([, number]) => Number(number)), [1, 2, 3, 4, 5, 6, 7, 8]);
});

test('deployment scopes the two signed offline receipts to their own packages', () => {
  const deployment = between('### （七）系统组成与部署方案', '### （八）任务生命周期逐步走查');
  const secondMachine = deployment.split('\n\n').find(block => block.includes('{{claim-R1}}'));
  const cleanFolder = deployment.split('\n\n').find(block => block.includes('{{claim-R2}}'));
  assert.match(secondMachine ?? '', /2026年11月10日.*原离线包.*第二台物理机器/);
  assert.match(cleanFolder ?? '', /2026年11月13日.*完整离线包.*单台.*全新解压目录/);
  for (const figure of ['131', '8份', '77', '4个集合', '22.85秒']) {
    assert.ok(cleanFolder.includes(figure), `complete-package receipt missing ${figure}`);
    assert.ok(!secondMachine.includes(figure), `second-machine receipt conflates ${figure}`);
  }
  assert.doesNotMatch(cleanFolder, /第二台|两台/);
  const index = between('### 主张—证据索引', '## 附录B');
  assert.match(index, /\| claim-R2 \|[^\n]*11月13日[^\n]*单机[^\n]*全新解压目录/);
});

test('the walkthrough motivates coverage without delimiting policy differences', () => {
  const walkthrough = between('### （八）任务生命周期逐步走查', '## 四、技术落地性');
  assert.match(walkthrough, /走查结论[^\n]*期限冲突[^\n]*能量门槛[^\n]*登记实验/);
  assert.doesNotMatch(walkthrough, /差异只在|差异仅在/);
});

test('scene summary is a standalone 300 to 500 character official-template section', () => {
  const summary = between('### （六）场景摘要', '## 二、场景需求分析');
  const chineseCharacters = summary.match(/[\u3400-\u9fff]/g)?.length ?? 0;
  assert.ok(chineseCharacters >= 300 && chineseCharacters <= 500, `scene summary has ${chineseCharacters} Chinese characters`);
  assert.doesNotMatch(summary, /见上文|同作品简介|参见作品简介/);
  for (const phrase of ['真实业务', 'AI', '6G', '约束解码', '工程平台', '540/540', '适用边界']) {
    assert.match(summary, new RegExp(phrase), `scene summary missing ${phrase}`);
  }
});

test('background explains six causal layers instead of relying on policy slogans', () => {
  const background = between('### （二）场景背景与业务需求来源', '### （三）场景要素与角色');
  for (const label of [
    '网络演进层', '产业运营层', '资源约束层',
    '任务冲突层', '方法缺口层', '技术必要性层',
  ]) {
    assert.match(background, new RegExp(`\\*\\*${label}`), `background missing ${label}`);
  }
  const chineseCharacters = background.match(/[\u3400-\u9fff]/g)?.length ?? 0;
  assert.ok(chineseCharacters >= 2500 && chineseCharacters <= 3500, `background has ${chineseCharacters} Chinese characters`);
});

test('formal-result narrative leads with completeness and preserves every limitation', () => {
  const validation = between('### （四）验证情况', '### （五）风险与缓解');
  assert.ok(validation.indexOf('540/540') < validation.indexOf('2160'), 'completion evidence must precede detailed model limitation');
  for (const phrase of ['180条', '540/540', '46.54%', '51.15%', '0%', '2160/2160', '回退（fallback）为0', '两组正式结论均为“负”', '−46.54', '−51.15']) {
    assert.ok(validation.includes(phrase), `validation missing ${phrase}`);
  }
  assert.match(validation, /formal-v2-release-20261112-v1/);
  assert.match(validation, /模型上线校验未通过.*规则基线继续服务.*模型不进入生产/s);
  const otherSections = report.replace(validation, '');
  assert.doesNotMatch(otherSections, /46\.54%|51\.15%|2160\/2160|全\s*idle/);
});

test('deployment value distinguishes three reusable paths and current boundaries', () => {
  const value = between('## 五、产业价值与推广', '## 六、团队与保障');
  for (const phrase of ['测运控决策辅助', '星座批量运维', '间歇链路', '已经实现', '可适配', '规划验证']) {
    assert.match(value, new RegExp(phrase), `deployment section missing ${phrase}`);
  }
});

test('report has no stale A-review dependency', () => {
  assert.doesNotMatch(report, /A发布复核中|A的现实成员结果复核尚未闭合|仍待A完成结果复核/);
});
