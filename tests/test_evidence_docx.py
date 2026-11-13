import tempfile
import unittest
from pathlib import Path

from docx import Document

from scripts.build_evidence_docx import postprocess_evidence


class EvidenceDocxTests(unittest.TestCase):
    def test_postprocess_builds_anonymous_cover_and_black_white_tables(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "evidence.docx"
            document = Document()
            document.add_heading("星地智调：AI+6G健康感知通信调度", level=1)
            document.add_heading("佐证材料", level=2)
            document.add_heading("一、材料用途与证据边界", level=2)
            document.add_paragraph("合成仿真与工程证据。")
            table = document.add_table(rows=2, cols=2)
            table.cell(0, 0).text = "证据"
            table.cell(0, 1).text = "结论"
            target.parent.mkdir(parents=True, exist_ok=True)
            document.save(target)

            postprocess_evidence(target)

            result = Document(target)
            self.assertEqual(result.paragraphs[0].style.name, "Title")
            self.assertTrue(result.sections[0].different_first_page_header_footer)
            self.assertGreaterEqual(len(result.tables), 1)
            self.assertNotIn("学校", "".join(p.text for p in result.paragraphs))


if __name__ == "__main__":
    unittest.main()
