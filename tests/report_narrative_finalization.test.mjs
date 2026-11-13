import assert from 'node:assert/strict';
import fs from 'node:fs';
import test from 'node:test';

const report = fs.readFileSync(new URL('../docs/report/report_v3.md', import.meta.url), 'utf8');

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
  for (const phrase of ['46.54%', '51.15%', '2160', 'result_signoff=accepted', 'result_signoff=pending', 'formal_verdict=负', '−46.54', '−51.15']) {
    assert.match(validation, new RegExp(phrase), `validation missing ${phrase}`);
  }
  assert.match(validation, /formal-v2-release-20261112-v1/);
  assert.match(validation, /规则基线.*可用|可用.*规则基线/s);
  assert.match(validation, /不得上线|阻止.*上线|上线校验/s);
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
