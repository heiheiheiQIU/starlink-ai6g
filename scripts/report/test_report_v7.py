from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn


ROOT = Path(__file__).resolve().parents[2]
DOCX = ROOT / "docs" / "report" / "星地智调_作品方案_v7_国赛终版候选.docx"


def fail(message: str) -> None:
    raise AssertionError(message)


def xml_text(path: Path) -> str:
    with zipfile.ZipFile(path) as zf:
        return "\n".join(
            zf.read(name).decode("utf-8", errors="replace")
            for name in zf.namelist()
            if name.endswith((".xml", ".rels"))
        )


def main() -> None:
    if not DOCX.exists():
        fail(f"missing output: {DOCX}")

    doc = Document(DOCX)
    text = "\n".join(p.text for p in doc.paragraphs)
    xml = xml_text(DOCX)

    cover_text = [p.text.rstrip() for p in doc.paragraphs[:20] if p.text.strip()]
    expected_cover = [
        "人工智能+6G青年创新创业大赛",
        "场景设计赛道",
        "场景设计方案",
        "团队名称：对对队",
        "参赛编号：AIC-2026-22938744",
        "作品名称：星地智调：AI+6G健康感知通信调度",
        "日期：2026年12月1日",
    ]
    if cover_text != expected_cover:
        fail(f"cover mismatch: {cover_text!r}")
    if "作品类型：" in "\n".join(p.text for p in doc.paragraphs[:25]):
        fail("unauthorized cover field remains")
    toc_title = next(p for p in doc.paragraphs if p.text.strip() in {"目录", "目  录"})
    if toc_title.paragraph_format.page_break_before is not True:
        fail("TOC title is not forced onto a new page")

    heading1 = [p.text for p in doc.paragraphs if p.style.name == "Heading 1"]
    heading2 = [p.text for p in doc.paragraphs if p.style.name == "Heading 2"]
    if len(heading1) != 11:
        fail(f"Heading 1 count={len(heading1)}, expected 11")
    if len(heading2) != 32:
        fail(f"Heading 2 count={len(heading2)}, expected 32")
    if 'TOC \\o "1-2"' not in xml:
        fail("TOC field does not use levels 1-2")

    for bad in [
        "本作品为”",
        "目标方向”",
        "保证”每个需求",
        "以”保留原始评分",
        "而是”标签辨识度",
    ]:
        if bad in text:
            fail(f"bad quote remains: {bad}")

    expected_bold_prefixes = [
        "痛点二：",
        "第3步 AI评分。",
        "第4步 约束解码。",
        "第6步 评估与证据。",
        "证据一：规则矩阵360次运行",
    ]
    for prefix in expected_bold_prefixes:
        para = next((p for p in doc.paragraphs if p.text.startswith(prefix)), None)
        if para is None:
            fail(f"missing paragraph: {prefix}")
        covered = "".join(r.text for r in para.runs if r.bold)
        if not covered.startswith(prefix):
            fail(f"prefix is not fully bold: {prefix!r}; bold={covered!r}")

    for name in [*(f"ref_{i}" for i in range(1, 9)), "claim_P1", "claim_P2", "claim_E1", "claim_E2", "claim_D1", "claim_D2", "claim_D3", "claim_R1", "claim_R2"]:
        if f'w:name="{name}"' not in xml:
            fail(f"missing bookmark: {name}")
        if f"REF {name} \\h" not in xml:
            fail(f"missing REF field: {name}")

    abstract_heading = next(i for i, p in enumerate(doc.paragraphs) if p.text == "（六）场景摘要")
    next_heading = next(i for i, p in enumerate(doc.paragraphs) if i > abstract_heading and p.text == "二、场景需求分析")
    abstract = "".join(p.text for p in doc.paragraphs[abstract_heading + 1 : next_heading])
    count = len(re.sub(r"\s+", "", abstract))
    if not 470 <= count <= 480:
        fail(f"scene abstract count={count}, expected 470..480")

    for p in doc.paragraphs:
        has_drawing = bool(p._p.xpath(".//w:drawing"))
        if has_drawing:
            effective_alignment = p.alignment or p.style.paragraph_format.alignment
            if effective_alignment != WD_ALIGN_PARAGRAPH.CENTER:
                fail(f"drawing paragraph not centered: {p.text[:30]!r}")
            if p.style.name != "Figure Image":
                fail(f"drawing paragraph has wrong style: {p.style.name}")
            if p._p.xpath("./w:pPr/w:ind"):
                fail("drawing paragraph has direct indentation")
        if p.style.name == "Centered Caption":
            effective_alignment = p.alignment or p.style.paragraph_format.alignment
            if effective_alignment != WD_ALIGN_PARAGRAPH.CENTER:
                fail(f"caption not explicitly centered: {p.text!r}")
    caption_count = sum(p.style.name == "Centered Caption" for p in doc.paragraphs)
    if caption_count != 34:
        fail(f"centered caption count={caption_count}, expected 34")

    for keyword in ["华南师范大学", "人工智能学院", "秦愉哲", "丘靖伟", "李浩霖", "指导教师", "指导老师", "XA-2026-08"]:
        if keyword in xml:
            fail(f"identity or legacy keyword found: {keyword}")

    print("REPORT_V7_VERIFY=PASS")
    print(f"heading1={len(heading1)} heading2={len(heading2)} abstract_chars={count}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"REPORT_V7_VERIFY=FAIL: {exc}", file=sys.stderr)
        raise
