import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';

const pack = 'docs/figures/generated/v4/final';
const delivery = '晋级之路/Final_Product/06_实验数据与证据/图件包';
const figures = {
  'F01_业务冲突图': ['异常摘要','周期遥测','历史批量','权重','截止','载荷','健康','窗口'],
  'F02_AI6G闭环图': ['Observation','Scorer','Guard','Gateway','ACK','重传','丢包','能量','下一次观测'],
  'F03_评分约束协议分层图': ['任务 × 模式','窗口可见性','数据位置','单在途','能量储备','字节配额','发送','ACK','重传','去重','run_id','events','hash'],
  'F04_正式实验三策略裁决图': ['18 个工况','10 条轨迹','180 个输入','540/540','46.54%','51.15%','0%','Learned − EDF','Learned − Value','配对','未检出稳定差异','失败 0','缺失 0','重试 0'],
  'F05_模型上线门禁图': ['冻结','离线审计','登记域','拒绝','规则','下一版','2160/2160','fallback 0']
};
const contents = (dir, file) => readFileSync(dir + '/' + file);
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const forbidden = /真实卫星性能|真实 6G 性能|在轨验证通过|AI 增益|普遍优于|指导教师|指导老师|大学|学院|成员姓名|[A-Za-z]:[\\/]|\/Users\/|\/home\//;
test('signed release and full mirrored inventory', () => {
  assert.ok(existsSync('scripts/generate_national_final_figures.mjs'), 'missing final figure generator');
  const manifest = JSON.parse(contents(pack, 'manifest.json'));
  assert.equal(manifest.generated_at,'2026-11-28');
  assert.equal(manifest.status,'final_for_national_review');
  assert.equal(manifest.source_release,'formal-v2-release-20261112-v1');
  const expected = ['README.md','CAPTIONS.md',...Object.keys(figures).flatMap(id =>
    [id+'.svg','pdf/'+id+'.pdf','data/'+id+'.json',...['300','600'].map(d=>'previews/'+d+'dpi/'+id+'.png')])].sort();
  assert.deepEqual(Object.keys(manifest.files).sort(),expected);
  for (const name of expected) {
    const bytes = contents(pack,name);
    assert.equal(hash(bytes),manifest.files[name],name);
    assert.equal(hash(contents(delivery,name)),manifest.delivery_files[delivery+'/'+name],name);
    assert.deepEqual(contents(delivery,name),bytes);
    if (/\.(md|json|svg)$/.test(name)) {
      const content = bytes.toString().replace('xmlns="http://www.w3.org/2000/svg"', '');
      assert.doesNotMatch(content, forbidden, name);
    }
  }
  for (const [source, sha] of Object.entries(manifest.source_sha256)) {
    assert.equal(hash(readFileSync(source)), sha, source);
  }
  assert.equal(Object.keys(manifest.delivery_files).length, expected.length);
  assert.deepEqual(contents(pack,'manifest.json'),contents(delivery,'manifest.json'));
});
for (const [id,required] of Object.entries(figures)) test(id+' artwork, provenance and print formats', () => {
  assert.ok(existsSync(pack+'/'+id+'.svg'), 'missing '+id);
  const svg = contents(pack,id+'.svg').toString();
  assert.match(svg,/viewBox="0 0 1600 900"/);
  assert.match(svg,/fill="#FFFFFF"/i);
  assert.doesNotMatch(svg,/<filter|gradient|<circle/i);
  for (const word of [...required,'证据','范围','合成']) assert.ok(svg.includes(word),word);
  if (id.startsWith('F04')) {
    assert.equal((svg.match(/>负</g) ?? []).length, 2);
    assert.doesNotMatch(svg, /暂缓发布|pending|Hybrid/);
    assert.equal((svg.match(/未完成/g) ?? []).length, 1);
    assert.match(svg, /未完成｜运行或复核尚未闭合/);
    for (const rate of ['46.54%', '51.15%', '0%']) assert.ok(svg.includes('>'+rate+'</text>'), rate);
  }
  const data = JSON.parse(contents(pack,'data/'+id+'.json'));
  assert.equal(data.id,id);
  assert.ok(data.scope && data.source_paths.length);
  for(const source of data.source_paths) assert.ok(existsSync(source),source);
  const visible = [...svg.matchAll(/<text[^>]*>(.*?)<\/text>/g)].map(m=>m[1]);
  const expectedNumeric = visible.filter(text => /\d/.test(text.replaceAll('6G', '')));
  assert.deepEqual(data.numeric_labels.map(label => label.text).sort(), expectedNumeric.sort());
  for (const label of data.numeric_labels) {
    assert.ok(data.source_paths.includes(label.source_path), label.text);
    assert.equal(label.scope, data.scope);
  }
  if (id.startsWith('F04')) {
    const retry = data.numeric_labels.find(label => label.text === '重试 0');
    assert.equal(retry?.source_path, 'docs/report/claim_values.json');
    assert.equal(retry?.claim_id, 'claim-X1');
    const runs = data.numeric_labels.find(label => label.text.startsWith('540/540'));
    assert.equal(runs?.source_path, 'docs/evidence/B/unified_release_2026-11-12/release.json');
    assert.doesNotMatch(runs.text, /重试/);
  }
  if (id.startsWith('F05')) {
    const idle = data.numeric_labels.find(label => label.text.startsWith('2160/2160'));
    assert.equal(idle?.source_path, 'docs/report/claim_values.json');
    assert.equal(idle?.claim_id, 'claim-X3');
    const fallback = data.numeric_labels.find(label => label.text === 'fallback 0');
    assert.equal(fallback?.source_path, 'docs/evidence/B/unified_release_2026-11-12/release.json');
  }
  const pdf=contents(pack,'pdf/'+id+'.pdf').toString('latin1');
  assert.ok(pdf.startsWith('%PDF-') && pdf.includes('%%EOF'));
  assert.equal((pdf.match(/\/Type \/Page\b/g)??[]).length,1);
  assert.match(pdf, /\/MediaBox \[0 0 576 324\]/);
  for(const dpi of [300,600]) {
    const png=contents(pack,'previews/'+dpi+'dpi/'+id+'.png');
    assert.equal(png.subarray(1,4).toString(),'PNG');
    assert.equal(png.readUInt32BE(16),dpi*8);
    assert.equal(png.readUInt32BE(20),dpi*4.5);
    const physical = png.indexOf('pHYs');
    assert.ok(physical > 0);
    assert.equal(png.readUInt32BE(physical + 4), Math.round(dpi / 0.0254));
    assert.equal(png.readUInt32BE(physical + 8), Math.round(dpi / 0.0254));
    assert.equal(png.readUInt8(physical + 12), 1);
  }
});
