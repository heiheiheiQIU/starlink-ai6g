# 星地智调提交与复现README

## 1. 作品与提交入口

- 作品名称：**星地智调：AI+6G健康感知通信调度**（18字，满足20字以内）。
- 作品类型：面向实际需求的应用场景设计方案。
- 作品简介：使用作品方案中的“作品简介”，粘贴到官网后再次核对字数。
- 文档：`01_作品方案/星地智调_作品方案_v4_提交版.docx`，由提交人另存PDF，PDF不超过15 MB。
- PPT：`02_路演PPT/星地智调_主讲稿_v5_提交版.pptx`，主讲15页+答辩备查5页；官网上传前转为一个PDF。
- 视频：按`04_演示视频/星地智调_演示视频录制与字幕脚本.md`录制，MP4、3—5分钟、300 MB以内。
- 佐证：`03_佐证材料/星地智调_佐证材料.docx`另存为一个PDF。

## 2. 能力与边界

平台贯通场景配置、任务生成、健康/窗口公开观测、候选估值、Guard约束校验、协议执行、事件回放、指标比较、结果导出与RAG研判。正式验证为180条输入、540次运行；EDF 46.54%、Value 51.15%、Learned 0%，两组统一发布结论均为“负”。优势是工程闭环、规则可用性、模型上线门禁、证据追溯与换机复现；不声称冻结模型在本批实验中优于规则，不声称真实卫星或真实6G网络部署。

## 3. 最终离线包（推荐且唯一的提交复现入口）

```powershell
Expand-Archive -LiteralPath ".\星地智调_完整离线包_20261113_v2.zip" -DestinationPath ".\星地智调_运行目录"
cd ".\星地智调_运行目录"
py -3.12 accept.py
```

如果本机`py`启动器出现`Unable to create process`，不要继续使用失效的启动器；先执行`where.exe python`查找可用解释器，再用其完整路径运行。例如本机可执行：

```powershell
& "D:\python.exe" accept.py
```

该命令会校验131个冻结载荷、创建`env`、从包内wheelhouse离线安装依赖，并验收静态前端、运行API、RAG知识库、带引用的本地证据回答及五组登记场景。无需Node、pnpm或Git。

## 4. 单端口启动

不接外部模型时（完整功能可运行，智能研判为本地证据模式）：

```powershell
.\env\Scripts\python.exe start.py
```

录制在线模型研判时：

```powershell
.\start_with_assistant.ps1
```

脚本在终端安全读取DeepSeek密钥，密钥只存在于当前进程，不写入源码、ZIP、日志或前端。两种方式均打开`http://127.0.0.1:8000`，不需要另开前端终端。推荐演示路径：运行总览→任务决策→场景验证S2/S3→结果追溯→智能研判→策略评估。

## 5. 复现与测试

交付包的唯一验收入口是解压目录中的`accept.py`。它会重新核对文件哈希、前端资源、运行接口、知识库、带引用回答和登记场景，并在根目录生成`acceptance_report.json`。需要换端口时可执行：

```powershell
py -3.12 accept.py --port 8050
```

`frontend_dist/data/formal_v2_release.json`与`frontend_dist/data/formal_v2_technical_summary.json`是前端展示读取的冻结正式结果；不得为了演示重写。`source/`保留可审查源码、模型清单和配置，但最终录制与评审复现不要求安装Node、pnpm或另行启动前端。

## 6. 关键证据

- 统一发布：`docs/evidence/B/unified_release_2026-11-12/release.json`
- 正式输入与运行：`experiments/formal_v2/`
- A/C独立复核：`docs/acceptance/A_formal_results_release_review_2026-11-11.md`、`docs/acceptance/C_formal_results_release_review_2026-11-11.md`
- 换机验收：`docs/acceptance/C_final_release_package_acceptance_2026-11-13.md`
- 前端与RAG：`docs/acceptance/C_interactive_frontend_rag_review_2026-11-12.md`
- 证据索引：`docs/evidence_index.md`

## 7. 常见故障

| 现象 | 处理 |
|---|---|
| 页面提示任务服务未连接 | 检查8000端口和uvicorn单worker |
| 运行刷新后丢失 | 从结果追溯页或浏览器存储恢复run_id，不重复POST |
| 智能研判显示“本地证据回答” | 外部模型未接入或不可用；本地检索与引用仍正常，不伪造在线模型回答 |
| 在线模型未连接 | 使用`start_with_assistant.ps1`启动，并确认`/assistant/status`显示`provider_configured=true` |
| 依赖安装失败 | 必须使用Windows x64 / Python 3.12，并重新解压到全新目录运行`accept.py` |
| 正式数字不一致 | 停止提交，以统一发布对象和SHA校验为准 |

## 8. 匿名与合规

所有上传文件须删除姓名、学校、指导教师、账号、电话、绝对路径和密钥。生成式AI只用于辅助开发与材料表达，技术数字必须由证据复核。提交前由三名成员分别完成内容、匿名和文件完整性签字确认。
