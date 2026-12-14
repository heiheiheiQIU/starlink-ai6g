from __future__ import annotations

import argparse
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


def set_run_font(run, east_asia: str, latin: str, size: float, bold: bool = False) -> None:
    run.font.name = latin
    run.font.size = Pt(size)
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia)


def set_style_font(style, east_asia: str, latin: str, size: float, bold: bool = False) -> None:
    style.font.name = latin
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), east_asia)
    color = style.element.rPr.find(qn("w:color"))
    if color is not None:
        color.attrib.pop(qn("w:themeColor"), None)
        color.attrib.pop(qn("w:themeShade"), None)


def remove_title_border(style) -> None:
    paragraph_properties = style.element.find(qn("w:pPr"))
    if paragraph_properties is None:
        return
    borders = paragraph_properties.find(qn("w:pBdr"))
    if borders is not None:
        paragraph_properties.remove(borders)


def add_simple_field(paragraph, instruction: str, display: str = "0") -> OxmlElement:
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), instruction)
    run = OxmlElement("w:r")
    text = OxmlElement("w:t")
    text.text = display
    run.append(text)
    field.append(run)
    paragraph._p.append(field)
    return field


def add_bookmark_around_field(paragraph, name: str, instruction: str, display: str) -> None:
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), "10")
    start.set(qn("w:name"), name)
    paragraph._p.append(start)
    add_simple_field(paragraph, instruction, display)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), "10")
    paragraph._p.append(end)


def apply_three_line_borders(table) -> None:
    tbl_pr = table._tbl.tblPr
    existing = tbl_pr.find(qn("w:tblBorders"))
    if existing is not None:
        tbl_pr.remove(existing)
    borders = OxmlElement("w:tblBorders")
    for edge, size in (("top", "12"), ("insideH", "6"), ("bottom", "12")):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "000000")
        borders.append(element)
    tbl_pr.append(borders)


def add_native_equation(paragraph) -> None:
    math_para = OxmlElement("m:oMathPara")
    math = OxmlElement("m:oMath")
    run = OxmlElement("m:r")
    text = OxmlElement("m:t")
    text.text = "y = f(x; θ)"
    run.append(text)
    math.append(run)
    math_para.append(math)
    paragraph._p.append(math_para)


def build(output: Path) -> None:
    doc = Document()
    section = doc.sections[0]
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.8)
    section.right_margin = Cm(2.8)

    styles = doc.styles
    set_style_font(styles["Normal"], "宋体", "Times New Roman", 12)
    styles["Normal"].paragraph_format.line_spacing = 1.5
    styles["Normal"].paragraph_format.first_line_indent = Cm(0.74)
    set_style_font(styles["Title"], "黑体", "Times New Roman", 20, True)
    remove_title_border(styles["Title"])
    set_style_font(styles["Subtitle"], "宋体", "Times New Roman", 12)
    set_style_font(styles["Heading 1"], "黑体", "Times New Roman", 16, True)
    set_style_font(styles["Heading 2"], "黑体", "Times New Roman", 14, True)
    set_style_font(styles["Heading 3"], "黑体", "Times New Roman", 12, True)
    set_style_font(styles["Caption"], "宋体", "Times New Roman", 10.5)
    styles["Caption"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.core_properties.author = ""
    doc.core_properties.last_modified_by = ""
    doc.core_properties.title = "通用技术报告模板"
    doc.core_properties.subject = "可编辑技术报告工程"

    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.add_run("[[作品或项目名称]]")
    subtitle = doc.add_paragraph(style="Subtitle")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run("技术报告")
    doc.add_paragraph("[[版本 / 日期 / 匿名编号]]").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

    toc_title = doc.add_paragraph("目录", style="Heading 1")
    toc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    toc = doc.add_paragraph()
    add_simple_field(toc, 'TOC \\o "1-3" \\h \\z \\u', "更新域以生成目录")
    doc.add_page_break()

    doc.add_paragraph("摘要", style="Heading 1")
    doc.add_paragraph("[[用场景、矛盾、方法、关键结果与边界概括全文。数字只能来自已核验事实登记。]]")
    keyword = doc.add_paragraph()
    keyword.paragraph_format.first_line_indent = Cm(0)
    run = keyword.add_run("关键词：")
    set_run_font(run, "黑体", "Times New Roman", 12, True)
    keyword.add_run("[[关键词1]]；[[关键词2]]；[[关键词3]]")

    doc.add_paragraph("1 场景与需求", style="Heading 1")
    doc.add_paragraph("1.1 业务问题", style="Heading 2")
    doc.add_paragraph("[[说明真实业务对象、约束、现有做法和必须解决的冲突。]]")
    ref = doc.add_paragraph("总体方案见图 ")
    ref.paragraph_format.first_line_indent = Cm(0.74)
    add_simple_field(ref, "REF fig_architecture \\h", "1")
    ref.add_run("。正文应解释图所表达的因果或流程。")

    figure = doc.add_paragraph()
    figure.alignment = WD_ALIGN_PARAGRAPH.CENTER
    placeholder = figure.add_run("[[在此插入可编辑矢量架构图]]")
    placeholder.font.color.rgb = RGBColor(89, 89, 89)
    caption = doc.add_paragraph(style="Caption")
    caption.add_run("图 ")
    add_bookmark_around_field(caption, "fig_architecture", "SEQ Figure \\* ARABIC", "1")
    caption.add_run("　[[总体技术架构与数据流]]")

    doc.add_paragraph("1.2 需求指标", style="Heading 2")
    table_caption = doc.add_paragraph(style="Caption")
    table_caption.add_run("表 ")
    add_simple_field(table_caption, "SEQ Table \\* ARABIC", "1")
    table_caption.add_run("　[[需求、指标与证据]]")
    table = doc.add_table(rows=3, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ("需求", "指标", "目标/约束", "证据")
    for index, value in enumerate(headers):
        cell = table.cell(0, index)
        cell.text = value
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for run in cell.paragraphs[0].runs:
            run.bold = True
    for row_index in (1, 2):
        values = (f"[[需求{row_index}]]", "[[指标]]", "[[数值/单位]]", "[[来源ID]]")
        for column, value in enumerate(values):
            table.cell(row_index, column).text = value
    apply_three_line_borders(table)

    doc.add_paragraph("2 技术方案", style="Heading 1")
    doc.add_paragraph("2.1 模型或算法", style="Heading 2")
    doc.add_paragraph("[[说明输入、输出、假设、约束、算法步骤、复杂度与失败处理。]]")
    equation = doc.add_paragraph()
    equation.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_native_equation(equation)
    doc.add_paragraph("式中，x 为[[变量定义与单位]]，θ 为[[参数定义与来源]]。", style="Normal")

    doc.add_paragraph("3 系统实现与实验验证", style="Heading 1")
    doc.add_paragraph("3.1 工程实现", style="Heading 2")
    doc.add_paragraph("[[说明模块、接口、环境、复现入口和异常处理。]]")
    doc.add_paragraph("3.2 实验设计与结果", style="Heading 2")
    doc.add_paragraph("[[说明比较对象、样本/场景、指标、统计方法、结果和适用范围。]]")

    doc.add_paragraph("4 局限与后续工作", style="Heading 1")
    doc.add_paragraph("[[区分已完成、未完成、外推限制、风险和下一步验证。]]")

    doc.add_paragraph("参考文献", style="Heading 1")
    reference = doc.add_paragraph()
    reference.paragraph_format.first_line_indent = Cm(0)
    reference.add_run("[1] [[作者/机构. 题名. 载体, 年份. DOI/URL.]]")

    doc.add_paragraph("附录 A 复现说明", style="Heading 1")
    doc.add_paragraph("[[列出环境、依赖、命令、输入输出、预计耗时、随机性、支撑材料和文件清单。]]")

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_simple_field(footer, "PAGE", "1")

    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build reusable technical report DOCX template")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    build(args.output)


if __name__ == "__main__":
    main()
