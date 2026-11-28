"""Extract page-delimited text from a PDF with pdfplumber."""

from __future__ import annotations

import argparse
from pathlib import Path

import pdfplumber


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    pages: list[str] = []
    with pdfplumber.open(args.input) as pdf:
        for index, page in enumerate(pdf.pages, start=1):
            pages.append(f"\n===== PAGE {index} =====\n")
            pages.append(page.extract_text(layout=True) or "")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(pages), encoding="utf-8")
    print(f"pages={len(pages) // 2}")
    print(f"output={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
