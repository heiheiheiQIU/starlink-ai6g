import unittest
import os
import tempfile
import zipfile
from pathlib import Path
from unittest.mock import patch

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

from scripts.build_report_docx import (
    _add_page_numbers,
    compact_final_reproduction_note,
    configure_reference_document,
    insert_report_front_matter,
    normalize_body_heading_alignment,
    normalize_body_typography,
    resolve_pandoc,
)


class ReportSubmissionLayoutTests(unittest.TestCase):
    def test_pandoc_can_be_resolved_from_an_explicit_portable_environment_path(self):
        with tempfile.TemporaryDirectory() as directory:
            executable = Path(directory) / "pandoc.exe"
            executable.write_bytes(b"stub")
            with patch.dict(os.environ, {"PANDOC_PATH": str(executable)}, clear=False):
                self.assertEqual(resolve_pandoc(), executable)

    def test_front_matter_converts_title_and_inserts_live_toc_before_body(self):
        document = Document()
        document.add_heading("星地智调：AI+6G健康感知通信调度", level=1)
        document.add_paragraph("作品类型：面向实际需求的应用场景设计方案")
        document.add_heading("作品简介", level=2)
        document.add_paragraph("正文")

        insert_report_front_matter(document)

        self.assertEqual(document.paragraphs[0].style.name, "Title")
        self.assertEqual(document.paragraphs[0].text, "星地智调：AI+6G健康感知通信调度")
        self.assertIn("目录", [paragraph.text for paragraph in document.paragraphs])
        field_codes = "".join(
            node.text or ""
            for paragraph in document.paragraphs
            for node in paragraph._p.iter(qn("w:instrText"))
        )
        self.assertIn('TOC \\o "1-3" \\h \\z \\u', field_codes)

    def test_normal_and_caption_styles_leave_readable_vertical_spacing(self):
        document = Document()
        configure_reference_document(document)
        self.assertGreaterEqual(document.styles["Normal"].paragraph_format.space_after.pt, 3)
        self.assertGreaterEqual(document.styles["Normal"].paragraph_format.line_spacing, 1.15)
        self.assertGreaterEqual(document.styles["Caption"].paragraph_format.space_before.pt, 6)
        self.assertGreaterEqual(document.styles["Caption"].paragraph_format.space_after.pt, 6)

    def test_body_headings_are_left_aligned_while_cover_title_remains_centered(self):
        document = Document()
        title = document.add_paragraph("星地智调", style="Title")
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        headings = [
            document.add_heading("一、场景方案", level=1),
            document.add_heading("（一）需求分析", level=2),
            document.add_heading("1. 业务约束", level=3),
        ]
        for paragraph in headings:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

        normalize_body_heading_alignment(document)

        self.assertEqual(title.alignment, WD_ALIGN_PARAGRAPH.CENTER)
        self.assertTrue(
            all(paragraph.alignment == WD_ALIGN_PARAGRAPH.LEFT for paragraph in headings)
        )

    def test_body_copy_is_justified_and_lists_are_left_aligned(self):
        document = Document()
        for style_name in ("First Paragraph", "Compact"):
            if style_name not in [style.name for style in document.styles]:
                document.styles.add_style(style_name, WD_STYLE_TYPE.PARAGRAPH)
        cover_meta = document.add_paragraph("作品类型", style="First Paragraph")
        cover_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
        document.add_heading("作品简介", level=2)
        body = document.add_paragraph("正文段落", style="Body Text")
        body.alignment = WD_ALIGN_PARAGRAPH.CENTER
        first = document.add_paragraph("章节首段", style="First Paragraph")
        first.alignment = WD_ALIGN_PARAGRAPH.CENTER
        compact = document.add_paragraph("列表条目", style="Compact")
        compact.alignment = WD_ALIGN_PARAGRAPH.CENTER

        normalize_body_typography(document)

        self.assertEqual(cover_meta.alignment, WD_ALIGN_PARAGRAPH.CENTER)
        self.assertEqual(body.alignment, WD_ALIGN_PARAGRAPH.JUSTIFY)
        self.assertEqual(first.alignment, WD_ALIGN_PARAGRAPH.JUSTIFY)
        self.assertEqual(compact.alignment, WD_ALIGN_PARAGRAPH.LEFT)

    def test_submission_docx_preserves_svg_figures_with_office_fallbacks(self):
        report = (
            Path(__file__).resolve().parents[1]
            / "docs"
            / "report"
            / "星地智调_作品方案_v4_提交版.docx"
        )
        if not report.exists():
            self.skipTest("submission report has not been built")
        with zipfile.ZipFile(report) as archive:
            media = [name for name in archive.namelist() if name.startswith("word/media/")]
        svg_count = sum(name.lower().endswith(".svg") for name in media)
        png_count = sum(name.lower().endswith(".png") for name in media)
        self.assertEqual(svg_count, 12)
        self.assertEqual(png_count, 12)

    def test_submission_pdf_has_no_embedded_attachment_tree(self):
        report = (
            Path(__file__).resolve().parents[1]
            / "晋级之路"
            / "Final_Product"
            / "01_国赛上传终版"
            / "技术报告.pdf"
        )
        payload = report.read_bytes()
        self.assertFalse(b"/EmbeddedFiles" in payload)
        self.assertFalse(b"/Type /Filespec" in payload)
        self.assertFalse(b"equation-1.xml" in payload)

    def test_cover_suppresses_page_number_but_body_footer_keeps_page_field(self):
        document = Document()
        _add_page_numbers(document)
        section = document.sections[0]
        self.assertTrue(section.different_first_page_header_footer)
        self.assertEqual(section.first_page_footer.paragraphs[0].text, "")
        field_codes = "".join(
            node.text or ""
            for paragraph in section.footer.paragraphs
            for node in paragraph._p.iter(qn("w:instrText"))
        )
        self.assertIn("PAGE", field_codes)

    def test_final_reproduction_boundary_note_is_compact_but_readable(self):
        document = Document()
        paragraph = document.add_paragraph(
            "模型包manifest 949370f6…和结果包完整SHA清单随代码与佐证材料提交。"
        )
        compact_final_reproduction_note(document)
        self.assertLessEqual(paragraph.paragraph_format.line_spacing, 1.05)
        self.assertEqual(paragraph.paragraph_format.space_after.pt, 0)
        self.assertTrue(all(run.font.size.pt <= 10.5 for run in paragraph.runs))


if __name__ == "__main__":
    unittest.main()
