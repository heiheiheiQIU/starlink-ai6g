from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

from scripts.build_report_docx import (
    ROOT,
    _add_page_numbers,
    _append_field,
    _request_field_update,
    compact_appendix_table,
    configure_reference_document,
    ensure_reference_doc,
    resolve_pandoc,
    style_table,
)


def postprocess_evidence(path: Path) -> None:
    document = docx.Document(str(path))
    configure_reference_document(document)

    nonempty = [paragraph for paragraph in document.paragraphs if paragraph.text.strip()]
    if not nonempty:
        raise ValueError("evidence document is empty")
    title = nonempty[0]
    title.style = "Title"
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(82)
    title.paragraph_format.space_after = Pt(22)

    subtitle = next((p for p in nonempty[1:] if p.text.strip() == "佐证材料"), None)
    if subtitle is not None:
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle.paragraph_format.space_after = Pt(18)

    body = next((p for p in document.paragraphs if p.text.strip().startswith("一、")), None)
    if body is None:
        raise ValueError("evidence document has no first section")
    cover_break = body.insert_paragraph_before()
    cover_break.add_run().add_break(WD_BREAK.PAGE)
    toc_title = body.insert_paragraph_before("目录")
    toc_title.style = "Title"
    toc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    toc_title.paragraph_format.space_before = Pt(0)
    toc_title.paragraph_format.space_after = Pt(18)
    for run in toc_title.runs:
        run.font.size = Pt(18)
    toc = body.insert_paragraph_before()
    toc.paragraph_format.first_line_indent = None
    _append_field(toc, 'TOC \\o "1-3" \\h \\z \\u', "目录将在打开文档时自动更新")
    body_break = body.insert_paragraph_before()
    body_break.add_run().add_break(WD_BREAK.PAGE)

    for table in document.tables:
        style_table(table, appendix=True)
    if document.tables:
        compact_appendix_table(document.tables[-1])

    for paragraph in document.paragraphs:
        if paragraph._p.findall(".//w:drawing", {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.first_line_indent = None
            paragraph.paragraph_format.keep_with_next = True

    _add_page_numbers(document)
    _request_field_update(document)
    document.core_properties.title = "星地智调：AI+6G健康感知通信调度—佐证材料"
    document.core_properties.author = ""
    document.core_properties.last_modified_by = ""
    document.save(str(path))


def build(source: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    reference = ensure_reference_doc()
    with tempfile.TemporaryDirectory(prefix="xingdi-evidence-") as directory:
        rendered = Path(directory) / source.name
        rendered.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        result = subprocess.run(
            [
                str(resolve_pandoc()), str(rendered),
                "--resource-path", str(ROOT),
                "--reference-doc", str(reference),
                "-o", str(output),
            ],
            capture_output=True,
            check=False,
        )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode("utf-8", errors="replace"))
    postprocess_evidence(output)


def main() -> int:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/submission/星地智调_佐证材料正文.md"
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "docs/submission/星地智调_佐证材料.docx"
    build(source, output)
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
