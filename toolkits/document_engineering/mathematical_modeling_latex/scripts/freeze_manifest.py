from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from pathlib import Path


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def create(root: Path, manifest: Path) -> int:
    rows = []
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        rows.append((path.relative_to(root).as_posix(), path.stat().st_size, digest(path)))
    manifest.parent.mkdir(parents=True, exist_ok=True)
    with manifest.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("relative_path", "size_bytes", "sha256"))
        writer.writerows(rows)
    print(f"CREATED={len(rows)} MANIFEST={manifest}")
    return 0


def verify(root: Path, manifest: Path) -> int:
    with manifest.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    failures = []
    for row in rows:
        path = root / row["relative_path"]
        if not path.is_file() or path.stat().st_size != int(row["size_bytes"]) or digest(path) != row["sha256"]:
            failures.append(row["relative_path"])
    print(f"VERIFIED={len(rows) - len(failures)} FAILURES={len(failures)}")
    for failure in failures:
        print(f"FAILED: {failure}")
    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("create", "verify"))
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    return create(args.root, args.manifest) if args.action == "create" else verify(args.root, args.manifest)


if __name__ == "__main__":
    sys.exit(main())
