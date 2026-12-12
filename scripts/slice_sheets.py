#!/usr/bin/env python3
"""
Master Sheet Auto-Slicer for HappyWan Reference Chips.

Reads a project's `master_sheets.json`, slices each grid Master Sheet into
individual Reference Chip PNGs (trimming grid border margins), and optionally
generates labeled placeholder sheets for pipeline dry-run verification.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw


def generate_placeholder_sheet(sheet: dict, out_path: Path) -> None:
    cols = sheet["grid"]["cols"]
    rows = sheet["grid"]["rows"]
    cell_w, cell_h = 640, 640
    img = Image.new("RGB", (cols * cell_w, rows * cell_h), (28, 32, 38))
    draw = ImageDraw.Draw(img)

    palette = {
        "character": (60, 72, 92),
        "environment": (35, 58, 72),
        "object": (86, 44, 52),
    }
    fill = palette.get(sheet["category"], (50, 50, 50))

    for idx, chip_name in enumerate(sheet["chips"]):
        r = idx // cols
        c = idx % cols
        x0, y0 = c * cell_w + 16, r * cell_h + 16
        x1, y1 = (c + 1) * cell_w - 16, (r + 1) * cell_h - 16
        draw.rectangle([x0, y0, x1, y1], fill=fill, outline=(180, 195, 210), width=4)
        draw.text((x0 + 28, y0 + 28), f"PLACEHOLDER: {chip_name}", fill=(240, 244, 248))
        draw.text((x0 + 28, y0 + 56), f"category={sheet['category']}", fill=(165, 220, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)


def slice_sheet(sheet: dict, src_path: Path, chips_root: Path) -> list[Path]:
    img = Image.open(src_path)
    w, h = img.size
    cols = sheet["grid"]["cols"]
    rows = sheet["grid"]["rows"]
    margin = float(sheet["grid"].get("margin_ratio", 0.02))

    cell_w = w / cols
    cell_h = h / rows
    mx = cell_w * margin
    my = cell_h * margin

    out_dir = chips_root / sheet["category"]
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    for idx, chip_name in enumerate(sheet["chips"]):
        r = idx // cols
        c = idx % cols
        left = int(round(c * cell_w + mx))
        top = int(round(r * cell_h + my))
        right = int(round((c + 1) * cell_w - mx))
        bottom = int(round((r + 1) * cell_h - my))

        crop = img.crop((left, top, right, bottom))
        out_file = out_dir / f"{chip_name}.png"
        crop.save(out_file)
        written.append(out_file)

    return written


def main() -> int:
    parser = argparse.ArgumentParser(description="Slice Master Sheets into HappyWan Reference Chips.")
    parser.add_argument("--project-dir", required=True, help="Path to project directory (contains master_sheets.json)")
    parser.add_argument(
        "--generate-placeholders",
        action="store_true",
        help="Generate synthetic placeholder Master Sheets when real sheets do not exist yet.",
    )
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    spec_path = project_dir / "master_sheets.json"
    if not spec_path.exists():
        print(f"ERROR: {spec_path} not found", file=sys.stderr)
        return 1

    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    sheets_dir = project_dir / "assets" / "master_sheets"
    chips_dir = project_dir / "assets" / "chips"

    total_written = 0
    for sheet in spec["sheets"]:
        src_path = sheets_dir / sheet["file"]
        if not src_path.exists():
            if args.generate_placeholders:
                generate_placeholder_sheet(sheet, src_path)
                print(f"[placeholder] created {src_path.name}")
            else:
                print(f"[skip] missing master sheet: {src_path}")
                continue

        written = slice_sheet(sheet, src_path, chips_dir)
        total_written += len(written)
        print(f"[sliced] {sheet['id']} ({sheet['category']}) -> {len(written)} chips")

    print(f"\nDONE: {total_written} Reference Chips written to {chips_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

