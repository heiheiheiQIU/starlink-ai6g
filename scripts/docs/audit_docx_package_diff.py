"""Report which internal OOXML parts differ between two DOCX files."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
from zipfile import ZipFile


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()

    with ZipFile(args.before) as before_zip, ZipFile(args.after) as after_zip:
        before_names = set(before_zip.namelist())
        after_names = set(after_zip.namelist())
        changed = [
            name
            for name in sorted(before_names & after_names)
            if digest(before_zip.read(name)) != digest(after_zip.read(name))
        ]
        print(f"before_entries={len(before_names)}")
        print(f"after_entries={len(after_names)}")
        print(f"added={sorted(after_names - before_names)}")
        print(f"removed={sorted(before_names - after_names)}")
        print(f"changed={changed}")

        before_xml = before_zip.read("word/document.xml").decode("utf-8")
        after_xml = after_zip.read("word/document.xml").decode("utf-8")
        checks = {
            "before_22026": before_xml.count("22026"),
            "after_22026": after_xml.count("22026"),
            "before_date_2026": before_xml.count(">2026<"),
            "after_date_2026": after_xml.count(">2026<"),
            "before_month_111": before_xml.count("<w:t>111</w:t>"),
            "after_month_111": after_xml.count("<w:t>111</w:t>"),
            "before_month_11": before_xml.count("<w:t>11</w:t>"),
            "after_month_11": after_xml.count("<w:t>11</w:t>"),
        }
        for name, value in checks.items():
            print(f"{name}={value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
