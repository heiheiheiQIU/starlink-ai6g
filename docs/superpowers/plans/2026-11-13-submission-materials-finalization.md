# 星地智调提交材料完善 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 完成名称、报告、PPT、视频脚本、佐证材料和复现入口的一体化提交版本。

**Architecture:** 以现有统一发布对象和工程平台为唯一事实源，分别由报告构建器、PPT构建器和提交材料文档消费。历史证据保持不可变，对外材料通过合同测试约束名称、摘要长度、章节、正式结果口径和匿名要求。

**Tech Stack:** Markdown、python-docx、OOXML、Node.js、@oai/artifact-tool、React/Vite、PowerShell、FFmpeg

**Spec:** `docs/superpowers/specs/2026-11-13-submission-materials-finalization-design.md`

## Global Constraints

- 对外作品名称为“星地智调：AI+6G健康感知通信调度”，长度18字符。
- 历史证据、冻结回执、发布对象和Git历史不得批量改写。
- 正式实验保持180条轨迹、540次运行、EDF 46.54%、Value 51.15%、Learned 0%，两组结论均为负。
- 报告采用官方场景设计七章，作品简介和场景摘要分别为300至500字。
- 视频为MP4、3至5分钟、300MB以内。
- 报告、PPT和视频不得出现单位名称、LOGO、指导教师或可识别身份信息。

## Review Focus

- 新名称是否误改历史哈希绑定文件。
- 目录页码是否随最终分页正确更新。
- 图题、表题和正文之间是否存在拥挤或孤行。
- PPT丰富化是否损害统一视觉与主线节奏。
- 佐证材料是否把合成验证误写为真实试点。

---

### Task 1: 名称与提交合同

**Files:**
- Modify: `docs/report/report_v3.md`
- Modify: `scripts/presentation_story_v2.mjs`
- Modify: `frontend/src/`
- Create: `tests/submission_materials_contract.test.mjs`

- [ ] 编写失败测试，扫描对外材料中的旧长名称并验证新名称长度。
- [ ] 建立对外名称常量与允许保留的历史证据路径清单。
- [ ] 修改报告、PPT和前端可见名称。
- [ ] 运行合同测试与前端测试。

### Task 2: 官方模板报告完善

**Files:**
- Modify: `docs/report/report_v3.md`
- Modify: `scripts/build_report_docx.py`
- Modify: `tests/report_narrative_finalization.test.mjs`
- Modify: `tests/test_report_table_styles.py`
- Output: `docs/report/星地智调_作品方案_v4_提交版.docx`

- [ ] 增加目录、摘要长度、七章结构、引用和图表间距合同测试。
- [ ] 重写作品简介与场景摘要，保持不同功能且各300至500字。
- [ ] 为构建器加入静态目录、题注间距、图表保留和参考文献格式规则。
- [ ] 生成DOCX并逐页渲染检查，修复所有分页和间距问题。

### Task 3: PPT视觉与信息密度升级

**Files:**
- Modify: `scripts/presentation_story_v2.mjs`
- Modify: `scripts/presentation_layouts_v2.mjs`
- Modify: `scripts/build_presentation_v2.mjs`
- Modify: `tests/presentation_*.test.mjs`
- Output: `docs/presentation/generated/星地智调_主讲稿_v5_提交版.pptx`

- [ ] 为六种版式原型和20页结构编写合同测试。
- [ ] 按主讲逻辑分配全幅场景、业务图、流程、架构、数据、平台截图和证据链版式。
- [ ] 使用现有真实图件与截图，必要时补充原创主题视觉和可编辑数据图。
- [ ] 重导PPT，检查20页预览、包完整性、文本溢出和字体。

### Task 4: 视频操作与字幕脚本

**Files:**
- Create: `docs/submission/星地智调_演示视频录制与字幕脚本.md`

- [ ] 验证前后端启动命令和演示路径。
- [ ] 编写约3分30秒镜头表，包含操作、旁白、字幕、预期画面和备用动作。
- [ ] 增加OBS与FFmpeg参数、文件命名和300MB检查步骤。

### Task 5: 佐证材料与合规台账

**Files:**
- Create: `docs/submission/星地智调_佐证材料正文.md`
- Create: `docs/submission/星地智调_佐证材料编制说明.md`
- Output: `docs/submission/星地智调_佐证材料.docx`

- [ ] 建立证据目录，映射真实性、创新性、应用成效和复现性。
- [ ] 收录测试、正式运行、换机验收、发布哈希和平台截图。
- [ ] 增加第三方资源、生成式AI使用和未具备材料声明。
- [ ] 生成DOCX并逐页视觉核校。

### Task 6: 提交包与复现README

**Files:**
- Create: `docs/submission/README_提交与复现.md`
- Create: `docs/submission/SUBMISSION_MANIFEST.md`
- Modify: `README.md`

- [ ] 整理启动、演示、测试、导出、故障排查和材料对应关系。
- [ ] 建立提交文件树、命名规则、大小限制和上传前检查表。
- [ ] 生成交付物SHA256清单并核对链接。
- [ ] 执行最终合同、前端、报告、PPT与发布对象验证。
