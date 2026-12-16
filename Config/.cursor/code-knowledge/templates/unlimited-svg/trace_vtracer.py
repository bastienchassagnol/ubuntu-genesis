#!/usr/bin/env python3
"""Classical colour trace to SVG via PyPI vtracer (CPU, per-repo .venv-svg-trace)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from xml.etree import ElementTree

import vtracer


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path, help="Input PNG or JPG")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("output.svg"),
        help="Output SVG path",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    image_path = args.image.resolve()
    if not image_path.is_file():
        print(f"error: not a file: {image_path}", file=sys.stderr)
        return 1

    out_svg = args.output.resolve()
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    vtracer.convert_file(str(image_path), str(out_svg))
    ElementTree.parse(out_svg)
    method_file = out_svg.parent / "method.txt"
    method_file.write_text("vtracer\n", encoding="utf-8")
    print(out_svg)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())