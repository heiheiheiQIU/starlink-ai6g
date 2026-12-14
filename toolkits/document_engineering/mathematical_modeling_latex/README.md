# 通用数学建模 LaTeX 论文工程

本工程从高水平数模论文中抽取“题目合同—团队决策—代码结果—图表—论断—论文—支撑材料—冻结”的完整链路。它是空白基础设施，不包含任何具体题目的模型、数据或结果。

## 快速开始

1. 复制整个目录到新项目；原始赛题与数据保持只读。
2. 在 `00_admin/PROJECT_STATE.md` 登记比赛、阶段、截止时间和阻塞项。
3. 将每小问写入 `01_problem/PROBLEM_CONTRACT.md`。
4. 在 `03_model/DECISIONS.md` 记录人类团队选择、替代方案和失效条件。
5. 代码、结果、图件分别进入 `04_code`、`05_results`、`06_figures`，先登记后写论文。
6. `07_paper` 只使用 verified 结果；共享数值通过 `verified_values.tex` 注入。
7. AI 使用同步登记在 `09_ai_log`，不在赛后补写。
8. 候选论文和支撑材料通过质量门后进入 `99_submission`，再生成哈希冻结。

## 十段式工作区

| 目录 | 职责 |
|---|---|
| `00_admin` | 状态、计划、变更和终审 |
| `01_problem` | 题目合同与逐问验收 |
| `02_data` | 原始、中间、处理数据及字典 |
| `03_model` | 决策、符号、参数和公式 |
| `04_code` | 源码、测试与复现入口 |
| `05_results` | 唯一结果登记与已核验输出 |
| `06_figures` | 图件登记、源数据和脚本 |
| `07_paper` | LaTeX 正文、引用与论断证据 |
| `08_support` | 支撑材料候选与清单 |
| `09_ai_log` | AI 交互、采纳与人工核验 |
| `99_submission` | 候选、审查、冻结和凭证 |

## 五个质量门

- G0 合规与环境；
- G1 题目合同与方案选择；
- G2 至少一条题意—模型—代码—结果—图表—结论闭环；
- G3 全文数字、符号、图表和论断一致；
- G4 三人终审、洁净复现、逐页 PDF 检查和原子冻结。

## 基本命令

```powershell
python scripts/generate_verified_values.py --registry 05_results/RESULTS_REGISTRY.csv --output 07_paper/verified_values.tex
python scripts/quality_gate.py --paper-root 07_paper --mode draft
python scripts/quality_gate.py --paper-root 07_paper --mode release
python scripts/freeze_manifest.py create --root 99_submission/candidate --manifest 99_submission/control/SHA256.csv
python scripts/freeze_manifest.py verify --root 99_submission/candidate --manifest 99_submission/control/SHA256.csv
```

官方规则、AI 声明、页数和时间每届更新，必须由当前官方材料覆盖本模板。

