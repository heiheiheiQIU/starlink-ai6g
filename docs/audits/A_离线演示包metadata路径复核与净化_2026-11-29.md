# A 离线演示包 metadata 路径净化

## 问题

已验收 ZIP 本体不含绝对路径、构建账号或异常成员名，但同目录的 metadata JSON 将构建机上的 ZIP 绝对路径写入了 `zip` 字段。该字段不影响 ZIP 的内容、SHA-256 或验收结果，却不应进入国赛交付目录。

## 根因与修复

- 根因：`scripts/build_demo_bundle.py` 使用 `str(archive)` 记录输出位置。
- 修复：metadata 只记录 `archive.name`；当前 metadata 同步改为交付文件名。
- 未重打 ZIP，包 SHA-256 仍为 `1633f8aadec5d6b8fe32cb2c9370bf7f84ce33ebcf84d032d56ebc508eebd85b`。
- 未修改验收 JSON、正式实验、模型、报告、图件或 PPT。

## 验证

- ZIP 共 145 个成员，成员名无绝对路径、盘符或 `..`。
- ZIP 内容未检出 `C:\\Users\\`、`29929`、`ASUS` 或 `AppData`。
- metadata 的 `zip` 字段等于 `星地智调_完整离线演示包_2026-11-29_v3.zip`。
- 新增生成器与已提交 metadata 两项回归测试。


