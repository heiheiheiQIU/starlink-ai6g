# A 对 PR #16 `changes_requested` 的修复回执

修复日期：2026-11-28  
审计基线：`03f149c3f215681ccda44534ecfa77e9fea26167`  
审计文档：[C 对 A 国赛材料 PR #16 的独立审计](C_A国赛材料_PR16独立审计_2026-11-28.md)

## 裁决项处理

### P0-1 图件来源哈希

根因是 Windows 生成器使用平台默认换行，导致工作树中的 `claim_values.json` 为 CRLF，而 Git 对 `*.json` 规范化为 LF。图件 manifest 因此绑定了工作树字节，其他检出环境按 Git 字节复跑时发生哈希漂移。

修复如下：

- `scripts/generate_claim_values.py` 显式写入 LF，并把 `generated_from` 固定为 POSIX 路径。
- 新增回归测试，拒绝 CRLF 和反斜杠来源路径。
- 重新生成事实文件并重冻两套图件 manifest；五张 SVG、PDF、PNG 和逐图数据均未发生变化。
- 最终事实文件 SHA-256：`fdfff24d57d948cc96b846827da602ff1f3e35486d0b71aaea588375576ebf6e`。
- 两套 manifest SHA-256：`3868d4c758eecff42cd612e499283fd7a4547b4d3b331c44d112fb8021a9d937`。
- 审计指定专项复跑：19/19，通过。

### P0-2 PDF 内嵌附件

- 原 Word 导出保存为 `docs/report/星地智调_作品方案_v4_可访问性版.pdf`，SHA-256 为 `4e2882eaf09628e88417a4208e5dfbbdb1eec68636c92a657a3bcbf99822effa`，仅作内部可访问性留档。
- 默认上传件由 `scripts/sanitize_submission_pdf.py` 重写，不复制文档级 `/EmbeddedFiles` 名称树。
- 无附件上传件 SHA-256：`be5f7ed61008dc72b78c5dabf4aa6313cacccd2cc631e7dcadc9653e1735d277`。
- 原版 32 页、15 个附件、85 个链接；上传版 32 页、0 个附件、85 个链接。
- 两版逐页提取文字完全一致，第 2—3 页保留 43 项目录链接。
- 两版以 96 dpi 渲染的 32 页 PNG 逐页哈希全部相同，公式和版式未发生变化。

## 可复跑命令与日志

1. 审计指定 Node 专项，19/19：

   ```powershell
   node --test tests/national_final_figures.test.mjs tests/report_narrative_finalization.test.mjs
   ```

   日志：[pr16_node_targeted_19_2026-11-28.txt](logs/pr16_node_targeted_19_2026-11-28.txt)

2. Node 全套，31/31：

   ```powershell
   node --test tests/national_final_figures.test.mjs tests/report_master_figure_v4.test.mjs tests/report_narrative_finalization.test.mjs tests/formal_results_materials.test.mjs tests/submission_materials_contract.test.mjs
   ```

   日志：[pr16_node_full_31_2026-11-28.txt](logs/pr16_node_full_31_2026-11-28.txt)

3. 事实登记与技术问答，17/17：

   ```powershell
   D:\pro2\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/test_national_final_claim_registry.py tests/test_national_final_technical_qa.py
   ```

   日志：[pr16_python_facts_qa_17_2026-11-28.txt](logs/pr16_python_facts_qa_17_2026-11-28.txt)

4. Word 构建与版式，28/28：

   ```powershell
   $env:PANDOC_PATH='C:\Users\ASUS\AppData\Local\Temp\pro2-a2-report\pypandoc\files\pandoc.exe'
   <Codex内置Python> -m unittest scripts.tests.test_build_report_docx scripts.tests.test_update_national_final_report tests.test_report_submission_layout tests.test_report_table_styles
   ```

   日志：[pr16_report_build_layout_28_2026-11-28.txt](logs/pr16_report_build_layout_28_2026-11-28.txt)

互不重复的最终自动检查总数为 31 + 17 + 28 = 76。19 项日志是 31 项 Node 全套中的审计聚焦子集，不重复计入总数。

## 保持不变的边界

- 未修改 PPT 或演示文稿资产。
- C 侧匿名 Word 基线 SHA-256 仍为 `a202e9eb23de8e7778d21352e09a080ad4f1d1a8e910d1d5117ff1ab7d838325`。
- 未修改正式实验原始数据、正式发布结果、模型或训练策略。
