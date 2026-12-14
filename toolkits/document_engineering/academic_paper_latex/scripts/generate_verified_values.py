from __future__ import annotations

import argparse
import csv
from pathlib import Path


def command_name(raw: str) -> str:
    cleaned = "".join(ch for ch in raw if ch.isalnum())
    if not cleaned or not cleaned[0].isalpha():
        raise ValueError(f"Invalid LaTeX macro name: {raw!r}")
    return cleaned


def generate(registry: Path, output: Path) -> int:
    lines = ["% AUTO-GENERATED from verified RESULTS_REGISTRY rows. DO NOT EDIT."]
    count = 0
    with registry.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row.get("status") != "verified":
                continue
            macro = command_name(row.get("latex_macro", ""))
            value = row.get("value", "")
            unit = row.get("unit", "")
            rendered = value if not unit else f"{value}\\,{unit}"
            lines.append(f"\\newcommand{{\\{macro}}}{{{rendered}}}")
            count += 1
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return count


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    count = generate(args.registry, args.output)
    print(f"GENERATED={count} OUTPUT={args.output}")


if __name__ == "__main__":
    main()
