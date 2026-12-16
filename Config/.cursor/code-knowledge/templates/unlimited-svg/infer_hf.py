#!/usr/bin/env python3
"""Raster → SVG via baidu/Unlimited-SVG (Transformers). Requires BF16 CUDA."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

import torch
from PIL import Image, ImageOps
from huggingface_hub import snapshot_download
from safetensors import safe_open
from safetensors.torch import load_file
from transformers import AutoModel, AutoTokenizer

MODEL_NAME = "baidu/Unlimited-SVG"


def flatten_alpha(image: Image.Image) -> Image.Image:
    """Composite transparent pixels onto white so they do not turn black."""
    if image.mode not in ("RGBA", "LA", "PA") and "transparency" not in image.info:
        return image.convert("RGB")
    rgba = image.convert("RGBA")
    white = Image.new("RGB", rgba.size, (255, 255, 255))
    white.paste(rgba, mask=rgba.getchannel("A"))
    return white


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path, help="Input PNG or JPG")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("output.svg"),
        help="Output SVG path (default: output.svg)",
    )
    parser.add_argument(
        "--raw-txt",
        type=Path,
        default=None,
        help="Where to write raw model text (default: beside SVG as output.txt)",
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
    if args.raw_txt is not None:
        raw_path = args.raw_txt.resolve()
    elif out_svg.name == "output.svg":
        raw_path = out_svg.parent / "output.txt"
    else:
        raw_path = out_svg.with_suffix(".txt")

    model_path = snapshot_download(MODEL_NAME)
    tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
    options: dict = {"low_cpu_mem_usage": True}
    weights = list(Path(model_path).glob("model*.safetensors"))
    if len(weights) == 1:
        with safe_open(weights[0], framework="pt", device="cpu") as shard:
            metadata = shard.metadata()
        if metadata is None:
            options = {
                "low_cpu_mem_usage": False,
                "state_dict": load_file(weights[0]),
            }

    model = AutoModel.from_pretrained(
        model_path,
        trust_remote_code=True,
        use_safetensors=True,
        torch_dtype=torch.bfloat16,
        attn_implementation="eager",
        **options,
    ).eval().cuda()
    original_generate = model.generate

    def generate(*a, **kwargs):
        kwargs.pop("temperature", None)
        kwargs.update(
            max_new_tokens=30000,
            no_repeat_ngram_size=0,
            do_sample=False,
            repetition_penalty=1,
        )
        return original_generate(*a, **kwargs)

    model.generate = generate

    with TemporaryDirectory() as directory:
        prepared = Path(directory) / "input.png"
        with Image.open(image_path) as image:
            ImageOps.pad(
                flatten_alpha(ImageOps.exif_transpose(image)),
                (2048, 2048),
                method=Image.Resampling.BICUBIC,
                color=(127, 127, 127),
            ).save(prepared)
        with torch.inference_mode():
            raw = model.infer(
                tokenizer,
                prompt="<image> SVG:",
                image_file=str(prepared),
                output_path=directory,
                base_size=2048,
                image_size=2048,
                crop_mode=False,
                eval_mode=True,
            )

    raw_path.write_text(raw, encoding="utf-8")
    match = re.search(r"<svg\b.*?</svg>", raw, re.DOTALL | re.IGNORECASE)
    if match is None:
        print(f"error: incomplete SVG; see {raw_path}", file=sys.stderr)
        return 1
    svg = match.group()
    ElementTree.fromstring(svg)
    out_svg.write_text(svg, encoding="utf-8")
    method_file = out_svg.parent / "method.txt"
    method_file.write_text("local-unlimited-svg\n", encoding="utf-8")
    print(out_svg)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())