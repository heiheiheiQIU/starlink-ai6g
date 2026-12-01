# 一次录屏双版本视频与封板整理 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 形成可直接照录的一次录屏双版本脚本，并把已核验材料整理成唯一封板目录。

**Architecture:** 视频采用一条连续时间轴，75秒核心段具有独立首尾语义并可直接截取。封板目录通过状态清单、唯一命名和SHA256清单区分封板、待补与历史版本。

**Tech Stack:** Markdown、PowerShell、Git、现有React/FastAPI离线演示包

**Spec:** `docs/superpowers/specs/2026-12-01-single-recording-dual-video-design.md`

## Global Constraints

- 完整视频3至5分钟且小于300MB；核心段75秒并计入现场7分钟。
- 不修改正式实验、模型、代码或已有图件内容。
- 不出现身份信息、API密钥、绝对路径或旧项目编号。
- 未经验证的PPT和视频不得标为封板。

## Review Focus

- 核心段从中间截取后是否仍有完整主语、背景和结论。
- S2运行超过8秒时是否有不重复POST的回退路线。
- 在线模型不可用时是否避免把本地证据模式冒充RAG在线生成。
- 完整版和核心版是否使用相同run ID与正式数字。
- Final_Product是否仍存在多个看似可上传的报告版本。

---

### Task 1: 编写一次录屏双版本脚本

**Files:**
- Create: `docs/submission/星地智调_一次录屏双版本完整脚本_2026-12-01.md`

**Interfaces:**
- Consumes: 现有页面标签、S2/S3参数、75秒现场脚本和正式事实登记表。
- Produces: 逐秒时间轴、操作、旁白、字幕、剪切点和失败回退。

- [ ] **Step 1:** 写出3分45秒左右的完整时间轴，并固定75秒核心段入点和出点。
- [ ] **Step 2:** 为每个镜头写明页面、点击、等待条件、旁白、字幕和必须出现的证据。
- [ ] **Step 3:** 加入录制前验收、OBS设置、异常回退、剪辑与导出检查。
- [ ] **Step 4:** 全文检索旧项目编号、身份信息和不一致数字。

### Task 2: 整理Final_Product唯一封板对象

**Files:**
- Create: `晋级之路/Final_Product/00_封板控制/README_唯一版本与待办.md`
- Create: `晋级之路/Final_Product/00_封板控制/SHA256_封板清单.txt`
- Create: `晋级之路/Final_Product/04_演示视频与备用录屏/README.md`
- Copy: 视频脚本至`晋级之路/Final_Product/04_演示视频与备用录屏/`
- Move: 旧技术报告至`晋级之路/Final_Product/09_历史版本_勿提交/`
- Promote: V7报告为`晋级之路/Final_Product/01_国赛上传终版/技术报告_国赛封板版.*`

**Interfaces:**
- Consumes: 已通过检查的V7报告、A1海报、离线包V3、验收记录、事实登记表与图件包。
- Produces: 不含歧义的封板目录和哈希清单。

- [ ] **Step 1:** 晋升V7报告并隔离旧版，不删除历史文件。
- [ ] **Step 2:** 建立视频目录，只放脚本和明确占位说明，不伪装已有新视频。
- [ ] **Step 3:** 写明封板、待补、禁止上传和最终核验状态。
- [ ] **Step 4:** 对封板二进制和事实入口计算SHA256。

### Task 3: 验证与提交

**Files:**
- Verify: `docs/submission/星地智调_一次录屏双版本完整脚本_2026-12-01.md`
- Verify: `晋级之路/Final_Product/`

**Interfaces:**
- Consumes: Task 1与Task 2产物。
- Produces: 可交接的干净Git提交。

- [ ] **Step 1:** 检查脚本时间轴连续、核心段恰为75秒且首尾可独立成立。
- [ ] **Step 2:** 检查封板清单所有路径存在、历史件不在上传目录、待补项没有误标完成。
- [ ] **Step 3:** 运行Git差异与工作树检查。
- [ ] **Step 4:** 提交本地里程碑，不推送远端。

