#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np


ROOT = Path("assets/audio/v4")


def probe(path: Path) -> dict:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_name,sample_rate,channels", "-of", "json", str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


def pcm(path: Path) -> np.ndarray:
    result = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "48000", "-f", "s16le", "-"],
        check=True,
        capture_output=True,
    )
    return np.frombuffer(result.stdout, dtype="<i2").astype(np.float32) / 32768.0


def main() -> None:
    manifest = json.loads((ROOT / "manifest.json").read_text())
    seen = set()
    for asset in manifest["assets"]:
        path = ROOT / asset["file"]
        if asset["file"] in seen or not path.is_file() or asset["license"] != "CC0" or not asset["source_url"].startswith("https://freesound.org/"):
            raise SystemExit(f"provenance QA failed: {asset['file']}")
        seen.add(asset["file"])
        metadata = probe(path)
        stream = metadata["streams"][0]
        duration = float(metadata["format"]["duration"])
        if stream["codec_name"] != "mp3" or int(stream["sample_rate"]) < 44100 or int(stream["channels"]) not in (1, 2) or duration <= 0:
            raise SystemExit(f"container QA failed: {asset['file']}")
        samples = pcm(path)
        peak = float(np.max(np.abs(samples)))
        rms = float(np.sqrt(np.mean(samples * samples)))
        if peak >= 0.999 or rms <= 0.0005 or not np.isfinite(samples).all():
            raise SystemExit(f"signal QA failed: {asset['file']} peak={peak:.4f} rms={rms:.6f}")
        mixed_peak = peak * (0.18 if asset["role"] == "music" else 0.55)
        if mixed_peak >= 0.95:
            raise SystemExit(f"mix QA failed: {asset['file']} mixed_peak={mixed_peak:.4f}")
        print({
            "asset": asset["file"],
            "provenance_qa": "pass",
            "container_signal_qa": "pass",
            "mix_profile_qa": "pass",
            "duration_seconds": round(duration, 3),
            "source_peak": round(peak, 4),
            "source_rms": round(rms, 5),
        })


if __name__ == "__main__":
    main()
