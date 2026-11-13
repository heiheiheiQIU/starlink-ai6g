# 星地智调提交与复现README

## 1. 作品与提交入口

- 作品名称：**星地智调：AI+6G健康感知通信调度**（18字，满足20字以内）。
- 作品类型：面向实际需求的应用场景设计方案。
- 作品简介：使用`docs/report/report_v3.md`的“作品简介”，控制在300—500字。
- 文档：`docs/report/星地智调_作品方案_v4_提交版.docx`，由提交人另存PDF，PDF不超过15 MB。
- PPT：`docs/presentation/generated/星地智调_主讲稿_v5_提交版.pptx`，主讲15页+答辩备查5页；官网上传前转为一个PDF。
- 视频：按`星地智调_演示视频录制与字幕脚本.md`录制，MP4、3—5分钟、300 MB以内。
- 佐证：`星地智调_佐证材料.docx`另存为一个PDF。

## 2. 能力与边界

平台贯通场景配置、任务生成、健康/窗口公开观测、候选估值、Guard约束校验、协议执行、事件回放、指标比较、结果导出与RAG研判。正式验证为180条输入、540次运行；EDF 46.54%、Value 51.15%、Learned 0%，两组统一发布结论均为“负”。优势是工程闭环、规则可用性、模型上线门禁、证据追溯与换机复现；不声称冻结模型在本批实验中优于规则，不声称真实卫星或真实6G网络部署。

## 3. 环境安装

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
pnpm --dir frontend install --frozen-lockfile
```

API密钥只允许写入本机`.env`的`ASSISTANT_API_KEY`，不得进入Git或前端变量。

## 4. 一键启动

终端A：

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.api.main:app --host 127.0.0.1 --port 8000 --workers 1
```

终端B：

```powershell
pnpm --dir frontend dev --host 127.0.0.1
```

打开Vite输出地址。推荐演示路径：运行总览→任务决策→场景参数→在线运行→策略评估→结果追溯→智能研判。

## 5. 复现实验与测试

完整正式结果使用冻结发布对象，不要为了演示重跑或改写原始摘要：

```powershell
.\.venv\Scripts\python.exe -m scripts.formal_release --verify docs/evidence/B/unified_release_2026-11-12/release.json
pnpm --dir frontend check
```

独立策略运行示例：

```powershell
.\.venv\Scripts\python.exe -m backend.cli policy-run --config configs/scenarios/r3_multiblock.json --policy edf --output runs/example_edf
.\.venv\Scripts\python.exe -m backend.cli policy-run --config configs/scenarios/r3_multiblock.json --policy value --output runs/example_value
```

运行目录必须为新目录。`learned`可用于接口与失败边界复现，但不得据此改写正式发布结论。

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
| 智能研判降级 | 检查`.env`和网络；允许本地证据/拒答，不伪造模型回答 |
| 依赖安装失败 | 核对Python 3.12、Node 20—24、pnpm 9—11和冻结锁文件 |
| 正式数字不一致 | 停止提交，以统一发布对象和SHA校验为准 |

## 8. 匿名与合规

所有上传文件须删除姓名、学校、指导教师、账号、电话、绝对路径和密钥。生成式AI只用于辅助开发与材料表达，技术数字必须由证据复核。提交前由三名成员分别完成内容、匿名和文件完整性签字确认。
