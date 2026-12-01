from __future__ import annotations

import copy
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "docs" / "report" / "星地智调_作品方案_v6_国赛封版候选.docx"
OUTPUT = ROOT / "docs" / "report" / "星地智调_作品方案_v7_国赛终版候选.docx"
OFFICIAL = Path(
    r"D:\AI Agent\Codex\Codex-WorkSpace\AAA_Competitions_26_27\Global_AI_Algorithm_Competition_6G"
    r"\Require\AI6G作品方案参考模板（场景设计）.docx"
)


def set_run_font(run, size: float | None = None, bold: bool | None = None, underline: bool | None = None) -> None:
    run.font.name = "Times New Roman"
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "宋体")
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if underline is not None:
        run.underline = underline


def clear_keep_properties(paragraph) -> None:
    for child in list(paragraph._p):
        if child.tag != qn("w:pPr"):
            paragraph._p.remove(child)


def set_cover_field(paragraph, label: str, value: str, value_size: float = 16) -> None:
    clear_keep_properties(paragraph)
    label_run = paragraph.add_run(label)
    value_run = paragraph.add_run(value)
    set_run_font(label_run, 16, False, False)
    set_run_font(value_run, value_size, False, True)


def clone_official_cover(doc: Document) -> None:
    official = Document(OFFICIAL)
    official_nodes = [copy.deepcopy(p._p) for p in official.paragraphs[:20]]
    for node in official_nodes:
        for sect_pr in node.xpath(".//w:sectPr"):
            sect_pr.getparent().remove(sect_pr)
    page_break_run = OxmlElement("w:r")
    page_break = OxmlElement("w:br")
    page_break.set(qn("w:type"), "page")
    page_break_run.append(page_break)
    official_nodes[-1].append(page_break_run)
    current_nodes = [p._p for p in doc.paragraphs[:9]]
    anchor = current_nodes[0]
    for node in official_nodes:
        anchor.addprevious(node)
    for node in current_nodes:
        node.getparent().remove(node)


def set_cover_values(doc: Document) -> None:
    for paragraph in doc.paragraphs[:20]:
        if paragraph.text == "人工智能+6G青年创新创业大赛":
            paragraph.runs[0].text = "人工智能+6G青年创新创业大赛"
        elif paragraph.text.startswith("团队名称"):
            set_cover_field(paragraph, "团队名称：", "对对队          ")
        elif paragraph.text.startswith("参赛编号"):
            set_cover_field(paragraph, "参赛编号：", "AIC-2026-22938744")
        elif paragraph.text.startswith("作品名称"):
            set_cover_field(paragraph, "作品名称：", "星地智调：AI+6G健康感知通信调度", 14)
        elif paragraph.text.startswith("日期："):
            clear_keep_properties(paragraph)
            run = paragraph.add_run("日期：2026年12月1日")
            set_run_font(run, 16, False, False)
    toc_title = next(p for p in doc.paragraphs if p.text.strip() in {"目录", "目  录"})
    toc_title.paragraph_format.page_break_before = True
    toc_title.paragraph_format.keep_with_next = True


def update_heading_levels(doc: Document) -> None:
    for paragraph in doc.paragraphs:
        if paragraph.style.name == "Heading 2":
            paragraph.style = doc.styles["Heading 1"]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif paragraph.style.name == "Heading 3":
            paragraph.style = doc.styles["Heading 2"]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        # Existing TOC entries are field results. Word regenerates them from
        # the updated TOC 1-2 instruction during the export pass; changing
        # them here would require a TOC 1 style that the v6 file does not
        # contain yet.

    for instr in doc._element.xpath(".//w:instrText"):
        if instr.text and "TOC" in instr.text:
            instr.text = re.sub(r'\\o\s+"\d+-\d+"', r'\\o "1-2"', instr.text)


def clone_run_with_text(run, text: str):
    new_run = copy.deepcopy(run._r)
    for child in list(new_run):
        if child.tag != qn("w:rPr"):
            new_run.remove(child)
    node = OxmlElement("w:t")
    if text.startswith(" ") or text.endswith(" "):
        node.set(qn("xml:space"), "preserve")
    node.text = text
    new_run.append(node)
    return new_run


def text_run_like(run, text: str):
    return clone_run_with_text(run, text)


def field_runs_like(run, instruction: str, display: str):
    def make_run(child):
        node = OxmlElement("w:r")
        rpr = run._r.find(qn("w:rPr"))
        if rpr is not None:
            node.append(copy.deepcopy(rpr))
        node.append(child)
        return node

    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" REF {instruction} \\h "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    value = OxmlElement("w:t")
    value.text = display
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    return [make_run(begin), make_run(instr), make_run(separate), make_run(value), make_run(end)]


def replace_run(run, nodes) -> None:
    parent = run._r.getparent()
    index = parent.index(run._r)
    parent.remove(run._r)
    for offset, node in enumerate(nodes):
        parent.insert(index + offset, node)


def add_bookmark_to_token(paragraph, token: str, name: str, bookmark_id: int) -> None:
    for run in paragraph.runs:
        if token not in run.text:
            continue
        before, after_token = run.text.split(token, 1)
        nodes = []
        if before:
            nodes.append(text_run_like(run, before))
        start = OxmlElement("w:bookmarkStart")
        start.set(qn("w:id"), str(bookmark_id))
        start.set(qn("w:name"), name)
        nodes.append(start)
        nodes.append(text_run_like(run, token))
        end = OxmlElement("w:bookmarkEnd")
        end.set(qn("w:id"), str(bookmark_id))
        nodes.append(end)
        if after_token:
            nodes.append(text_run_like(run, after_token))
        replace_run(run, nodes)
        return
    raise RuntimeError(f"cannot bookmark {token!r} in {paragraph.text!r}")


def replace_exact_run_with_reference(paragraph, marker: str, bookmarks: list[tuple[str, str]], left: str, separator: str, right: str) -> None:
    run = next((r for r in paragraph.runs if r.text == marker), None)
    if run is None:
        raise RuntimeError(f"run {marker!r} not found in {paragraph.text!r}")
    nodes = [text_run_like(run, left)] if left else []
    for i, (name, display) in enumerate(bookmarks):
        if i:
            nodes.append(text_run_like(run, separator))
        nodes.extend(field_runs_like(run, name, display))
    if right:
        nodes.append(text_run_like(run, right))
    replace_run(run, nodes)


def build_cross_references(doc: Document) -> None:
    bookmark_id = 2000

    bibliography = {
        i: next(p for p in doc.paragraphs if p.text.startswith(f"[{i}]"))
        for i in range(1, 9)
    }
    for i, paragraph in bibliography.items():
        add_bookmark_to_token(paragraph, str(i), f"ref_{i}", bookmark_id)
        bookmark_id += 1

    claim_table = doc.tables[20]
    claim_codes = ["P1", "P2", "E1", "E2", "D1", "D2", "D3", "R1", "R2"]
    for code in claim_codes:
        cell = next(
            cell
            for row in claim_table.rows
            for cell in row.cells
            if cell.text.startswith(f"claim-{code}")
        )
        add_bookmark_to_token(cell.paragraphs[0], code, f"claim_{code}", bookmark_id)
        bookmark_id += 1

    citation_specs = {
        "[1]": [("ref_1", "1")],
        "[2-3]": [("ref_2", "2"), ("ref_3", "3")],
        "[4]": [("ref_4", "4")],
        "[5-6]": [("ref_5", "5"), ("ref_6", "6")],
        "[7-8]": [("ref_7", "7"), ("ref_8", "8")],
    }
    for paragraph in doc.paragraphs:
        if paragraph.text.startswith("[") and re.match(r"^\[\d+\]", paragraph.text):
            continue
        for marker, refs in citation_specs.items():
            if marker in paragraph.text:
                replace_exact_run_with_reference(paragraph, marker, refs, "[", "–", "]")

    for paragraph in doc.paragraphs:
        for code in claim_codes:
            if f"〔{code}〕" not in paragraph.text:
                continue
            run = next((r for r in paragraph.runs if r.text == code), None)
            if run is None:
                raise RuntimeError(f"evidence code run not found: {code} in {paragraph.text!r}")
            replace_run(run, field_runs_like(run, f"claim_{code}", code))


def set_bold_prefix(paragraph, prefix: str) -> None:
    consumed = 0
    for run in list(paragraph.runs):
        if consumed >= len(prefix):
            break
        text = run.text
        remaining = len(prefix) - consumed
        if len(text) <= remaining:
            run.bold = True
            consumed += len(text)
        else:
            left = clone_run_with_text(run, text[:remaining])
            right = clone_run_with_text(run, text[remaining:])
            left_rpr = left.get_or_add_rPr()
            bold = left_rpr.find(qn("w:b"))
            if bold is None:
                bold = OxmlElement("w:b")
                left_rpr.append(bold)
            bold.set(qn("w:val"), "1")
            replace_run(run, [left, right])
            consumed += remaining
    if consumed != len(prefix):
        raise RuntimeError(f"could not bold full prefix {prefix!r} in {paragraph.text!r}")


def fix_text_and_emphasis(doc: Document) -> None:
    quote_replacements = {
        "本作品为”面向实际需求的应用场景设计方案”": "本作品为“面向实际需求的应用场景设计方案”",
        "目标方向”越小越好”": "目标方向“越小越好”",
        "保证”每个需求都有实现、每个指标都有度量”": "保证“每个需求都有实现、每个指标都有度量”",
        "以”保留原始评分、以解释码覆盖动作”": "以“保留原始评分、以解释码覆盖动作”",
        "而是”标签辨识度”": "而是“标签辨识度”",
    }
    spacing_replacements = {
        "task×mode": "task × mode",
        "SOC下界": "SOC 下界",
        "ACK超时": "ACK 超时",
        "至run_id": "至 run_id",
        "用run_id": "用 run_id",
    }
    for paragraph in doc.paragraphs:
        for run in paragraph.runs:
            updated = run.text
            for old, new in {**quote_replacements, **spacing_replacements}.items():
                updated = updated.replace(old, new)
            if updated != run.text:
                run.text = updated
        missing_open = paragraph.text.count("”") - paragraph.text.count("“")
        if missing_open > 0:
            for run in paragraph.runs:
                if missing_open <= 0:
                    break
                if "”" in run.text:
                    run.text = run.text.replace("”", "“", 1)
                    missing_open -= 1

    bold_prefixes = {
        "痛点二：": "痛点二：",
        "第3步 AI评分。": "第3步 AI评分。",
        "第4步 约束解码。": "第4步 约束解码。",
        "第6步 评估与证据。": "第6步 评估与证据。",
        "证据一：规则矩阵360次运行": "证据一：规则矩阵360次运行",
    }
    for startswith, prefix in bold_prefixes.items():
        paragraph = next(p for p in doc.paragraphs if p.text.startswith(startswith))
        set_bold_prefix(paragraph, prefix)


def revise_scene_abstract(doc: Document) -> None:
    parts = [
        "本场景面向低轨卫星健康遥测下传需求。当异常摘要、周期状态记录和批量历史数据同时进入队列时，测运控系统需要在短时可见窗口、随机丢失、传播时延和有限能源约束下，决定传输对象、链路模式与发送时机。固定优先级能够处理单一规则，却难以同时兼顾任务价值、完成期限和后续能量安全。",
        "“星地智调”把保守电池健康估计、任务队列、预测窗口、链路模式与协议状态组织为统一观测。AI 对 task × mode 候选动作进行相对价值估计，6G/NTN 链路状态定义可用窗口、传输容量和执行成本，约束解码器再检查窗口、数据位置、单在途、能量储备与字节配额。通过分块发送、确认、超时重传、接收端去重和状态回写，系统形成从健康感知到任务估值、通信裁决、协议执行和证据归档的闭环。",
        "工程平台支持场景参数编辑、仿真运行、事件流回放、策略比较、结果导出与证据追溯。预登记验证覆盖18类工况、180条独立轨迹和三种策略，完成540/540次运行并独立复算。系统将场景配置、模型版本、动作理由、协议事件和结果文件绑定到同一运行记录，为上线门禁和规则接管提供核对依据。验证结论的适用边界为本批登记合成仿真工况。",
    ]
    start = next(i for i, p in enumerate(doc.paragraphs) if p.text == "（六）场景摘要")
    end = next(i for i, p in enumerate(doc.paragraphs) if i > start and p.text == "二、场景需求分析")
    target = doc.paragraphs[start + 1 : end]
    if len(target) != 3:
        raise RuntimeError(f"expected 3 abstract paragraphs, got {len(target)}")
    for paragraph, text in zip(target, parts):
        clear_keep_properties(paragraph)
        paragraph.add_run(text)


def normalize_figures_and_captions(doc: Document) -> None:
    if "Figure Image" in doc.styles:
        figure_style = doc.styles["Figure Image"]
    else:
        figure_style = doc.styles.add_style("Figure Image", WD_STYLE_TYPE.PARAGRAPH)
    figure_style.base_style = None
    figure_style.font.name = "Times New Roman"
    figure_style._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "宋体")
    figure_style.font.size = Pt(12)
    figure_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    figure_style.paragraph_format.left_indent = Cm(0)
    figure_style.paragraph_format.right_indent = Cm(0)
    figure_style.paragraph_format.first_line_indent = Cm(0)
    figure_style.paragraph_format.space_before = Pt(6)
    figure_style.paragraph_format.space_after = Pt(3)
    figure_style.paragraph_format.line_spacing = 1.0

    if "Centered Caption" in doc.styles:
        caption_style = doc.styles["Centered Caption"]
    else:
        caption_style = doc.styles.add_style("Centered Caption", WD_STYLE_TYPE.PARAGRAPH)
    caption_style.base_style = None
    caption_style.font.name = "Times New Roman"
    caption_style._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "宋体")
    caption_style.font.size = Pt(10.5)
    caption_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_style.paragraph_format.left_indent = Cm(0)
    caption_style.paragraph_format.right_indent = Cm(0)
    caption_style.paragraph_format.first_line_indent = Cm(0)
    caption_style.paragraph_format.space_before = Pt(3)
    caption_style.paragraph_format.space_after = Pt(6)
    caption_style.paragraph_format.line_spacing = 1.0

    def clear_direct_layout(paragraph) -> None:
        ppr = paragraph._p.get_or_add_pPr()
        for tag in ["w:ind", "w:jc", "w:spacing"]:
            node = ppr.find(qn(tag))
            if node is not None:
                ppr.remove(node)

    for paragraph in doc.paragraphs:
        if paragraph._p.xpath(".//w:drawing"):
            paragraph.style = figure_style
            clear_direct_layout(paragraph)
        if paragraph.style.name in {"Caption", "Centered Caption"}:
            paragraph.style = caption_style
            clear_direct_layout(paragraph)


def clear_metadata_and_enable_updates(doc: Document) -> None:
    props = doc.core_properties
    props.author = ""
    props.last_modified_by = ""
    props.title = ""
    props.subject = ""
    props.keywords = ""
    props.comments = ""
    settings = doc.settings._element
    update = settings.find(qn("w:updateFields"))
    if update is None:
        update = OxmlElement("w:updateFields")
        settings.append(update)
    update.set(qn("w:val"), "true")


def main() -> None:
    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)
    if not OFFICIAL.exists():
        raise FileNotFoundError(OFFICIAL)

    doc = Document(SOURCE)
    clone_official_cover(doc)
    doc.save(OUTPUT)

    doc = Document(OUTPUT)
    set_cover_values(doc)
    update_heading_levels(doc)
    fix_text_and_emphasis(doc)
    revise_scene_abstract(doc)
    build_cross_references(doc)
    normalize_figures_and_captions(doc)
    clear_metadata_and_enable_updates(doc)
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
