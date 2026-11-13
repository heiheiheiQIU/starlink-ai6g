import assert from 'node:assert/strict';
import test from 'node:test';

const REQUIRED_FIELDS = [
  'id', 'section', 'title', 'claim', 'layout', 'evidence',
  'supportingFacts', 'businessMeaning', 'sourceNote', 'status',
];

test('story contract defines 15 main slides and 5 backup slides', async () => {
  const { MAIN_SLIDES, BACKUP_SLIDES } = await import('../scripts/presentation_story_v2.mjs');
  assert.equal(MAIN_SLIDES.length, 15);
  assert.equal(BACKUP_SLIDES.length, 5);
  assert.deepEqual(MAIN_SLIDES.map((slide) => slide.id), Array.from({ length: 15 }, (_, i) => `S${i + 1}`));
  assert.deepEqual(BACKUP_SLIDES.map((slide) => slide.id), ['B1', 'B2', 'B3', 'B4', 'B5']);
});

test('body slides carry evidence explanation and business meaning', async () => {
  const { MAIN_SLIDES, BACKUP_SLIDES } = await import('../scripts/presentation_story_v2.mjs');
  for (const slide of [...MAIN_SLIDES.slice(1, 14), ...BACKUP_SLIDES]) {
    for (const field of REQUIRED_FIELDS) assert.ok(Object.hasOwn(slide, field), `${slide.id} missing ${field}`);
    assert.ok(slide.evidence.length >= 1, `${slide.id} needs a primary evidence item`);
    assert.ok(slide.supportingFacts.length >= 2, `${slide.id} needs at least two supporting facts`);
    assert.ok(slide.businessMeaning.trim().length >= 12, `${slide.id} needs a concrete business meaning`);
    assert.ok(slide.sourceNote.trim().length >= 8, `${slide.id} needs a source or scope note`);
  }
});

test('visible copy preserves evidence and safety boundaries', async () => {
  const { MAIN_SLIDES, BACKUP_SLIDES, SLIDE_GUARDRAILS } = await import('../scripts/presentation_story_v2.mjs');
  const visible = JSON.stringify([...MAIN_SLIDES, ...BACKUP_SLIDES]);
  for (const forbidden of ['绝对安全', '不能被突破', '全面优于', '真实在轨部署']) {
    assert.ok(!visible.includes(forbidden), `forbidden claim: ${forbidden}`);
  }
  assert.deepEqual(SLIDE_GUARDRAILS.formalResultVocabulary, ['胜', '等效', '负', '未完成']);
  const result = MAIN_SLIDES[11];
  assert.equal(result.status, '负结果已发布');
  assert.match(`${result.title}${result.claim}${result.businessMeaning}${result.sourceNote}`, /统一发布|发布对象/);
  assert.match(JSON.stringify(SLIDE_GUARDRAILS.formalResultVocabulary), /胜.*等效.*负.*未完成/);
  assert.match(JSON.stringify(result), /540\/540/);
  assert.match(JSON.stringify(result), /46\.54%/);
  assert.match(JSON.stringify(result), /51\.15%/);
  assert.match(JSON.stringify(result), /2160/);
  assert.doesNotMatch(visible, /当前可计入材料的输入0条|正式运行0次|换机验收尚待完成/);
  assert.doesNotMatch(JSON.stringify(MAIN_SLIDES), /合同Schema|三方验收记录|主张门禁/);
});

test('main talk follows the approved value-first competition sequence', async () => {
  const { MAIN_SLIDES } = await import('../scripts/presentation_story_v2.mjs');
  const requiredSubjects = [
    [1, /6G.*运营|运营.*压力/],
    [3, /业务需求|度量目标/],
    [8, /工程平台|交互/],
    [9, /参数.*事件.*指标|事件.*指标/],
    [10, /540次|共享轨迹/],
    [11, /上线校验|规则基线/],
    [12, /核心创新|方案差异/],
    [13, /部署|推广/],
  ];
  for (const [index, pattern] of requiredSubjects) {
    assert.match(`${MAIN_SLIDES[index].title}${MAIN_SLIDES[index].claim}`, pattern, `S${index + 1} has the wrong subject`);
  }
  assert.doesNotMatch(JSON.stringify(MAIN_SLIDES[14]), /0%|2160|全 ?idle|退化/);
});

test('only the model release gate slide foregrounds the detailed negative result', async () => {
  const { MAIN_SLIDES } = await import('../scripts/presentation_story_v2.mjs');
  const detailed = MAIN_SLIDES.filter((slide) => /2160|Learned 0%|Learned为0%/.test(JSON.stringify(slide)));
  assert.deepEqual(detailed.map((slide) => slide.id), ['S12']);
  assert.match(MAIN_SLIDES[11].title, /上线校验|规则基线/);
  assert.doesNotMatch(MAIN_SLIDES[11].title, /退化|失败|全 ?idle/);
  assert.match(JSON.stringify(MAIN_SLIDES[11]), /540\/540/);
  assert.match(JSON.stringify(MAIN_SLIDES[11]), /46\.54%/);
  assert.match(JSON.stringify(MAIN_SLIDES[11]), /51\.15%/);
  assert.match(JSON.stringify(MAIN_SLIDES[11]), /2160/);
});

test('guard slide distinguishes observed feasibility from simulated truth', async () => {
  const { MAIN_SLIDES } = await import('../scripts/presentation_story_v2.mjs');
  const guard = MAIN_SLIDES[7];
  const text = JSON.stringify(guard);
  assert.match(text, /观测条件/);
  assert.match(text, /仿真真值/);
  assert.match(text, /回退/);
});

test('formal verification dashboard carries distinct input run and release stamps', async () => {
  const { MAIN_SLIDES } = await import('../scripts/presentation_story_v2.mjs');
  const formal = MAIN_SLIDES[10];
  assert.deepEqual(formal.evidenceStamps.map((item) => item.label), ['登记输入', '策略运行', '发布校验']);
  assert.deepEqual(formal.evidenceStamps.map((item) => item.value), ['180', '540/540', 'HASH']);
});
