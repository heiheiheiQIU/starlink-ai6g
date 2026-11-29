import hashlib
import tempfile
import unittest
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK


SCRIPT = Path(__file__).resolve().parents[1] / "docs" / "finalize_national_final_report.py"
SPEC = spec_from_file_location("finalize_national_final_report", SCRIPT)
MODULE = module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class FinalizeNationalFinalReportTests(unittest.TestCase):
    def test_finalize_adds_official_cover_disclosure_and_template_spacing(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.docx"
            output = Path(directory) / "output.docx"
            document = Document()
            document.styles.add_style("First Paragraph", WD_STYLE_TYPE.PARAGRAPH)
            title = document.add_paragraph("星地智调：AI+6G健康感知通信调度")
            title.style = "Title"
            kind = document.add_paragraph("作品类型：☑ 面向实际需求的应用场景设计方案")
            kind.style = "First Paragraph"
            document.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            document.add_paragraph("目录").style = "Title"
            document.add_paragraph("一、场景概述").style = "Heading 1"
            document.add_paragraph("附录B：提交与复现清单").style = "Heading 2"
            document.add_paragraph("模型包manifest随材料提交。").style = "Body Text"
            document.core_properties.author = "private author"
            document.core_properties.last_modified_by = "private editor"
            document.save(source)
            original_sha = sha256(source)

            MODULE.finalize_report(source, output)

            self.assertEqual(sha256(source), original_sha)
            result = Document(output)
            text = "\n".join(paragraph.text for paragraph in result.paragraphs)
            self.assertIn("人工智能+6G青年创新创业专项赛", text)
            self.assertIn("场景设计赛道", text)
            self.assertIn("场景设计方案", text)
            self.assertIn("团队名称：对对队", text)
            self.assertIn("参赛编号：AIC-2026-22938744", text)
            self.assertIn("日期：2026年11月29日", text)
            self.assertIn("生成式人工智能辅助使用说明", text)
            self.assertIn("不作为实验事实来源", text)
            self.assertNotIn("private author", text)
            self.assertEqual(result.core_properties.author, "")
            self.assertEqual(result.core_properties.last_modified_by, "")
            self.assertEqual(result.styles["Normal"].paragraph_format.line_spacing, 1.0)
            self.assertEqual(result.styles["Body Text"].paragraph_format.line_spacing, 1.0)
            for section in result.sections:
                for header in (
                    section.header,
                    section.first_page_header,
                    section.even_page_header,
                ):
                    self.assertTrue(
                        any(paragraph._p.xpath(".//w:drawing") for paragraph in header.paragraphs)
                    )
            for paragraph in result.paragraphs:
                if paragraph.style and paragraph.style.name.startswith("Heading"):
                    self.assertEqual(paragraph.alignment, WD_ALIGN_PARAGRAPH.LEFT)


if __name__ == "__main__":
    unittest.main()
