import tempfile
import unittest
import base64
from io import BytesIO
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.shared import Inches


SCRIPT = Path(__file__).resolve().parents[1] / "docs" / "update_national_final_report.py"
SPEC = spec_from_file_location("update_national_final_report", SCRIPT)
MODULE = module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class NationalFinalReportUpdateTests(unittest.TestCase):
    def test_patch_report_updates_narrative_and_repairs_structural_labels(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.docx"
            output = Path(directory) / "output.docx"
            document = Document()
            logo = BytesIO(
                base64.b64decode(
                    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
                )
            )
            document.sections[0].header.paragraphs[0].add_run().add_picture(
                logo, width=Inches(1.8)
            )
            body_section = document.add_section(WD_SECTION.NEW_PAGE)
            body_section.different_first_page_header_footer = True
            body_section.header.is_linked_to_previous = False
            body_section.first_page_header.is_linked_to_previous = False
            body_section.even_page_header.is_linked_to_previous = False
            document.add_paragraph("日期：2026年11月13日")
            for marker in MODULE.REPLACEMENTS:
                document.add_paragraph(marker)
            document.add_paragraph("事件流字段（七类事件）")
            document.add_paragraph("事件流字段（七类事件）")
            document.add_paragraph("附录A 数据字典与参数表")
            document.add_paragraph("附录B 提交与复现清单")
            document.add_paragraph("附录C 主张—证据索引表")
            document.add_paragraph("附录D 术语表")
            document.core_properties.author = "private author"
            document.core_properties.last_modified_by = "private editor"
            document.save(source)

            MODULE.patch_report(source, output)

            result = Document(output)
            text = "\n".join(paragraph.text for paragraph in result.paragraphs)
            self.assertIn("事件流字段（九类事件）", text)
            self.assertNotIn("事件流字段（七类事件）", text)
            self.assertIn("附录A 数据字典与验证口径", text)
            self.assertIn("附录B 提交与复现清单", text)
            self.assertNotIn("附录C 主张—证据索引表", text)
            self.assertNotIn("附录D 术语表", text)
            self.assertIn("可信上线门禁与安全接管", text)
            self.assertIn("正式实验量化了三层价值", text)
            self.assertIn("完整哈希列于附录B与佐证材料", text)
            body_section = result.sections[1]
            drawing_xpath = ".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}drawing"
            for header in (
                body_section.header,
                body_section.first_page_header,
                body_section.even_page_header,
            ):
                self.assertTrue(
                    any(paragraph._p.findall(drawing_xpath) for paragraph in header.paragraphs)
                )
            self.assertEqual(result.core_properties.author, "")
            self.assertEqual(result.core_properties.last_modified_by, "")


if __name__ == "__main__":
    unittest.main()
