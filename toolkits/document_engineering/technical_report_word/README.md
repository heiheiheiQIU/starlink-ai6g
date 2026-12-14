# 通用技术报告 Word 文档工程

这是一套从官方要求、提示词工程和证据化写作出发，产出可编辑 DOCX 与固定版 PDF 的完整工作流。它不是“万能报告正文”，而是把高质量报告中反复出错的结构、事实、图表、公式、三线表、引用、交叉引用、分页和发布检查变成可复用工程。

## 快速开始

1. 复制本目录到新项目，先重命名项目根，不修改原模板。
2. 阅读 `workflow/01_需求与模板解析.md`，建立当前比赛的 `REPORT_REQUIREMENTS.md`。
3. 填写 `registries/` 下四张登记表；未核验内容保持 `draft` 或 `blocked`。
4. 按 `prompts/PROMPT_CHAIN.md` 分阶段使用 AI，不使用“一句话生成整篇报告”。
5. 从 `templates/technical_report_template.docx` 另存为项目报告源文件。
6. 按 `workflow/06_Word格式合同.md` 统一样式、题注、公式、三线表和引用。
7. 运行 `scripts/audit_docx.py <报告.docx>`。
8. 使用 Word 更新全部域，导出 PDF；按发布清单逐页检查并冻结 DOCX/PDF。

## 目录

```text
technical_report_word/
├─ workflow/       八阶段操作手册
├─ prompts/        链式提示词与人工核验点
├─ registries/     事实、论断、图件、文献登记表
├─ templates/      可编辑 DOCX 空白模板
├─ scripts/        模板生成与结构审计
└─ checklists/     作者检查与发布检查
```

## 两个唯一源

- **内容唯一源**：登记表中的 verified 事实与论断边界。
- **版式唯一源**：当前官方模板；本工程默认值只在没有官方规定时使用。

## 质量原则

- 先事实，后文案；先样式，后直接格式；先语义引用，后导出 PDF。
- 正文表格优先三线表；附录原始数据表可使用黑白网格。
- 图和表必须被正文引用并解释，不能只“放进去”。
- 公式必须可编辑、变量有定义、编号可交叉引用，不能留原始 LaTeX 字符串。
- 文献必须支持具体论断，正文标记与文后条目双向一致。
- DOCX 可编辑不代表 PDF 正确；必须逐页渲染检查。
- 不通过匿名、隐私、路径、密钥和元数据检查，不得发布。

## 生成模板

```powershell
python scripts/build_template.py --output templates/technical_report_template.docx
python scripts/audit_docx.py templates/technical_report_template.docx
```

模板包含示范结构，不包含任何项目事实。所有 `[[...]]` 均是待填写字段，发布前必须清零。

