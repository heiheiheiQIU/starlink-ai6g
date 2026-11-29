import hashlib
import tempfile
import unittest
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn


SCRIPT = Path(__file__).resolve().parents[1] / "docs" / "fix_national_final_report_layout.py"
SOURCE = (
    Path(__file__).resolve().parents[2]
    / "docs"
    / "report"
    / "星地智调_作品方案_v5_国赛合规候选.docx"
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class FixNationalFinalReportLayoutTests(unittest.TestCase):
    def test_fix_preserves_v5_and_prevents_identifier_character_splitting(self):
        spec = spec_from_file_location("fix_national_final_report_layout", SCRIPT)
        module = module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "v6.docx"
            original_sha = sha256(SOURCE)
            module.fix_layout(SOURCE, output)

            self.assertEqual(sha256(SOURCE), original_sha)
            result = Document(output)

            identifiers = {
                "WindowForecast",
                "ValuedCandidate[]",
                "telemetry_candidates",
                "trajectories_per_cell",
            }
            found = set()
            for table in result.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip() in identifiers:
                            found.add(cell.text.strip())
                            self.assertIsNotNone(
                                cell._tc.get_or_add_tcPr().find(qn("w:noWrap"))
                            )
            self.assertEqual(found, identifiers)

            fallback_table = next(
                table
                for table in result.tables
                if "MODEL_UNAVAILABLE"
                in "\n".join(cell.text for row in table.rows for cell in row.cells)
            )
            final_behavior = fallback_table.rows[-1].cells[2].text
            self.assertEqual(
                final_behavior.splitlines(),
                ["INVALID_SCORE /", "NO_VALID_CANDIDATE", "→ EDF"],
            )
            self.assertEqual(
                fallback_table.rows[-1].cells[2].paragraphs[0].alignment,
                WD_ALIGN_PARAGRAPH.LEFT,
            )

            feature_table = next(
                table
                for table in result.tables
                if "sim_time_s" in "\n".join(cell.text for row in table.rows for cell in row.cells)
                and "priority_weight" in "\n".join(
                    cell.text for row in table.rows for cell in row.cells
                )
            )
            feature_cells = [row.cells[1] for row in feature_table.rows[1:]]
            self.assertTrue(all("\n" in cell.text or "," not in cell.text for cell in feature_cells))

            equation = next(
                paragraph
                for paragraph in result.paragraphs
                if "Tslot" in "".join(paragraph._p.itertext())
                and "Csend" in "".join(paragraph._p.itertext())
            )
            indentation = equation._p.get_or_add_pPr().find(qn("w:ind"))
            self.assertTrue(
                indentation is None or indentation.get(qn("w:firstLine")) in (None, "0")
            )
            math_sizes = equation._p.xpath(".//m:oMath//w:sz/@w:val")
            self.assertTrue(math_sizes)
            self.assertTrue(all(int(value) <= 21 for value in math_sizes))


if __name__ == "__main__":
    unittest.main()
