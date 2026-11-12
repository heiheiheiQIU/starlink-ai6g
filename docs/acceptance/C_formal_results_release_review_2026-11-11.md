# C正式结果发布复核记录

## 复核对象

- 原始分析摘要：`docs/evidence/B/delegated_execution_2026-11-10/analysis/summary.json`
- 摘要SHA256：`872a71029783ca4100ed8d4e6cfec79261f9c7eaaca65b10362ce53a9ffdbae9`
- 结果包：`docs/evidence/B/delegated_execution_2026-11-10/formal_v2_delegated_results_20261110.zip`
- 结果包SHA256：`efa801d9dde6a9eb340ca0a27b873027248edbcadd7b85c82cdd3847ab5f9e86`
- 冻结执行源码：`48157a8f4a1cdd7770685b79deb3fe4524b1bf7d`
- 冻结模型权重SHA256：`a5226264d3a60f7d858e4d410595668b44b8dbd4c9a8bfa05191c1fd80461e4a`

## C复核结论

裁决为`accepted_with_notes`。C确认540个策略运行全部完成，失败、缺失和重试均为0；EDF和Value的平均加权按时交付率分别为46.54%和51.15%；Learned为0%，2160次模型决策全部选择idle，推理回退为0。两组配对统计的方向和数值与C独立复算一致。

C同意将这些事实用于报告、PPT和前端的“技术结果”展示，但不同意在团队统一发布对象缺失时把原始摘要改写为“正式发布完成”。原始`result_signoff=pending`和`formal_verdict=未完成`必须保持不变。界面和材料可以同时显示“统计结论：负”和“发布状态：复核中”，不得把二者合并成未经团队发布的正式结论。

## 事实确认

| 项目 | C确认值 |
|---|---:|
| 输入轨迹 | 180 |
| 策略运行 | 540/540 |
| 失败策略运行 | 0 |
| 缺失策略运行 | 0 |
| Learned−EDF均值差 | −0.4653873291 |
| Learned−EDF 95% CI | [−0.4942278291, −0.4359259800] |
| Learned−Value均值差 | −0.5114726390 |
| Learned−Value 95% CI | [−0.5385503136, −0.4831265617] |
| Learned模型决策 | 2160 |
| Learned选择idle | 2160 |
| 推理回退 | 0 |

## 发布限制

1. 本批结果只适用于登记的合成域外随机丢失环境，不代表真实在轨收益。
2. 负结果指冻结Learned相对两条规则基线的统计表现，不否定协议仿真、交互沙盒、确定性约束层和可追溯平台的工程价值。
3. Hybrid、新数据训练或后续模型属于新版本研究，不得混入或覆盖本批冻结结果。
4. A已在`dbf0c172af5ed6426fbdb0adbe1b286776d6b96e`完成现实成员复核并裁定`accepted_with_notes`。B应通过既有发布流程生成新的对外摘要；不得手工修改本文件所绑定的原始摘要。

## 2026-11-12状态补充

C已独立复现A审计程序：9/9测试通过，fresh CLI输出与A规范JSON逐字节一致，规范JSON SHA256为`3e66408b832462111dbdd538aa8fe4e0f782c2461bd68bbd668915e3d36f0fd9`。详细记录见`docs/audits/C_A_formal_results_audit_2026-11-12.md`。

该补充关闭“A正式结果复核缺失”事项，但不关闭团队发布门禁。A、C均已完成复核，B统一发布对象尚未生成，因此原始`result_signoff=pending`和四档口径“未完成”仍保持不变。

## 待闭合事项

- A正式结果复核：已完成，裁定`accepted_with_notes`。
- B统一发布摘要：待绑定A/C回执后生成并通过防篡改门禁。
- C材料与前端接入：可以立即进行，发布状态保持“复核中”。
