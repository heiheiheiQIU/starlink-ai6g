"""Create compact contact sheets from rendered page PNG files."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("page_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--pages-per-sheet", type=int, default=8)
    args = parser.parse_args()

    pages = sorted(args.page_dir.glob("page-*.png"))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    columns = 4
    rows = (args.pages_per_sheet + columns - 1) // columns
    cell_width, cell_height = 320, 460

    for batch in range((len(pages) + args.pages_per_sheet - 1) // args.pages_per_sheet):
        canvas = Image.new(
            "RGB", (columns * cell_width, rows * cell_height), "#d9d9d9"
        )
        draw = ImageDraw.Draw(canvas)
        subset = pages[
            batch * args.pages_per_sheet : (batch + 1) * args.pages_per_sheet
        ]
        for index, page in enumerate(subset):
            image = Image.open(page).convert("RGB")
            image.thumbnail((300, 424))
            column, row = index % columns, index // columns
            x = column * cell_width + (cell_width - image.width) // 2
            y = row * cell_height + 24
            canvas.paste(image, (x, y))
            draw.text(
                (column * cell_width + 8, row * cell_height + 4),
                page.stem,
                fill="black",
            )
        canvas.save(args.output_dir / f"sheet-{batch + 1}.png")

    print(f"pages={len(pages)}")
    print(f"sheets={len(list(args.output_dir.glob('sheet-*.png')))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
