from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path


SENSITIVE_PATTERNS = (
    r"sk-[A-Za-z0-9_-]{12,}",
    r"[A-Za-z]:\\Users\\[^\\]+",
    r"\[\[(?:TODO|TBD|PENDING|EVIDENCE_NEEDED|NUMBER_UNVERIFIED)[^\]]*\]\]",
)


def audit(path: Path) -> dict[str, object]:
    errors: list[str] = []
    with zipfile.ZipFile(path) as package:
        document = package.read("word/document.xml").decode("utf-8")
        styles = package.read("word/styles.xml").decode("utf-8")
        core = package.read("docProps/core.xml").decode("utf-8")

    heading_1_count = len(re.findall(r'w:pStyle w:val="Heading1"', document))
    heading_2_count = len(re.findall(r'w:pStyle w:val="Heading2"', document))
    table_count = document.count("<w:tbl>")
    native_equation_count = document.count("<m:oMath>")
    field_codes = re.findall(r'w:instr="([^"]+)"', document)

    if heading_1_count < 2:
        errors.append("fewer than two Heading 1 paragraphs")
    if "Heading1" not in styles or "Heading2" not in styles or "Caption" not in styles:
        errors.append("required styles missing")
    if table_count < 1:
        errors.append("no table example")
    if native_equation_count < 1:
        errors.append("no native OMML equation")
    for required in ("TOC", "SEQ Table", "SEQ Figure", "REF fig_architecture"):
        if not any(required in field for field in field_codes):
            errors.append(f"missing field: {required}")
    if "w:insideV" in document:
        errors.append("vertical table borders detected")
    for pattern in SENSITIVE_PATTERNS:
        if re.search(pattern, document + core, flags=re.IGNORECASE):
            errors.append(f"sensitive or unresolved pattern: {pattern}")

    return {
        "path": str(path),
        "passed": not errors,
        "heading_1_count": heading_1_count,
        "heading_2_count": heading_2_count,
        "table_count": table_count,
        "native_equation_count": native_equation_count,
        "field_count": len(field_codes),
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit reusable technical report DOCX structure")
    parser.add_argument("docx", type=Path)
    args = parser.parse_args()
    report = audit(args.docx)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
