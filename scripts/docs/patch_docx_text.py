"""Apply an exact, count-checked text replacement inside a DOCX package.

This intentionally patches only OOXML text payloads so unsupported Word
objects, embedded figures, styles, and pagination settings remain untouched.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("old")
    parser.add_argument("new")
    parser.add_argument("--expected-count", type=int, default=1)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    old = args.old.encode("utf-8")
    new = args.new.encode("utf-8")

    with ZipFile(args.input, "r") as source:
        entries = [(info, source.read(info.filename)) for info in source.infolist()]

    count = sum(payload.count(old) for _, payload in entries)
    if count != args.expected_count:
        raise SystemExit(
            f"replacement count mismatch: expected {args.expected_count}, found {count}"
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.output, "w", compression=ZIP_DEFLATED) as target:
        for info, payload in entries:
            target.writestr(info, payload.replace(old, new))

    with ZipFile(args.output, "r") as result:
        payloads = [result.read(name) for name in result.namelist()]
    if sum(payload.count(old) for payload in payloads) != 0:
        raise SystemExit("old text remains in output")
    if sum(payload.count(new) for payload in payloads) < args.expected_count:
        raise SystemExit("new text was not written")

    print(f"patched={count}")
    print(f"output={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
