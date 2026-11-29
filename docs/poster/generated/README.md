# 星地智调国赛海报交付说明

生成日期：2026-11-29  
事实口径：180 个正式输入、540/540 次运行、EDF 46.54%、Value 51.15%、Learned 0% 且未通过准入。结论仅适用于登记合成域。

## 文件用途

| 文件 | 用途 | 规格 |
|---|---|---|
| `星地智调_国赛海报_A1横版_200dpi_2026-11-29.png` | 平台“作品海报”首选上传文件 | A1 横版，6622 × 4677 px，PNG |
| `星地智调_国赛海报_A1横版_2026-11-29.svg` | 横版可编辑母版 | 841 × 594 mm，SVG |
| `星地智调_国赛海报_A1竖版_200dpi_2026-11-29.png` | 现场展架、移动端和群内预览 | A1 竖版，4677 × 6622 px，PNG |
| `星地智调_国赛海报_A1竖版_2026-11-29.svg` | 竖版可编辑母版 | 594 × 841 mm，SVG |

平台未明确要求横竖版同时上传时，只上传横版 PNG；竖版作为现场和传播副版保留，不与横版争夺平台唯一上传位。

## 验收记录

- 两份 SVG 均内嵌背景、闭环图和平台截图，不依赖仓库外部路径。
- 两份 PNG 的像素尺寸、格式、必备事实和匿名要求已由 `scripts/poster/verify_poster.mjs` 检查通过。
- 已人工检查横版、竖版的全尺寸和缩略视图，标题、闭环、正式证据、准入边界均可辨认。
- 海报未包含学校、教师、成员、联系方式、密钥、绝对路径或旧项目编号 `XA-202608`。

复验命令：

```powershell
$env:NODE_PATH='C:\Users\29929\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules'
& 'C:\Users\29929\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' scripts/poster/verify_poster.mjs
```

## SHA256

```text
5527997228B33CAC198E7728F53458FA5A944FC1BD541D6F9D916E4A89B9EF94  星地智调_国赛海报_A1横版_200dpi_2026-11-29.png
F98075EAF818B7F08F4FA0BB9C85E5D1A8FB7ACBFA7183860BE22D6547923EBC  星地智调_国赛海报_A1横版_2026-11-29.svg
350CD6D93FA8F58DAA1F0A48C151266C543035A3EA88EC6D61F26979AFFB04CE  星地智调_国赛海报_A1竖版_200dpi_2026-11-29.png
38CB3366BD061A47D8F7D222CB95EC77A78387F7AE4E05EA99299B27BADD7CA8  星地智调_国赛海报_A1竖版_2026-11-29.svg
```
