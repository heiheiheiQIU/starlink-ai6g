import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';

const ROOT = path.resolve(import.meta.dirname, '..');
const read = (relative) => fs.readFileSync(path.join(ROOT, relative), 'utf8');

test('video script is a 3 to 5 minute executable recording plan', () => {
  const text = read('docs/submission/星地智调_演示视频录制与字幕脚本.md');
  for (const expected of ['03:30', 'uvicorn', 'pnpm --dir frontend dev', '任务决策', '智能研判', '结果追溯', '300 MB', 'ffmpeg']) {
    assert.match(text, new RegExp(expected.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
  }
  assert.doesNotMatch(text, /1[—-]2分钟/);
});

test('submission readme and manifest preserve reproducibility and official limits', () => {
  const readme = read('docs/submission/README_提交与复现.md');
  const manifest = read('docs/submission/SUBMISSION_MANIFEST.md');
  for (const expected of ['20字', '300—500字', '15 MB', '3—5分钟', '300 MB', 'PPT转PDF', '佐证材料']) {
    assert.match(`${readme}\n${manifest}`, new RegExp(expected.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
  }
  assert.match(readme, /180条.*540次/s);
  assert.match(readme, /EDF 46\.54%.*Value 51\.15%.*Learned 0%/s);
});

test('evidence narrative refuses nonexistent external credentials and states synthetic scope', () => {
  const text = `${read('docs/submission/星地智调_佐证材料正文.md')}\n${read('docs/submission/星地智调_佐证材料编制说明.md')}`;
  assert.match(text, /未提交.*专利.*软件著作权.*用户证明/s);
  assert.match(text, /合成仿真/);
  assert.match(text, /不等同于.*真实6G网络/);
  assert.match(text, /生成式AI/);
});
