# 国赛技术报告合规修订 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在不覆盖v4提交版、不改写实验事实的前提下，生成补齐官方封面、AI辅助使用披露和官方正文格式的v5国赛合规候选。

**Architecture:** 以已通过事实和视觉核收的v4 DOCX为只读输入，使用独立的可测试补丁脚本修改封面、附录声明、样式和元数据。输出另存为v5，并经过自动化结构检查、DOCX渲染和逐页视觉检查。

**Tech Stack:** Python 3、python-docx、OOXML、Codex文档渲染器。

**Spec:** `docs/presentation/星地智调_主讲稿_v8_国赛修改优化执行方案_2026-11-29.md`及官方场景设计模板。

## Global Constraints

- 不覆盖`docs/report/星地智调_作品方案_v4_提交版.docx`。
- 团队名称固定为“对对队”，参赛编号固定为`AIC-2026-22938744`。
- 日期使用`2026年11月29日`。
- 不新增或修改任何正式实验数字。
- 不出现学校、学院、指导老师和个人身份信息。
- 正文采用宋体小四、单倍行距；一级至三级标题左对齐。

## Review Focus

- 封面新增内容不得把目录挤回封面页。
- AI辅助说明必须披露用途，但不得把AI写成实验事实来源。
- 既有矢量图、公式、表格和页眉不得丢失。
- TOC字段、页码字段和元数据必须保留或更新。
- 输出必须能在Word与无头渲染器中正常打开。

---

### Task 1: 建立合规回归测试

**Files:**
- Create: `scripts/tests/test_finalize_national_final_report.py`

- [ ] 编写封面、AI声明、单倍行距、标题左对齐、元数据清理和源文件不变测试。
- [ ] 运行测试并确认因补丁脚本不存在而失败。

### Task 2: 实现只读输入的合规补丁

**Files:**
- Create: `scripts/docs/finalize_national_final_report.py`
- Create: `docs/report/星地智调_作品方案_v5_国赛合规候选.docx`

- [ ] 复制v4到v5，不原位编辑。
- [ ] 补齐比赛名称、赛道、方案类型、团队名称、参赛编号和日期。
- [ ] 在附录B末尾增加生成式AI辅助使用说明。
- [ ] 统一正文行距、标题对齐与元数据。
- [ ] 运行新增测试并确认通过。

### Task 3: 渲染与逐页核验

**Files:**
- Verify: `docs/report/星地智调_作品方案_v5_国赛合规候选.docx`

- [ ] 使用Codex捆绑的文档渲染器生成逐页PNG。
- [ ] 检查封面、目录、图1、正式结果页、参考文献和附录页。
- [ ] 检查无裁切、重叠、乱码、丢图、表格断裂和标题居中。
- [ ] 运行报告专项测试与Git差异检查。
