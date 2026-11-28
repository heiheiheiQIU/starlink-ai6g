"""Rewrite a report PDF without embedded-file attachments.

Microsoft Word may package equation MathML as ``/EmbeddedFiles``.  The visual
page content and link annotations do not depend on those accessibility files,
but some competition upload scanners reject PDFs that contain attachments.
This script imports the pages and annotations into a fresh PDF, deliberately
leaving the document-level embedded-file name tree behind.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from pypdf import PdfReader, PdfWriter


def sanitize(source: Path, destination: Path) -> None:
    reader = PdfReader(source)
    writer = PdfWriter()
    writer.append(reader, import_outline=True)
    if reader.metadata:
        writer.add_metadata(
            {key: str(value) for key, value in reader.metadata.items() if value is not None}
        )
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("wb") as output:
        writer.write(output)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    sanitize(args.source, args.destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
