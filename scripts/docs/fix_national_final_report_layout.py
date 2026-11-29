"""Fix the four audited layout defects in the signed V5 report.

The script creates a new DOCX and deliberately leaves the V5 source untouched.
Only table geometry, technical-identifier line breaking, and equation font sizing
are changed; report wording, figures, facts, fields, and experiment results remain
unchanged.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


def _table_text(table) -> str:
    return "\n".join(cell.text for row in table.rows for cell in row.cells)


def _find_table(document: Document, *markers: str):
    matches = [
        table
        for table in document.tables
        if all(marker in _table_text(table) for marker in markers)
    ]
    if len(matches) != 1:
        raise ValueError(f"expected one table for markers {markers!r}, found {len(matches)}")
    return matches[0]


def _set_cell_width(cell, width_cm: float) -> None:
    width = Cm(width_cm)
    cell.width = width
    tc_width = cell._tc.get_or_add_tcPr().get_or_add_tcW()
    tc_width.set(qn("w:w"), str(int(width / 635)))
    tc_width.set(qn("w:type"), "dxa")


def _set_fixed_widths(table, widths_cm: list[float]) -> None:
    if len(table.columns) != len(widths_cm):
        raise ValueError("column width count does not match table")
    table.autofit = False
    table_properties = table._tbl.tblPr
    layout = table_properties.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        table_properties.append(layout)
    layout.set(qn("w:type"), "fixed")

    grid_columns = table._tbl.tblGrid.findall(qn("w:gridCol"))
    for index, width_cm in enumerate(widths_cm):
        width = Cm(width_cm)
        if index < len(grid_columns):
            grid_columns[index].set(qn("w:w"), str(int(width / 635)))
        for cell in table.columns[index].cells:
            _set_cell_width(cell, width_cm)


def _set_no_wrap(cell) -> None:
    properties = cell._tc.get_or_add_tcPr()
    no_wrap = properties.find(qn("w:noWrap"))
    if no_wrap is None:
        no_wrap = OxmlElement("w:noWrap")
        properties.append(no_wrap)


def _format_technical_cell(cell, size: float = 9.0, no_wrap: bool = True) -> None:
    if no_wrap:
        _set_no_wrap(cell)
    for paragraph in cell.paragraphs:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.0
        for run in paragraph.runs:
            run.font.name = "Times New Roman"
            run.font.size = Pt(size)
            run_properties = run._element.get_or_add_rPr()
            fonts = run_properties.find(qn("w:rFonts"))
            if fonts is None:
                fonts = OxmlElement("w:rFonts")
                run_properties.append(fonts)
            fonts.set(qn("w:ascii"), "Times New Roman")
            fonts.set(qn("w:hAnsi"), "Times New Roman")


def _replace_cell_lines(cell, lines: list[str], size: float = 9.0) -> None:
    paragraph = cell.paragraphs[0]
    paragraph.clear()
    for index, line in enumerate(lines):
        if index:
            paragraph.add_run().add_break()
        paragraph.add_run(line)
    for extra in cell.paragraphs[1:]:
        extra._element.getparent().remove(extra._element)
    _format_technical_cell(cell, size=size, no_wrap=True)


def _fix_module_table(document: Document) -> None:
    table = _find_table(document, "WindowForecast", "ValuedCandidate[]", "backend/policies/guard")
    _set_fixed_widths(table, [1.8, 2.8, 2.6, 3.0, 4.8])
    targets = {"WindowForecast", "ValuedCandidate[]", "OPTIMAL 标签"}
    for row in table.rows[1:]:
        for cell in row.cells:
            if cell.text.strip() in targets:
                _format_technical_cell(cell, size=8.8)


def _fix_feature_table(document: Document) -> None:
    table = _find_table(document, "sim_time_s", "priority_weight", "next_window_start_delta_s")
    _set_fixed_widths(table, [2.1, 4.7, 8.2])
    for row in table.rows[1:]:
        cell = row.cells[1]
        items = [item.strip() for item in cell.text.replace("\n", " ").split(",") if item.strip()]
        if items:
            _replace_cell_lines(
                cell,
                [item + ("," if index < len(items) - 1 else "") for index, item in enumerate(items)],
                size=8.8,
            )


def _fix_fallback_table(document: Document) -> None:
    table = _find_table(document, "MODEL_UNAVAILABLE", "MODEL_TIMEOUT", "NO_VALID_CANDIDATE")
    _set_fixed_widths(table, [3.1, 2.3, 5.0, 4.6])
    replacements = {
        "422 MODEL_UNAVAILABLE": ["422", "MODEL_UNAVAILABLE"],
        "MODEL_FORMAT错误": ["MODEL_FORMAT", "错误"],
        "MODEL_NONFINITE→EDF": ["MODEL_NONFINITE", "→ EDF"],
        "MODEL_TIMEOUT→EDF": ["MODEL_TIMEOUT", "→ EDF"],
        "INVALID_SCORE/NO_VALID_CANDIDATE→EDF": [
            "INVALID_SCORE /",
            "NO_VALID_CANDIDATE",
            "→ EDF",
        ],
    }
    for row in table.rows[1:]:
        behavior = row.cells[2]
        compact = behavior.text.replace("\n", "").replace(" ", "")
        for original, lines in replacements.items():
            if compact == original.replace(" ", ""):
                _replace_cell_lines(behavior, lines, size=8.4)
                break


def _fix_appendix_tables(document: Document) -> None:
    observation = _find_table(document, "telemetry_candidates", "forecast_windows", "sim_time_s")
    _set_fixed_widths(observation, [3.8, 2.5, 8.7])
    for row in observation.rows[1:]:
        _format_technical_cell(row.cells[0], size=9.0)

    protocol = _find_table(document, "trajectories_per_cell", "formal_v2 seed", "channel_step_s")
    _set_fixed_widths(protocol, [3.7, 3.7, 4.0, 3.6])
    for row in protocol.rows[1:]:
        _format_technical_cell(row.cells[0], size=8.8)
        _format_technical_cell(row.cells[2], size=8.8)


def _fix_equation_six(document: Document) -> None:
    matches = []
    for paragraph in document.paragraphs:
        text = "".join(paragraph._p.itertext())
        if "Csend" in text and "Tslot" in text:
            matches.append(paragraph)
    if len(matches) != 1:
        raise ValueError(f"expected one equation (6), found {len(matches)}")
    paragraph = matches[0]
    properties = paragraph._p.get_or_add_pPr()
    indentation = properties.find(qn("w:ind"))
    if indentation is not None:
        indentation.attrib.pop(qn("w:firstLine"), None)
        indentation.attrib.pop(qn("w:firstLineChars"), None)

    for run_properties in paragraph._p.xpath(".//m:oMath//w:rPr"):
        for tag in ("w:sz", "w:szCs"):
            size = run_properties.find(qn(tag))
            if size is None:
                size = OxmlElement(tag)
                run_properties.append(size)
            size.set(qn("w:val"), "21")


def fix_layout(source: Path, output: Path) -> None:
    if source.resolve() == output.resolve():
        raise ValueError("output must not overwrite the signed V5 source")
    if not source.is_file():
        raise FileNotFoundError(source)
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, output)
    document = Document(output)
    _fix_module_table(document)
    _fix_feature_table(document)
    _fix_fallback_table(document)
    _fix_appendix_tables(document)
    _fix_equation_six(document)
    document.save(output)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    fix_layout(args.input, args.output)
    print(f"output={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
