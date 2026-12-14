# 通用学术论文 LaTeX 工程

这是一套面向课程论文、学位论文初稿、科研论文、算法论文和工程研究论文的通用工程。它继承成熟论文工程中的证据登记、数值单一真源、语义交叉引用、图表可复现、AI 使用记录与发布冻结机制，但不使用数学建模竞赛的“问题重述—模型假设—逐问求解”结构。

## 快速开始

1. 复制整个目录并改成新项目名，原模板保持只读。
2. 先阅读目标学校、期刊或会议的官方格式，将硬性要求填入 `00_admin/FORMAT_PROFILE.md`。
3. 在 `01_research/RESEARCH_CONTRACT.md` 明确研究问题、贡献、范围和不宣称事项。
4. 文献、数据、方法、实验、结果和图件分别进入对应目录，先登记后写正文。
5. 正文只引用 `verified` 结果；共享数字由 `verified_values.tex` 注入。
6. 发布前运行质量门、完整编译、逐页检查 PDF，再生成 SHA256 冻结清单。

## 标准论文结构

摘要与关键词 → 引言 → 相关工作 → 方法 → 实验设计 → 结果 → 讨论与有效性威胁 → 结论。章节可按目标载体调整，但研究问题、方法、证据和结论必须闭环。

## 目录职责

| 目录 | 职责 |
|---|---|
| `00_admin` | 格式画像、状态、变更和终审 |
| `01_research` | 研究合同、问题与贡献登记 |
| `02_literature` | 文献检索、核验和综述矩阵 |
| `03_data` | 数据来源、许可、划分和字典 |
| `04_method` | 方法决策、符号、公式和实现映射 |
| `05_experiments` | 假设、基线、指标、种子和命令 |
| `06_results` | 结果与统计检验的唯一登记入口 |
| `07_figures` | 图表源数据、脚本、题注与结论 |
| `08_paper` | LaTeX 正文、引用和论点证据矩阵 |
| `09_ai_log` | AI 使用、采纳、拒绝和人工核验 |
| `99_release` | 候选、审查、冻结和发布凭证 |

## 基本命令

```powershell
python scripts/generate_verified_values.py --registry 06_results/RESULTS_REGISTRY.csv --output 08_paper/verified_values.tex
python scripts/quality_gate.py --paper-root 08_paper --mode draft
python scripts/quality_gate.py --paper-root 08_paper --mode release
python scripts/freeze_manifest.py create --root 99_release/candidate --manifest 99_release/control/SHA256.csv
python scripts/freeze_manifest.py verify --root 99_release/candidate --manifest 99_release/control/SHA256.csv
```

本工程是通用底座，官方模板永远优先。若期刊提供 `.cls`、`.sty` 或 Word 模板，应先建立格式画像，再替换 `08_paper` 的版式层，不能为保持本模板外观而违反官方要求。
