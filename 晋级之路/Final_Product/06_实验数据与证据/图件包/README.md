# 国赛技术图件包

SVG 为母版，PDF 为 8 × 4.5 英寸单页矢量印刷版。PNG 预览包含 300 和 600 DPI 两档，画布比例均为 16:9。完整图注见 CAPTIONS.md，逐图来源见 data 目录，SHA-256 校验见 manifest.json。

范围限登记合成仿真。正式发布对象为 formal-v2-release-20261112-v1。

再生成时运行 `node scripts/generate_national_final_figures.mjs`。依赖 sharp 和 Playwright。可通过 NODE_PATH 指向依赖目录，通过 BROWSER_EXECUTABLE 选择 Chromium 浏览器。
