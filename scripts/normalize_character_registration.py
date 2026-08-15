#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("frames", nargs="+", type=Path)
    parser.add_argument("--max-width", type=int, default=540)
    parser.add_argument("--max-height", type=int, default=520)
    parser.add_argument("--bottom", type=int, default=586)
    args = parser.parse_args()
    for path in args.frames:
        image = Image.open(path).convert("RGBA")
        alpha = np.asarray(image.getchannel("A"), dtype=np.uint8)
        y, x = np.nonzero(alpha > 8)
        if len(x) < 1:
            raise SystemExit(f"{path}: blank frame")
        crop = image.crop((int(x.min()), int(y.min()), int(x.max()) + 1, int(y.max()) + 1))
        scale = min(args.max_width / crop.width, args.max_height / crop.height)
        target = (max(1, round(crop.width * scale)), max(1, round(crop.height * scale)))
        resized = crop.resize(target, Image.Resampling.LANCZOS)
        left = (628 - target[0]) // 2
        top = args.bottom - target[1]
        if left < 20 or top < 20 or left + target[0] > 608 or top + target[1] > 608:
            raise SystemExit(f"{path}: normalized bounds exceed safety area")
        canvas = Image.new("RGBA", (628, 628), (0, 0, 0, 0))
        canvas.alpha_composite(resized, (left, top))
        temporary = path.with_suffix(path.suffix + ".tmp")
        canvas.save(temporary, format="PNG", optimize=True)
        temporary.replace(path)


if __name__ == "__main__":
    main()
