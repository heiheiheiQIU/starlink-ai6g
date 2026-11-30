# 国赛可信AI与视觉增强冲刺实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在不重训、不替换冻结模型、不改写540次正式结果的前提下，于2026年12月1日20:00前完成训练域覆盖诊断、7分钟答辩叙事、官方背景页、专业总图、关键动效与离线演示增强。

**Architecture:** 新增的训练域覆盖诊断器只读取冻结训练数据、现有`Observation`和23维公开特征，输出可追溯的诊断报告，不参与正式策略排名。展示层将诊断报告、现有Guard和规则回退组织成“模型准入”闭环；PPT与技术方案共用同一组事实、SVG图件和来源脚注。

**Tech Stack:** Python 3.12、Pydantic、NumPy、FastAPI、React/TypeScript、Vite、SVG、PowerPoint、Microsoft Word、Git/GitHub。

**Spec:** `docs/superpowers/plans/2026-11-27-national-final-defense-optimization.md`中“2026年11月27日参赛指南增量裁决”和本计划Global Constraints共同构成执行约束。

## Global Constraints

- 正式实验固定为180条输入、540/540次运行、EDF 46.54%、Value 51.15%、Learned 0%，两组比较均为“负”。
- 不重训、不替换`a-n3-mlp-v1`，不把诊断器或任何新逻辑混入正式策略集合。
- 新模块只能表述为“训练域覆盖诊断”“模型准入诊断”或“工程诊断”，不得称为新的性能模型或AI增益。
- 诊断输入只能来自冻结训练来源和决策时刻公开`Observation`，不得读取未来随机值、仿真真值或正式结果标签。
- 不增加大型第三方依赖；后端继续使用现有Python、Pydantic和NumPy能力。
- 11月29日12:00为算法增强停止线；未稳定输出可复现JSON即撤下前端入口，只保留方法设计备查页。
- 11月30日完成人员信息填报并形成平台作品候选，12月1日20:00冻结作品更新与现场答辩包，12月2日完成平台更新、上传和回验。
- PPT正式主讲路径为7分钟，系统演示75秒，专家质询3分钟。
- 答辩材料不得出现院校、指导老师、个人作者元数据或API密钥。

## Review Focus

- **未来信息泄漏：** 诊断器必须只消费`Observation`编码和冻结训练域统计；测试必须证明额外真值字段无法进入诊断。
- **诊断被误用为策略：** API和前端必须明确`advisory_only=true`，不得改变`Decision`、`CandidateScore`或正式结果。
- **小样本过度解释：** 仅报告训练域覆盖、越界字段和准入建议，不使用“准确率”“泛化能力”“提升百分比”。
- **零方差字段：** 训练域中丢失率为0等常量字段必须使用显式范围判断，不能以除零或任意z分数掩盖偏移。
- **离线演示退化：** 无网络、无模型API或诊断文件缺失时，系统仍展示本地证据并给出清晰状态，不允许白屏或伪造结果。

---

## Task 1：成员A实现训练域覆盖诊断器

**Files:**
- Create: `backend/policies/domain_coverage.py`
- Create: `tests/test_domain_coverage.py`
- Read: `data/teacher/a_n3_20_v2/samples.jsonl`
- Read: `data/teacher/a_n3_20_v2/splits.json`
- Reuse: `training/policy_features.py`

**Interfaces:**
- Consumes: `encode_observation(observation: Observation) -> EncodedObservation`及冻结训练样本中的公开观测。
- Produces: `diagnose_domain_coverage(observation: Observation, *, reference_path: Path | None = None) -> DomainCoverageReport`。
- `DomainCoverageReport`固定字段：`schema_version`、`model_version`、`advisory_only`、`coverage_score`、`recommendation`、`shifted_features`、`feature_checks`、`reference_sha256`。
- `recommendation`仅允许`within_reference`、`review_required`、`reject_for_deployment`。

- [ ] **Step 1: 编写失败测试**

在`tests/test_domain_coverage.py`覆盖：冻结训练样本得到`within_reference`；非零`next_robust_loss_prob`/`next_fast_loss_prob`相对零损失训练域必须进入`shifted_features`；NaN/Inf拒绝；报告固定`advisory_only=true`；输入对象在调用前后逐字节序列化一致。

- [ ] **Step 2: 运行测试确认RED**

Run: `pytest -q tests/test_domain_coverage.py`

Expected: 因`backend.policies.domain_coverage`不存在而失败。

- [ ] **Step 3: 实现冻结训练域统计与诊断**

读取训练split对应样本并复用`encode_observation`生成23维特征范围。非常量字段使用训练最小值/最大值和标准化距离共同标记；常量字段只要偏离冻结值即标记。`coverage_score`定义为未越界特征数/受检特征总数，只用于覆盖描述，不解释为概率。

- [ ] **Step 4: 运行定向和关联测试**

Run: `pytest -q tests/test_domain_coverage.py tests/test_policy_features.py tests/test_learned_policy.py`

Expected: 全部通过，且原`score_actions()`输出不变。

- [ ] **Step 5: 生成两份冻结诊断样例**

Create:
- `docs/evidence/A/national_final_domain_coverage_2026-11-28/within_reference.json`
- `docs/evidence/A/national_final_domain_coverage_2026-11-28/random_loss_shift.json`
- `docs/evidence/A/national_final_domain_coverage_2026-11-28/README.md`

README必须写明：诊断器不改变正式策略、不构成AI增益、当前样本仅解释训练域与正式随机丢失环境的差异。

- [ ] **Step 6: 提交A任务**

Run: `git add backend/policies/domain_coverage.py tests/test_domain_coverage.py docs/evidence/A/national_final_domain_coverage_2026-11-28 && git commit -m "feat: add advisory training-domain coverage diagnostics"`

---

## Task 2：成员B提供只读诊断API与前端准入视图

**Files:**
- Create: `backend/api/domain_coverage.py`
- Modify: `backend/api/main.py`
- Create: `backend/api/tests/test_domain_coverage_api.py`
- Create: `frontend/src/api/domainCoverage.ts`
- Create: `frontend/src/components/DomainCoveragePanel.tsx`
- Create: `frontend/src/components/DomainCoveragePanel.test.tsx`
- Modify: `frontend/src/pages/FlowWorkspace.tsx`

**Interfaces:**
- Consumes: Task 1的`DomainCoverageReport`。
- Produces: `POST /diagnostics/domain-coverage`，请求为现有`Observation`JSON，响应保持Task 1字段原样。
- 前端只展示覆盖分数、越界字段、准入建议和“仅作工程诊断”说明。

- [ ] **Step 1: 编写API失败测试**

测试域内、随机丢失域外、非法Observation返回422、响应包含`advisory_only=true`，并证明调用前后run结果与Decision不变。

- [ ] **Step 2: 运行API测试确认RED**

Run: `pytest -q backend/api/tests/test_domain_coverage_api.py`

Expected: 路由不存在而失败。

- [ ] **Step 3: 实现只读API**

API不得写运行目录、不得调用策略runner、不得修改正式状态；诊断失败返回结构化错误，不回落成虚假“域内”。

- [ ] **Step 4: 编写前端失败测试**

测试三种状态：域内绿色、复核橙色、拒绝红色；无响应时显示“诊断不可用，调度流程未受影响”；所有状态均显示“仅作工程诊断”。

- [ ] **Step 5: 实现前端组件并接入流程页**

组件放在AI评分与Guard之间，视觉上表达“诊断影响模型准入说明，不直接下发动作”。不得增加新的主导航页。

- [ ] **Step 6: 运行前后端验证**

Run: `pytest -q backend/api/tests/test_domain_coverage_api.py tests/test_domain_coverage.py`

Run: `pnpm --dir frontend test -- DomainCoveragePanel FlowWorkspace`

Run: `pnpm --dir frontend build`

Expected: 三条命令全部通过。

- [ ] **Step 7: 提交B工程接入**

Run: `git add backend/api frontend/src && git commit -m "feat: expose advisory model admission diagnostics"`

---

## Task 3：成员A/B制作共用专业总图

**Files:**
- Create: `docs/figures/generated/v5/report/C-F10_AI6G可信调度全流程总图.svg`
- Create: `docs/figures/generated/v5/report/previews/C-F10_AI6G可信调度全流程总图.png`
- Create: `docs/figures/generated/v5/report/CAPTIONS.md`
- Create: `docs/figures/generated/v5/report/manifest.json`
- Test: `tests/test_national_final_figures.py`

**Interfaces:**
- Consumes: Task 1的诊断字段、现有六步业务链、Guard五类约束、Gateway事件和证据链。
- Produces: 报告白底SVG和PPT深色重排版所需的分组结构。

- [ ] **Step 1: 编写图件合同测试**

验证SVG包含五个阶段标题“业务输入、训练域诊断、候选估值与约束、协议执行、结果与证据”，包含`advisory_only`语义、图注和来源，不含学校、指导老师、个人姓名或未验证性能数字。

- [ ] **Step 2: 设计单张纵向流程总图**

采用用户参考图的层级优点，但不照抄：五个横向阶段按自上而下组织，实线为业务/数据流，虚线为反馈/审计流；蓝色表示链路，青绿表示正常执行，橙色表示诊断，红色仅表示拒绝或风险。

- [ ] **Step 3: 加入完整图题与图注**

图题：`图X AI健康感知与6G星地传输的可信调度全流程`。图注明确训练域诊断不参与正式策略比较，当前结论仍为两组“负”。

- [ ] **Step 4: 渲染并目视检查**

Run: 现有图件生成/预览命令。

Expected: SVG可编辑，PNG清晰；无箭头穿框、字号过小、标题重复、图注与图分离。

- [ ] **Step 5: 运行图件测试并提交**

Run: `pytest -q tests/test_national_final_figures.py scripts/tests/test_scientific_report_figures.py`

Run: `git add docs/figures/generated/v5 tests/test_national_final_figures.py && git commit -m "docs: add national-final trustworthy AI6G workflow figure"`

---

## Task 4：成员B重构7分钟PPT并增加克制动效

**Files:**
- Modify: `scripts/presentation_story_v2.mjs`
- Modify: `scripts/build_presentation_v2.mjs`
- Modify: `scripts/presentation_layouts_v2.mjs`
- Test: `tests/presentation_story_v2.test.mjs`
- Test: `tests/presentation_build_v2.test.mjs`
- Output: `docs/presentation/generated/星地智调_国赛答辩_7分钟版.pptx`

**Interfaces:**
- Consumes: 工信部卫星通信指导意见、IMT-2030白皮书、Task 3总图、Task 2前端画面和统一发布事实。
- Produces: 11页主讲路径+备查页，主讲不超过7分钟。

- [ ] **Step 1: 编写叙事与身份门禁测试**

验证第1页含参赛编号和准确团队名称；所有页面不含学校、学院、指导老师、个人姓名；主讲页为11页；正式数字与统一发布一致；白皮书和工信部来源可追溯。

- [ ] **Step 2: 将原15页主讲压缩为11页**

主讲顺序固定为：价值主张、官方背景与业务缺口、窗口任务冲突、业务技术闭环、AI+6G双向耦合、可信准入与规则回退、75秒真实演示、540次验证、正式结果与门禁、机制创新与落地、总结。

- [ ] **Step 3: 重做官方背景页**

使用官方白皮书封面小图和原创空天地示意图，文字只保留“全域覆盖、AI与通信融合、NTN天地融合”及其与有限窗口调度的业务联系；脚注写明官方来源和年份。

- [ ] **Step 4: 添加五处逻辑动效**

仅对背景层级、闭环阶段、AI↔6G双向关系、180→540实验分流和结论收束使用Fade/Wipe/Morph。单页最多3次触发，总动效控制在25秒内；无动画PDF必须独立可读。

- [ ] **Step 5: 构建、渲染和逐页检查**

Run: `node scripts/build_presentation_v2.mjs`

Run: `node --test tests/presentation_story_v2.test.mjs tests/presentation_build_v2.test.mjs tests/presentation_layouts_v2.test.mjs`

Expected: PPTX生成，全部测试通过；每页标题、来源、主图、讲述目的和停留时间清晰。

- [ ] **Step 6: 提交PPT源与成品**

Run: `git add scripts tests docs/presentation/generated/星地智调_国赛答辩_7分钟版.pptx && git commit -m "docs: build seven-minute national-final defense deck"`

---

## Task 5：成员C更新技术方案与答辩口径

**Files:**
- Modify source: 内部协作包`01_技术方案/星地智调_国赛技术方案_内部编辑基线.docx`
- Create: `docs/defense/国赛7分钟答辩稿_2026-11-30.md`
- Create: `docs/defense/国赛高风险问答补充_2026-11-30.md`
- Create: `docs/materials/national_final_policy_sources.md`

**Interfaces:**
- Consumes: Task 1诊断证据、Task 3总图、Task 4页序。
- Produces: 与PPT、前端和正式结果一致的Word、PDF、答辩稿和问答。

- [ ] **Step 1: 在技术方案中新增“模型准入诊断”小节**

限定为工程诊断，说明输入、输出、常量字段范围判断、规则接管和适用边界；不得新增性能提升结论。

- [ ] **Step 2: 用Task 3总图替换重复或低信息密度图**

图下居中放图题，图注左对齐，正文首次引用时解释五阶段关系；保留现有数据图，不用总图替代实验证据。

- [ ] **Step 3: 更新官方背景与文献**

使用IMT-2030白皮书与工信部卫星通信指导意见，正文只写来源能够直接支持的主张；参考文献保持统一GB/T 7714风格。

- [ ] **Step 4: 更新7分钟稿和3分钟质询**

增加两个高风险问题：“新增诊断是否改变正式实验”“AI没有增益为什么仍保留AI”；答案采用结论、证据、边界三段式。

- [ ] **Step 5: 清除Word和PDF元数据**

清除作者、最后修改者、公司、学校、指导老师和个人路径；正文封面仅保留参赛编号与准确团队名称。

- [ ] **Step 6: Word渲染与逐页检查**

使用Documents技能的`render_docx.py`渲染全部页面，检查目录、标题层级、公式编号、三线表、图题、图注、文献和分页；修正后重新渲染。

- [ ] **Step 7: 提交材料源文件和口径**

最终Word、PDF先进入内部协作包，A/B/C三方签收后才复制到12月2日最终答辩包。

---

## Task 6：三方集成、停止线与冻结

- [ ] **11月29日12:00算法停止线：** Task 1/2若未稳定通过，撤下前端诊断入口；PPT只保留“下一阶段模型准入设计”，不得展示未完成运行结果。
- [ ] **11月30日候选预审：** A签技术事实，B签系统与PPT，C签文字与匿名；作品更新硬截止按组委会最新口径调整为12月2日。
- [ ] **12月1日17:00计时彩排：** 7分钟主讲至少连续通过两次，75秒演示主机/备机各一次。
- [ ] **12月1日20:00冻结：** 生成单一现场答辩文件夹、PPTX、PDF、技术方案、演示系统、备用录屏和SHA256清单。
- [ ] **12月2日平台更新与回验：** 另一台电脑断网解压、启动、播放、检索证据；完成作品更新和答辩材料上传后下载并比对SHA256。

## 完成定义

只有同时满足以下条件，才允许把新增能力写成“已实现”：

1. 诊断器对冻结域内和随机丢失域外样例给出可复现差异；
2. 诊断器不改变任何正式`Decision`和540次结果；
3. 新总图、PPT、Word和前端使用同一字段、术语和边界；
4. 7分钟主讲与75秒演示均连续两次不超时；
5. Word、PDF、PPTX和PDF元数据及可见内容均通过匿名检查；
6. 主机和备用机断网验收通过。

