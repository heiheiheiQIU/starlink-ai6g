from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


BLOCKERS = (
    "TEAM_DECISION",
    "EVIDENCE_NEEDED",
    "NUMBER_UNVERIFIED",
    "CITATION_UNVERIFIED",
    "ASSUMPTION_JUSTIFY",
    "LIMITATION_REVIEW",
)


def scan(root: Path) -> list[tuple[Path, str]]:
    findings: list[tuple[Path, str]] = []
    for path in sorted(root.rglob("*.tex")):
        text = path.read_text(encoding="utf-8")
        for marker in BLOCKERS:
            if marker in text:
                findings.append((path, marker))
        if re.search(r"[A-Za-z]:\\Users\\[^\\]+", text):
            findings.append((path, "ABSOLUTE_USER_PATH"))
        if re.search(r"sk-[A-Za-z0-9_-]{12,}", text):
            findings.append((path, "POSSIBLE_API_KEY"))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--paper-root", type=Path, required=True)
    parser.add_argument("--mode", choices=("draft", "release"), required=True)
    args = parser.parse_args()
    findings = scan(args.paper_root)
    for path, marker in findings:
        print(f"{marker}: {path}")
    if args.mode == "release" and findings:
        return 1
    print(f"QUALITY_GATE mode={args.mode} findings={len(findings)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
