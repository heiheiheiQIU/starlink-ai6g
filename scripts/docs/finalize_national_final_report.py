"""Create the national-final compliance candidate without overwriting the signed V4 report."""

from __future__ import annotations

import argparse
import shutil
from io import BytesIO
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph


WORK_TITLE = "星地智调：AI+6G健康感知通信调度"
COMPETITION = "人工智能+6G青年创新创业专项赛"
TRACK = "场景设计赛道"
PLAN_TYPE = "场景设计方案"
TEAM = "对对队"
ENTRY_ID = "AIC-2026-22938744"
REVISION_DATE = "2026年11月29日"
WORK_TYPE = "作品类型：☑ 面向实际需求的应用场景设计方案"
AI_DISCLOSURE = (
    "生成式人工智能辅助使用说明。项目使用生成式人工智能辅助需求梳理、代码建议、文字润色和视觉草案。"
    "所有进入正式材料的技术数字、实验结果和工程结论均由运行产物、程序测试或人工复核确认；生成式人工智能"
    "不作为实验事实来源，不用于改写负结果、虚构用户证明或填造试点数据。团队对作品内容、事实边界和最终表达承担责任。"
)
HEADER_SOURCE = (
    Path(__file__).resolve().parents[2]
    / "docs"
    / "report"
    / "星地智调_国赛技术方案_v3_2026-11-28_工程白皮书增强.docx"
)


def _set_east_asia_font(run, name: str, size: float, bold: bool = False) -> None:
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for key in ("w:ascii", "w:hAnsi", "w:eastAsia"):
        rfonts.set(qn(key), name)


def _format_cover_paragraph(
    paragraph: Paragraph,
    *,
    size: float,
    bold: bool = False,
    before: float = 0,
    after: float = 8,
) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = None
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_before = Pt(before)
    paragraph.paragraph_format.space_after = Pt(after)
    for run in paragraph.runs:
        _set_east_asia_font(run, "黑体" if bold else "宋体", size, bold)


def _replace_text(paragraph: Paragraph, text: str) -> None:
    for child in list(paragraph._p):
        if child.tag != qn("w:pPr"):
            paragraph._p.remove(child)
    paragraph.add_run(text)


def _insert_after(paragraph: Paragraph, text: str, style: str = "Normal") -> Paragraph:
    new_paragraph = Paragraph(OxmlElement("w:p"), paragraph._parent)
    paragraph._p.addnext(new_paragraph._p)
    new_paragraph.style = style
    new_paragraph.add_run(text)
    return new_paragraph


def _add_cover(document: Document) -> None:
    title_matches = [paragraph for paragraph in document.paragraphs if paragraph.text.strip() == WORK_TITLE]
    if len(title_matches) != 1:
        raise ValueError(f"expected one work title, found {len(title_matches)}")
    title = title_matches[0]

    type_matches = [paragraph for paragraph in document.paragraphs if paragraph.text.strip().startswith("作品类型：")]
    if len(type_matches) != 1:
        raise ValueError(f"expected one work type line, found {len(type_matches)}")
    team_line = type_matches[0]

    competition = title.insert_paragraph_before(COMPETITION)
    track = title.insert_paragraph_before(TRACK)
    plan_type = title.insert_paragraph_before(PLAN_TYPE)
    _format_cover_paragraph(competition, size=18, bold=True, before=32, after=12)
    _format_cover_paragraph(track, size=16, bold=True, after=14)
    _format_cover_paragraph(plan_type, size=22, bold=True, after=20)

    _format_cover_paragraph(title, size=22, bold=True, before=10, after=28)
    _replace_text(team_line, f"团队名称：{TEAM}")
    _format_cover_paragraph(team_line, size=14, after=8)
    entry_line = _insert_after(team_line, f"参赛编号：{ENTRY_ID}", "First Paragraph")
    work_type_line = _insert_after(entry_line, WORK_TYPE, "First Paragraph")
    date_line = _insert_after(work_type_line, f"日期：{REVISION_DATE}", "First Paragraph")
    for paragraph in (entry_line, work_type_line, date_line):
        _format_cover_paragraph(paragraph, size=14, after=8)
    date_line.paragraph_format.space_after = Pt(0)


def _add_ai_disclosure(document: Document) -> None:
    if any("生成式人工智能辅助使用说明" in paragraph.text for paragraph in document.paragraphs):
        return
    markers = [
        paragraph
        for paragraph in document.paragraphs
        if paragraph.text.strip().startswith("模型包manifest")
    ]
    if len(markers) != 1:
        raise ValueError(f"expected one reproduction note, found {len(markers)}")
    disclosure = _insert_after(markers[0], AI_DISCLOSURE, "Body Text")
    disclosure.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    disclosure.paragraph_format.first_line_indent = None
    disclosure.paragraph_format.line_spacing = 1.0
    disclosure.paragraph_format.space_before = Pt(6)
    disclosure.paragraph_format.space_after = Pt(0)
    if disclosure.runs:
        prefix = "生成式人工智能辅助使用说明。"
        remainder = disclosure.runs[0].text[len(prefix) :]
        disclosure.runs[0].text = prefix
        disclosure.runs[0].bold = True
        disclosure.add_run(remainder)


def _normalize_template_styles(document: Document) -> None:
    for name in ("Normal", "Body Text", "First Paragraph"):
        if name not in [style.name for style in document.styles]:
            continue
        style = document.styles[name]
        style.paragraph_format.line_spacing = 1.0
        style.paragraph_format.space_before = Pt(0)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.widow_control = True

    for paragraph in document.paragraphs:
        style_name = paragraph.style.name if paragraph.style else ""
        if style_name.startswith("Heading"):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            paragraph.paragraph_format.first_line_indent = None


def _request_field_update(document: Document) -> None:
    settings = document.settings.element
    update = settings.find(qn("w:updateFields"))
    if update is None:
        update = OxmlElement("w:updateFields")
        settings.append(update)
    update.set(qn("w:val"), "true")


def _read_header_logo(source: Path) -> bytes:
    if not source.is_file():
        raise FileNotFoundError(f"header logo source not found: {source}")
    document = Document(source)
    candidates: list[bytes] = []
    for section in document.sections:
        for header in (section.header, section.first_page_header, section.even_page_header):
            for paragraph in header.paragraphs:
                for blip in paragraph._p.xpath(".//a:blip"):
                    relationship_id = blip.get(qn("r:embed"))
                    if relationship_id and relationship_id in header.part.related_parts:
                        part = header.part.related_parts[relationship_id]
                        blob = getattr(part, "blob", b"")
                        if blob:
                            candidates.append(blob)
    if not candidates:
        raise ValueError(f"no header logo found in {source}")
    return max(candidates, key=len)


def _apply_header_logo(document: Document, source: Path = HEADER_SOURCE) -> None:
    logo = _read_header_logo(source)
    document.settings.odd_and_even_pages_header_footer = True
    for section in document.sections:
        section.different_first_page_header_footer = True
        for header in (section.header, section.first_page_header, section.even_page_header):
            paragraph = header.paragraphs[0]
            for child in list(paragraph._p):
                if child.tag != qn("w:pPr"):
                    paragraph._p.remove(child)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            run = paragraph.add_run()
            run.add_picture(BytesIO(logo), width=Cm(3.68))
            for doc_property in paragraph._p.xpath(".//wp:docPr"):
                doc_property.set("title", "人工智能+6G青年创新创业专项赛标识")
                doc_property.set("descr", "人工智能+6G青年创新创业专项赛标识")


def finalize_report(source: Path, output: Path, header_source: Path = HEADER_SOURCE) -> None:
    if source.resolve() == output.resolve():
        raise ValueError("output must not overwrite the V4 source")
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, output)
    document = Document(output)
    _add_cover(document)
    _add_ai_disclosure(document)
    _normalize_template_styles(document)
    _apply_header_logo(document, header_source)
    _request_field_update(document)
    document.core_properties.author = ""
    document.core_properties.last_modified_by = ""
    document.core_properties.comments = ""
    document.save(output)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    finalize_report(args.input, args.output)
    print(f"output={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
