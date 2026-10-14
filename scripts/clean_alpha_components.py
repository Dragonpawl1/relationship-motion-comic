#!/usr/bin/env python3
"""Remove tiny disconnected alpha islands without altering character pixels."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


def clean_array(rgba: np.ndarray, minimum_area: int) -> np.ndarray:
    labels, count = ndimage.label(rgba[:, :, 3] > 0)

    if count == 0:
        raise ValueError("no opaque pixels found")

    areas = np.bincount(labels.ravel())
    keep = areas >= minimum_area
    keep[0] = False
    rgba[:, :, 3] = np.where(keep[labels], rgba[:, :, 3], 0).astype(np.uint8)
    return rgba


def clean(path: Path, minimum_area: int, resize: int | None) -> None:
    image = Image.open(path).convert("RGBA")
    rgba = clean_array(np.array(image), minimum_area)
    image = Image.fromarray(rgba, "RGBA")

    if resize is not None:
        scale = resize / image.width
        image = image.resize((resize, resize), Image.Resampling.LANCZOS)
        rgba = clean_array(
            np.array(image),
            max(1, round(minimum_area * scale * scale)),
        )
        image = Image.fromarray(rgba, "RGBA")

    temporary = path.with_name(f".{path.name}.tmp.png")
    image.save(temporary)
    os.replace(temporary, path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--minimum-area", type=int, default=120)
    parser.add_argument("--resize", type=int)
    args = parser.parse_args()

    for path in args.paths:
        clean(path, args.minimum_area, args.resize)


if __name__ == "__main__":
    main()
