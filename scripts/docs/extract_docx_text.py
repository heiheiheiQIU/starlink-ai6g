"""Extract paragraph and table text from a DOCX for deterministic audits."""

from __future__ import annotations

import argparse
from pathlib import Path

from docx import Document


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    document = Document(args.input)
    lines: list[str] = []
    for index, paragraph in enumerate(document.paragraphs):
        lines.append(f"P{index:04d}\t{paragraph.style.name}\t{paragraph.text}")
    for table_index, table in enumerate(document.tables):
        lines.append(f"\n===== TABLE {table_index + 1} =====")
        for row_index, row in enumerate(table.rows):
            cells = [cell.text.replace("\n", " / ") for cell in row.cells]
            lines.append(f"R{row_index:03d}\t" + "\t".join(cells))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(lines), encoding="utf-8")
    print(f"paragraphs={len(document.paragraphs)}")
    print(f"tables={len(document.tables)}")
    print(f"output={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
