# 星地智调项目结项总入口

项目状态：全国三等奖，竞赛工作结束，进入长期归档与复用阶段。结项日期：2026-12-14。

这不是第二套交付包。最终参赛作品仍以 [`晋级之路/Final_Product`](../../晋级之路/Final_Product) 为唯一权威成果区；本目录只保存项目说明、方法、复盘、成员贡献、问题边界、复现地图和清理记录。

## 建议阅读顺序

1. [`01_最终成果索引.md`](01_最终成果索引.md)：看最终交了什么、文件在哪里。
2. [`02_Idea与技术方法.md`](02_Idea与技术方法.md)：理解作品的完整逻辑链和可复用设计。
3. [`03_成员C工作总结.md`](03_成员C工作总结.md)：理解成员 C 的实际职责、产出与方法。
4. [`04_问题局限与后续路线.md`](04_问题局限与后续路线.md)：理解哪些结论成立、哪些没有完成。
5. [`05_比赛复盘.md`](05_比赛复盘.md)：理解全国三等奖结果背后的得失。
6. [`06_复现与证据地图.md`](06_复现与证据地图.md)：启动、复现、核对实验和材料。
7. [`07_保留清理判定表.md`](07_保留清理判定表.md)：了解哪些永久保留、哪些可重建、哪些仍待人工裁决。
8. [`08_结项验收报告.md`](08_结项验收报告.md)：查看本轮归档、清理、模板工程和验证的最终结果。

## 可复用文档工程

- 仓库内总入口：[`toolkits/document_engineering/README.md`](../../toolkits/document_engineering/README.md)
- Word 技术报告工程：[`toolkits/document_engineering/technical_report_word`](../../toolkits/document_engineering/technical_report_word)
- LaTeX 数学建模论文工程：[`toolkits/document_engineering/mathematical_modeling_latex`](../../toolkits/document_engineering/mathematical_modeling_latex)
- LaTeX 普通学术论文工程：[`toolkits/document_engineering/academic_paper_latex`](../../toolkits/document_engineering/academic_paper_latex)
- D 盘公共复用副本：`D:/AI Agent/Codex/Codex-WorkSpace/Reusable_Document_Engineering`

## 30 秒项目说明

“星地智调”是面向低轨卫星有限过站窗口的 AI+6G 健康感知通信调度原型。系统把设备健康、遥测任务、可见窗口、链路、能源和协议状态组成统一观测，对“任务 × 通信模式”进行排序，再由独立安全约束层检查窗口、能源、配额和协议状态，最后完成分片发送、ACK、超时重传、去重与证据归档。正式实验覆盖 18 类工况、180 条登记合成输入和 540/540 次策略运行。Learned 策略在域外工况中退化为全部空闲，因此未通过上线门禁；系统如实保留负结果，并由可解释规则策略继续服务。

## 结项边界

- 已完成：场景方案、仿真与正式运行、工程前端、离线复现包、技术报告、PPT、海报、视频、答辩和证据链。
- 不宣称：真实卫星数据验证、真实 6G 网络性能、在轨部署、AI 增益或生产级安全认证。
- 获奖结论：全国三等奖说明作品达到全国总决赛获奖水平，但并不证明技术已达到工程部署条件。

## 版本纪律

- 最终成果通过相对路径定位，禁止从历史目录重新复制“更像终版”的文件覆盖它。
- 公开数字以 `晋级之路/Final_Product/06_实验数据与证据/国赛事实登记表.md` 为准。
- 资产哈希见 `manifests/final_assets_sha256.csv`。
- 清理动作必须更新 `manifests/cleanup_candidates.csv` 与后续执行记录。

