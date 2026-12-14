# Project Closeout and Document Engineering Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将星地智调项目整理为可追溯的结项归档，并交付一套 Word 技术报告工程和一套 LaTeX 数学建模论文工程。

**Architecture:** 项目最终大文件继续由 `晋级之路/Final_Product` 唯一托管，`archive/project_closeout` 只保存知识索引、复盘和清单；通用文档工程放在 `toolkits/document_engineering`，不携带具体赛题事实。清理动作由清单驱动，仅删除固定、可再生且已验证处于项目根内的缓存。

**Tech Stack:** Markdown, CSV, PowerShell/Python 3, python-docx, OOXML, XeLaTeX template, Git, SHA-256

**Spec:** `docs/superpowers/specs/2026-12-14-project-closeout-document-engineering-design.md`

## Global Constraints

- 不覆盖或删除当前工作树既有未提交文件。
- 不改变正式实验、模型、报告、PPT、视频或最终参赛作品内容。
- 清理前生成路径、大小、文件数、理由和可再生方式清单。
- 最终作品只保留一个权威入口，不复制第二套“终版”。
- 通用模板不得含身份、密钥、绝对用户路径或具体赛题事实。
- Word 结构必须支持三线表、题注、交叉引用、公式、文献、目录和页码。
- 数模模板不硬编码当届截止时间、页数、AI 声明或题目参数。

## Review Focus

- 当前工作树脏状态：整理脚本不得误删或自动提交既有未跟踪文件。
- 重复目录判定：同名不等于重复，只有哈希或明确生成关系成立才可清理。
- Word 格式：样式存在不等于正文实际使用，验收同时检查结构与渲染。
- 通用化：模板必须扫描专属词、身份、路径和密钥模式。
- 冻结与复现：归档索引必须能从相对路径定位最终成果和正式证据。

---

### Task 1: Inventory and cleanup policy

**Files:**
- Create: `archive/project_closeout/manifests/workspace_inventory.csv`
- Create: `archive/project_closeout/manifests/cleanup_candidates.csv`
- Create: `scripts/project_closeout_inventory.ps1`
- Create: `tests/test_project_closeout_inventory.py`

**Interfaces:**
- Consumes: 当前仓库、`晋级之路/Final_Product` 和 D 盘项目根的只读目录信息。
- Produces: 后续结项文档引用的工作区清单与清理判定表。

- [ ] 写失败测试：要求清单包含 path/category/file_count/size_bytes/action/reason/recoverability/status 字段，并拒绝项目根外路径。
- [ ] 运行测试确认失败。
- [ ] 实现只读盘点脚本和清单生成。
- [ ] 运行测试确认通过，并人工复核所有 `delete` 候选。

### Task 2: Project closeout knowledge package

**Files:**
- Create: `archive/project_closeout/README.md`
- Create: `archive/project_closeout/01_最终成果索引.md`
- Create: `archive/project_closeout/02_Idea与技术方法.md`
- Create: `archive/project_closeout/03_成员C工作总结.md`
- Create: `archive/project_closeout/04_问题局限与后续路线.md`
- Create: `archive/project_closeout/05_比赛复盘.md`
- Create: `archive/project_closeout/06_复现与证据地图.md`
- Create: `archive/project_closeout/07_保留清理判定表.md`
- Create: `archive/project_closeout/manifests/final_assets_sha256.csv`
- Test: `tests/test_project_closeout_docs.py`

**Interfaces:**
- Consumes: Task 1 清单、Final_Product、事实登记、审计与 Git 历史。
- Produces: 新对话可直接接手的项目结项入口。

- [ ] 写失败测试：要求八份文档、关键事实、局限、C 贡献、相对路径和最终资产哈希完整。
- [ ] 运行测试确认失败。
- [ ] 编写结项文档并生成最终资产 SHA-256 清单。
- [ ] 运行链接、专属数字和哈希核验。

### Task 3: Reusable Word technical report engineering

**Files:**
- Create: `toolkits/document_engineering/technical_report_word/README.md`
- Create: `toolkits/document_engineering/technical_report_word/workflow/*.md`
- Create: `toolkits/document_engineering/technical_report_word/registries/*.csv`
- Create: `toolkits/document_engineering/technical_report_word/prompts/PROMPT_CHAIN.md`
- Create: `toolkits/document_engineering/technical_report_word/checklists/*.md`
- Create: `toolkits/document_engineering/technical_report_word/templates/technical_report_template.docx`
- Create: `toolkits/document_engineering/technical_report_word/scripts/build_template.py`
- Create: `toolkits/document_engineering/technical_report_word/scripts/audit_docx.py`
- Test: `tests/test_word_report_toolkit.py`

**Interfaces:**
- Consumes: 技术报告 v7 审计经验、documents skill 的 Word/渲染要求。
- Produces: 新技术报告项目可复制的 Word 工程与空白 DOCX。

- [ ] 写失败测试：检查目录、必需规范、登记表字段、模板样式、三线表示例、题注、公式占位和敏感词扫描。
- [ ] 运行测试确认失败。
- [ ] 创建工作流、提示词链、登记表、检查表和构建脚本。
- [ ] 生成 DOCX，运行结构审计，渲染并逐页检查。

### Task 4: Reusable mathematical modeling LaTeX engineering

**Files:**
- Create: `toolkits/document_engineering/mathematical_modeling_latex/README.md`
- Create: `toolkits/document_engineering/mathematical_modeling_latex/00_admin` through `99_submission`
- Create: `toolkits/document_engineering/mathematical_modeling_latex/scripts/*.py`
- Test: `tests/test_modeling_paper_toolkit.py`

**Interfaces:**
- Consumes: CUMCM Work 的通用流程、登记表字段和发布门机制。
- Produces: 不含 A 题事实的空白 LaTeX 数模论文工程。

- [ ] 写失败测试：检查十段式目录、登记表、语义标签、verified values、AI 日志、占位符和冻结说明。
- [ ] 运行测试确认失败。
- [ ] 建立通用目录、模板、登记表和基础检查脚本。
- [ ] 运行敏感词扫描、结构测试；若本机 LaTeX 可用则编译最小示例。

### Task 5: Central reusable package and cleanup execution

**Files:**
- Create externally: `D:\AI Agent\Codex\Codex-WorkSpace\Reusable_Document_Engineering\`
- Update: `archive/project_closeout/manifests/cleanup_candidates.csv`
- Create: `archive/project_closeout/manifests/cleanup_execution.csv`

**Interfaces:**
- Consumes: Tasks 1–4 的已验证产物。
- Produces: D 盘中央复用副本，以及实际清理记录。

- [ ] 将两套工具包复制到中央目录并校验源/目标哈希。
- [ ] 解析并确认每个固定清理路径均位于项目根内。
- [ ] 仅清理 `approved_regenerable` 项；保留或标记需要人工裁决的大目录。
- [ ] 记录删除前后文件数和字节数；复核最终成果区仍完整。

### Task 6: Final verification and handoff

**Files:**
- Create: `archive/project_closeout/08_结项验收报告.md`
- Update: `archive/project_closeout/README.md`

**Interfaces:**
- Consumes: Tasks 1–5 全部结果。
- Produces: 可交给下一个模型或成员的最终入口。

- [ ] 运行项目结项、Word 工程、LaTeX 工程全部定向测试。
- [ ] 重算最终资产及中央工具包哈希。
- [ ] 检查隐私、密钥、绝对路径和专属事实泄漏。
- [ ] 记录未清理项、原因和后续人工动作。
- [ ] 检查 Git diff，确保未覆盖既有用户修改。

