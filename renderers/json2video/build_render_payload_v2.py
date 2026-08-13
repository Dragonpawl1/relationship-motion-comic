#!/usr/bin/env python3
"""Build the production Moki & Luma JSON2Video payload with real motion clips and Foley.

This v2 production wrapper intentionally keeps the proven WP08 v1 builder intact.
It first validates/builds the wrapped v1 render input, then applies the binding
continuous_motion_foley_v2 production gate:

- every story scene receives one approved muted motion clip containing character motion
- flattened primary/alternate scene images are replaced by that clip
- approved scene-local Foley is inserted at explicit action-synchronous timestamps
- every non-silent Foley asset must carry three complete QA passes
- background music remains a low-volume bed so Foley is intelligible

No network calls are made by this module.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parents[2]
V1_BUILDER_PATH = REPO_ROOT / "renderers" / "json2video" / "build_render_payload.py"
PRODUCTION_CONTRACT = "continuous_motion_foley_v2"
CONTRACT_VERSION = "2.0"
MAX_MUSIC_VOLUME = 0.20
RENDERABLE_SFX_KEYS = {
    "kiss_soft_single",
    "kiss_soft_multiple",
    "hug_clothing_rustle",
    "door_close_interior",
    "door_open_interior",
    "footsteps_indoor_soft",
    "fabric_small_rustle",
    "sit_sofa_soft",
    "bed_blanket_move",
    "phone_pickup",
    "keys_jingle_light",
}


class ProductionRenderError(ValueError):
    """Raised when a production v2 motion/Foley gate fails."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ProductionRenderError(message)


def _is_https_url(value: Any) -> bool:
    if not isinstance(value, str) or not value.startswith("https://"):
        return False
    return bool(urlparse(value).netloc)


def _load_v1_builder() -> Any:
    spec = importlib.util.spec_from_file_location("moki_luma_wp08_builder", V1_BUILDER_PATH)
    _require(spec is not None and spec.loader is not None, "V1_BUILDER_LOAD_FAILED")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _validate_qa_passes(event: dict[str, Any]) -> None:
    passes = event.get("qa_passes")
    _require(isinstance(passes, list) and len(passes) == 3, f"{event.get('event_id')}: SFX_QA_THREE_PASSES_REQUIRED")
    required_true = (
        "semantic_match",
        "realism",
        "timing",
        "clean_audio",
        "mix_compatible",
    )
    for expected_number, qa_pass in enumerate(passes, start=1):
        _require(isinstance(qa_pass, dict), f"{event.get('event_id')}: SFX_QA_PASS_INVALID")
        _require(qa_pass.get("pass_number") == expected_number, f"{event.get('event_id')}: SFX_QA_PASS_ORDER_INVALID")
        _require(qa_pass.get("result") == "pass", f"{event.get('event_id')}: SFX_QA_FAILED")
        for criterion in required_true:
            _require(qa_pass.get(criterion) is True, f"{event.get('event_id')}: SFX_QA_{criterion.upper()}_FAILED")


def _index_motion_assets(production: dict[str, Any], story: dict[str, Any]) -> dict[str, dict[str, Any]]:
    assets = production.get("motion_assets")
    _require(isinstance(assets, list), "MOTION_ASSETS_ARRAY_MISSING")
    expected_scene_ids = [scene["scene_id"] for scene in story["scenes"]]
    _require(len(assets) == len(expected_scene_ids), "MOTION_ASSET_COUNT_MISMATCH")

    indexed: dict[str, dict[str, Any]] = {}
    for asset in assets:
        _require(isinstance(asset, dict), "MOTION_ASSET_INVALID")
        scene_id = asset.get("scene_id")
        _require(scene_id in expected_scene_ids, "MOTION_ASSET_SCENE_INVALID")
        _require(scene_id not in indexed, "DUPLICATE_MOTION_ASSET_MAPPING")
        _require(asset.get("asset_status") == "approved", f"{scene_id}: MOTION_ASSET_NOT_APPROVED")
        _require(asset.get("storage_bucket") == "assets-public", f"{scene_id}: MOTION_ASSET_BUCKET_INVALID")
        _require(_is_https_url(asset.get("url")), f"{scene_id}: MOTION_ASSET_URL_INVALID")
        _require(asset.get("contains_character_motion") is True, f"{scene_id}: CHARACTER_MOTION_MISSING")
        _require(asset.get("muted") is True, f"{scene_id}: MOTION_CLIP_MUST_BE_MUTED")
        _require(asset.get("qa_status") == "passed", f"{scene_id}: MOTION_ASSET_QA_NOT_PASSED")
        indexed[scene_id] = asset

    _require(set(indexed) == set(expected_scene_ids), "MOTION_ASSET_MAPPING_INCOMPLETE")
    return indexed


def _index_sound_effects(production: dict[str, Any], story: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    events = production.get("sound_effects")
    _require(isinstance(events, list), "SOUND_EFFECTS_ARRAY_MISSING")
    scene_duration = {scene["scene_id"]: float(scene["duration_seconds"]) for scene in story["scenes"]}
    indexed = {scene_id: [] for scene_id in scene_duration}
    event_ids: set[str] = set()

    for event in events:
        _require(isinstance(event, dict), "SFX_EVENT_INVALID")
        event_id = event.get("event_id")
        _require(isinstance(event_id, str) and event_id.strip(), "SFX_EVENT_ID_MISSING")
        _require(event_id not in event_ids, "DUPLICATE_SFX_EVENT_ID")
        event_ids.add(event_id)

        scene_id = event.get("scene_id")
        _require(scene_id in scene_duration, f"{event_id}: SFX_SCENE_INVALID")
        _require(event.get("sfx_key") in RENDERABLE_SFX_KEYS, f"{event_id}: SFX_KEY_INVALID_OR_CANONICALLY_SILENT")
        _require(event.get("asset_status") == "approved", f"{event_id}: SFX_ASSET_NOT_APPROVED")
        _require(event.get("storage_bucket") == "audio-public", f"{event_id}: SFX_BUCKET_INVALID")
        _require(_is_https_url(event.get("url")), f"{event_id}: SFX_URL_INVALID")

        start = event.get("start_seconds")
        duration = event.get("duration_seconds")
        volume = event.get("volume")
        _require(isinstance(start, (int, float)) and 0 <= float(start) < scene_duration[scene_id], f"{event_id}: SFX_START_INVALID")
        _require(isinstance(duration, (int, float)) and 0 < float(duration) <= 8, f"{event_id}: SFX_DURATION_INVALID")
        _require(float(start) + float(duration) <= scene_duration[scene_id] + 0.001, f"{event_id}: SFX_EXCEEDS_SCENE")
        _require(isinstance(volume, (int, float)) and 0 <= float(volume) <= 1, f"{event_id}: SFX_VOLUME_INVALID")
        _validate_qa_passes(event)
        indexed[scene_id].append(event)

    for scene_events in indexed.values():
        scene_events.sort(key=lambda item: (float(item["start_seconds"]), item["event_id"]))
    return indexed


def _motion_video_element(scene_id: str, asset: dict[str, Any], is_final_scene: bool) -> dict[str, Any]:
    element: dict[str, Any] = {
        "id": f"{scene_id}_continuous_motion",
        "type": "video",
        "src": asset["url"],
        "duration": -2,
        "resize": "cover",
        "muted": True,
        "cache": True,
        "z-index": 0,
        "comment": f"Approved continuous character-motion asset {asset['asset_id']}; source audio muted for deterministic Foley mix.",
    }
    if is_final_scene:
        element["fade-out"] = 0.45
    return element


def _sfx_audio_element(event: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": f"sfx_{event['event_id']}",
        "type": "audio",
        "src": event["url"],
        "start": round(float(event["start_seconds"]), 3),
        "duration": round(float(event["duration_seconds"]), 3),
        "volume": float(event["volume"]),
        "fade-in": 0.015,
        "fade-out": 0.025,
        "cache": True,
        "comment": f"Canonical Foley {event['sfx_key']} using approved asset {event['asset_id']} after 3/3 QA passes.",
    }


def build_production_movie(production: dict[str, Any]) -> dict[str, Any]:
    """Validate a production v2 wrapper and return an API-ready JSON2Video movie."""
    _require(production.get("contract_version") == CONTRACT_VERSION, "PRODUCTION_CONTRACT_VERSION_INVALID")
    _require(production.get("production_contract") == PRODUCTION_CONTRACT, "PRODUCTION_CONTRACT_INVALID")
    render_input = production.get("render_input")
    _require(isinstance(render_input, dict), "RENDER_INPUT_MISSING")

    audio = render_input.get("background_audio") or {}
    if audio.get("enabled"):
        _require(float(audio.get("volume", 99)) <= MAX_MUSIC_VOLUME, "MUSIC_BED_TOO_LOUD_FOR_FOLEY")

    v1_builder = _load_v1_builder()
    movie = v1_builder.build_movie_payload(render_input)
    story = render_input["story"]
    motion_index = _index_motion_assets(production, story)
    sfx_index = _index_sound_effects(production, story)

    for index, rendered_scene in enumerate(movie["scenes"]):
        scene_id = rendered_scene["id"]
        # Remove flattened scene-image animation. The approved motion clip is the visual source.
        retained = [element for element in rendered_scene["elements"] if element.get("type") != "image"]
        rendered_scene["elements"] = [
            _motion_video_element(scene_id, motion_index[scene_id], index == len(movie["scenes"]) - 1),
            *retained,
            *[_sfx_audio_element(event) for event in sfx_index[scene_id]],
        ]
        rendered_scene["comment"] += "; continuous_motion_foley_v2 enforced"

    client_data = movie.setdefault("client-data", {})
    client_data["production_contract"] = PRODUCTION_CONTRACT
    client_data["production_contract_version"] = CONTRACT_VERSION
    client_data["continuous_motion_scene_count"] = len(motion_index)
    client_data["foley_event_count"] = sum(len(events) for events in sfx_index.values())
    client_data["foley_qa_required_passes"] = 3
    return movie


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Production v2 wrapper JSON")
    parser.add_argument("--output", type=Path, help="Destination for API-ready movie JSON")
    parser.add_argument("--compact", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    try:
        production = json.loads(args.input.read_text(encoding="utf-8"))
        movie = build_production_movie(production)
    except (OSError, json.JSONDecodeError, ProductionRenderError, ValueError) as exc:
        print(f"PRODUCTION_RENDER_ERROR: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # v1 RenderContractError is intentionally normalized at the CLI boundary.
        print(f"PRODUCTION_RENDER_ERROR: {exc}", file=sys.stderr)
        return 1

    output = json.dumps(movie, ensure_ascii=False, indent=None if args.compact else 2)
    output += "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
