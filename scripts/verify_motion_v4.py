#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image


def verify(frame_dir: Path) -> dict[str, float | int | str]:
    paths = sorted(frame_dir.glob("frame-*.png"))
    if len(paths) != 16:
        raise SystemExit(f"{frame_dir}: expected 16 frames, got {len(paths)}")
    centroids: list[tuple[float, float]] = []
    hashes: set[str] = set()
    areas: list[int] = []
    alpha_frames: list[np.ndarray] = []
    for path in paths:
        image = Image.open(path).convert("RGBA")
        if image.size != (628, 628):
            raise SystemExit(f"{path}: expected 628x628, got {image.size}")
        alpha = np.asarray(image.getchannel("A"), dtype=np.uint8)
        mask = alpha > 8
        y, x = np.nonzero(mask)
        if len(x) < 75_000:
            raise SystemExit(f"{path}: foreground too small or blank ({len(x)} pixels)")
        if x.min() < 8 or y.min() < 8 or x.max() > 619 or y.max() > 619:
            raise SystemExit(f"{path}: character touches crop safety margin")
        centroids.append((float(x.mean()), float(y.mean())))
        areas.append(int(len(x)))
        hashes.add(hashlib.sha256(alpha.tobytes()).hexdigest())
        alpha_frames.append(alpha)
    if len(hashes) < 8:
        raise SystemExit(f"{frame_dir}: insufficient distinct poses ({len(hashes)})")
    jumps = [np.hypot(centroids[i][0] - centroids[i - 1][0], centroids[i][1] - centroids[i - 1][1]) for i in range(1, 16)]
    differences = [float(np.mean(np.abs(alpha_frames[i].astype(np.int16) - alpha_frames[i - 1].astype(np.int16)))) for i in range(1, 16)]
    if max(jumps) > 85:
        raise SystemExit(f"{frame_dir}: centroid discontinuity {max(jumps):.2f}px")
    if max(differences) > 80:
        raise SystemExit(f"{frame_dir}: alpha discontinuity {max(differences):.2f}")
    return {
        "asset": frame_dir.name.removesuffix("-frames"),
        "frames": len(paths),
        "distinct_poses": len(hashes),
        "min_foreground_pixels": min(areas),
        "max_centroid_jump_px": round(float(max(jumps)), 3),
        "max_alpha_difference": round(max(differences), 3),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("frame_dirs", nargs="+", type=Path)
    args = parser.parse_args()
    for frame_dir in args.frame_dirs:
        print(verify(frame_dir))


if __name__ == "__main__":
    main()
