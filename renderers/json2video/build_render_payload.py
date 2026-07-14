#!/usr/bin/env python3
"""Build a deterministic JSON2Video v2 movie payload for Moki & Luma.

The builder accepts the repository's WP08 render-input contract and returns an
API-ready JSON body for POST https://api.json2video.com/v2/movies.

It performs semantic validation without external dependencies. JSON Schema
validation remains a separate required layer in WP09.
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

TEMPLATE_VERSION = "json2video_moki_luma_v1"
CANVAS_WIDTH = 1080
CANVAS_HEIGHT = 1920
BACKGROUND_COLOR = "#F7F1E8"
CANONICAL_REFERENCE_IDS = [
    "ref_moki_standard_v2",
    "ref_luma_standard_v2",
    "ref_couple_scale_v2",
]
CHARACTER_IDS = ["cat_moki_01", "fox_luma_01"]

ANCHORS: dict[str, dict[str, int]] = {
    "upper_left": {"x": 64, "y": 140, "width": 430},
    "upper_center": {"x": 180, "y": 130, "width": 720},
    "upper_right": {"x": 466, "y": 140, "width": 430},
    "middle_left": {"x": 64, "y": 610, "width": 430},
    "middle_right": {"x": 466, "y": 610, "width": 430},
}

ACCENT_COLORS = {
    "cat_moki_01": "#4C86C6",
    "fox_luma_01": "#E982A1",
}

ALTERNATE_IMAGE_MOTIONS = {
    "two_frame_reaction",
    "simple_blush_change",
    "simple_eye_close_change",
}

SUPPORTED_MOTIONS = {
    "static_hold",
    "slow_zoom",
    "slow_pan",
    "slight_shake",
    *ALTERNATE_IMAGE_MOTIONS,
    "minimal_environmental_overlay",
}


class RenderContractError(ValueError):
    """Raised when render input violates the WP08 semantic contract."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RenderContractError(message)


def _is_https_url(value: Any) -> bool:
    if not isinstance(value, str) or not value.startswith("https://"):
        return False
    parsed = urlparse(value)
    return bool(parsed.netloc)


def _word_count(value: str) -> int:
    return len([token for token in value.strip().split() if token])


def _validate_story(story: dict[str, Any]) -> None:
    _require(story.get("schema_version") == "1.0", "STORY_SCHEMA_VERSION_INVALID")
    _require(story.get("status") == "generated", "STORY_PAYLOAD_STATUS_INVALID")
    _require(story.get("language") == "en", "STORY_LANGUAGE_INVALID")
    _require(story.get("positive_ending") is True, "POSITIVE_ENDING_MISSING")
    _require(story.get("scene_count") in {3, 4, 5}, "SCENE_COUNT_INVALID")
    _require(22 <= story.get("duration_seconds", 0) <= 32, "STORY_DURATION_INVALID")

    canonical = story.get("canonical_system") or {}
    _require(canonical.get("style_id") == "plain_chubby_comic_v2", "STYLE_ID_INVALID")
    _require(canonical.get("character_ids") == CHARACTER_IDS, "CHARACTER_IDS_INVALID")
    _require(
        canonical.get("reference_ids") == CANONICAL_REFERENCE_IDS,
        "CANONICAL_REFERENCE_ORDER_INVALID",
    )
    _require(canonical.get("character_freeze") == "active", "CHARACTER_FREEZE_INACTIVE")

    production = story.get("production_constraints") or {}
    _require(production.get("width_px") == CANVAS_WIDTH, "STORY_WIDTH_INVALID")
    _require(production.get("height_px") == CANVAS_HEIGHT, "STORY_HEIGHT_INVALID")
    _require(production.get("aspect_ratio") == "9:16", "STORY_ASPECT_RATIO_INVALID")
    _require(production.get("embedded_text_forbidden") is True, "EMBEDDED_TEXT_GUARD_MISSING")

    scenes = story.get("scenes")
    _require(isinstance(scenes, list), "SCENES_ARRAY_MISSING")
    _require(len(scenes) == story["scene_count"], "SCENE_COUNT_MISMATCH")

    expected_ids = [f"scene_{index}" for index in range(1, len(scenes) + 1)]
    actual_ids = [scene.get("scene_id") for scene in scenes]
    actual_numbers = [scene.get("scene_number") for scene in scenes]
    _require(actual_ids == expected_ids, "SCENE_SEQUENCE_INVALID")
    _require(actual_numbers == list(range(1, len(scenes) + 1)), "SCENE_NUMBER_SEQUENCE_INVALID")
    _require(scenes[-1].get("function") == "resolution", "RESOLUTION_SCENE_MISSING")
    _require(
        sum(scene.get("duration_seconds", 0) for scene in scenes)
        == story["duration_seconds"],
        "DURATION_TOTAL_MISMATCH",
    )

    for scene in scenes:
        _require(
            scene.get("canonical_reference_ids") == CANONICAL_REFERENCE_IDS,
            f"{scene.get('scene_id')}: CANONICAL_REFERENCE_ORDER_INVALID",
        )
        motion = scene.get("motion") or {}
        _require(
            motion.get("type") in SUPPORTED_MOTIONS,
            f"{scene.get('scene_id')}: UNSUPPORTED_MOTION",
        )
        dialogue = scene.get("dialogue") or []
        _require(isinstance(dialogue, list) and len(dialogue) <= 2, "DIALOGUE_COUNT_INVALID")
        expected_order = list(range(1, len(dialogue) + 1))
        actual_order = [bubble.get("bubble_order") for bubble in dialogue]
        _require(actual_order == expected_order, f"{scene.get('scene_id')}: DIALOGUE_ORDER_INVALID")

        present_characters = {
            character.get("character_id")
            for character in scene.get("characters", [])
            if character.get("visual_presence") == "on_screen"
        }
        for bubble in dialogue:
            text = bubble.get("text")
            _require(isinstance(text, str) and text.strip(), "DIALOGUE_TEXT_MISSING")
            _require(_word_count(text) <= 12, "DIALOGUE_WORD_LIMIT_EXCEEDED")
            _require(bubble.get("bubble_anchor") in ANCHORS, "DIALOGUE_ANCHOR_INVALID")
            _require(
                bubble.get("speaker_character_id") in present_characters,
                "DIALOGUE_SPEAKER_NOT_ON_SCREEN",
            )


def _validate_scene_assets(story: dict[str, Any], assets: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    _require(isinstance(assets, list), "SCENE_ASSETS_ARRAY_MISSING")
    _require(len(assets) == story["scene_count"], "SCENE_ASSET_COUNT_MISMATCH")

    indexed: dict[str, dict[str, Any]] = {}
    for asset in assets:
        scene_id = asset.get("scene_id")
        _require(scene_id not in indexed, "DUPLICATE_SCENE_ASSET_MAPPING")
        _require(asset.get("asset_status") == "approved", f"{scene_id}: ASSET_NOT_APPROVED")
        _require(asset.get("storage_bucket") == "assets-public", f"{scene_id}: ASSET_BUCKET_INVALID")
        _require(_is_https_url(asset.get("primary_image_url")), f"{scene_id}: PRIMARY_IMAGE_URL_INVALID")
        for optional_key in ("alternate_image_url", "environment_overlay_url"):
            optional_url = asset.get(optional_key)
            _require(
                optional_url is None or _is_https_url(optional_url),
                f"{scene_id}: {optional_key.upper()}_INVALID",
            )
        indexed[scene_id] = asset

    expected_ids = {scene["scene_id"] for scene in story["scenes"]}
    _require(set(indexed) == expected_ids, "SCENE_ASSET_MAPPING_INCOMPLETE")
    return indexed


def _validate_render_input(render_input: dict[str, Any]) -> dict[str, dict[str, Any]]:
    _require(render_input.get("schema_version") == "1.0", "RENDER_INPUT_SCHEMA_VERSION_INVALID")
    _require(render_input.get("template_version") == TEMPLATE_VERSION, "TEMPLATE_VERSION_INVALID")
    _require(isinstance(render_input.get("render_job_id"), str), "RENDER_JOB_ID_MISSING")
    _require(isinstance(render_input.get("render_idempotency_key"), str), "RENDER_IDEMPOTENCY_KEY_MISSING")
    _require(render_input.get("render_revision", 0) >= 1, "RENDER_REVISION_INVALID")
    _require(
        render_input.get("story_record_status")
        in {"persisted", "asset_resolution_pending", "assets_ready", "render_pending"},
        "STORY_RECORD_STATUS_INVALID",
    )

    story = render_input.get("story")
    _require(isinstance(story, dict), "STORY_OBJECT_MISSING")
    _validate_story(story)

    options = render_input.get("render_options") or {}
    _require(options.get("quality") == "high", "RENDER_QUALITY_INVALID")
    _require(isinstance(options.get("cache"), bool), "RENDER_CACHE_FLAG_INVALID")
    _require(options.get("dialogue_mode") == "speech_bubbles_only", "DIALOGUE_MODE_INVALID")

    audio = render_input.get("background_audio") or {}
    _require(isinstance(audio.get("enabled"), bool), "BACKGROUND_AUDIO_ENABLED_FLAG_INVALID")
    if audio["enabled"]:
        _require(audio.get("asset_status") == "approved", "BACKGROUND_AUDIO_NOT_APPROVED")
        _require(audio.get("storage_bucket") == "audio-public", "BACKGROUND_AUDIO_BUCKET_INVALID")
        _require(_is_https_url(audio.get("url")), "BACKGROUND_AUDIO_URL_INVALID")
        _require(0 <= float(audio.get("volume", -1)) <= 0.25, "BACKGROUND_AUDIO_VOLUME_INVALID")

    webhook = render_input.get("webhook") or {}
    strategy = webhook.get("strategy")
    _require(strategy in {"none", "connection_id", "inline_endpoint"}, "WEBHOOK_STRATEGY_INVALID")
    if strategy == "connection_id":
        _require(bool(webhook.get("connection_id")), "WEBHOOK_CONNECTION_ID_MISSING")
    if strategy == "inline_endpoint":
        _require(_is_https_url(webhook.get("endpoint")), "WEBHOOK_ENDPOINT_INVALID")

    return _validate_scene_assets(story, render_input.get("scene_assets"))


def _speaker_position(scene: dict[str, Any], speaker_id: str) -> str:
    for character in scene.get("characters", []):
        if character.get("character_id") == speaker_id:
            return character.get("screen_position", "center")
    return "center"


def _tail_side(scene: dict[str, Any], speaker_id: str, anchor: str) -> str:
    position = _speaker_position(scene, speaker_id)
    if position in {"left", "split_left", "foreground"}:
        return "left"
    if position in {"right", "split_right", "background"}:
        return "right"
    if anchor.endswith("left"):
        return "left"
    if anchor.endswith("right"):
        return "right"
    return "center"


def _bubble_height(text: str, width: int) -> int:
    character_count = len(text.strip())
    if width >= 700:
        if character_count <= 42:
            return 170
        return 210
    if character_count <= 22:
        return 170
    if character_count <= 45:
        return 210
    return 245


def _bubble_font_size(text: str, width: int) -> int:
    character_count = len(text.strip())
    if width >= 700:
        return 50 if character_count <= 58 else 46
    if character_count <= 34:
        return 50
    if character_count <= 56:
        return 46
    return 42


def _bubble_html(text: str, accent: str, tail_side: str, font_size: int) -> str:
    safe_text = html.escape(text, quote=True)
    if tail_side == "left":
        tail_position = "left:58px;"
        inner_tail_position = "left:64px;"
    elif tail_side == "right":
        tail_position = "right:58px;"
        inner_tail_position = "right:64px;"
    else:
        tail_position = "left:calc(50% - 22px);"
        inner_tail_position = "left:calc(50% - 16px);"

    return (
        "<!doctype html><html><head>"
        "<meta charset='utf-8'>"
        "<style>"
        "@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@800&display=swap');"
        "html,body{margin:0;width:100%;height:100%;background:transparent;overflow:hidden;}"
        "body{display:flex;align-items:flex-start;justify-content:center;padding:0;box-sizing:border-box;}"
        ".bubble{position:relative;width:100%;height:calc(100% - 34px);box-sizing:border-box;"
        f"display:flex;align-items:center;justify-content:center;text-align:center;padding:22px 28px;"
        f"background:#FFFDF9;border:6px solid {accent};border-radius:32px;"
        "box-shadow:0 8px 22px rgba(43,38,36,0.18);"
        f"font-family:'Nunito','Arial Rounded MT Bold',Arial,sans-serif;font-size:{font_size}px;"
        "font-weight:800;line-height:1.12;color:#2B2624;overflow-wrap:anywhere;}"
        ".bubble:before{content:'';position:absolute;bottom:-30px;"
        f"{tail_position}border-left:23px solid transparent;border-right:23px solid transparent;"
        f"border-top:30px solid {accent};}}"
        ".bubble:after{content:'';position:absolute;bottom:-19px;"
        f"{inner_tail_position}border-left:17px solid transparent;border-right:17px solid transparent;"
        "border-top:22px solid #FFFDF9;}"
        "</style></head><body>"
        f"<div class='bubble'>{safe_text}</div>"
        "</body></html>"
    )


def _dialogue_timing(dialogue_count: int, scene_duration: float) -> list[tuple[float, float]]:
    if dialogue_count == 0:
        return []
    if dialogue_count == 1:
        start = 0.4
        duration = max(1.2, scene_duration - start - 0.35)
        return [(round(start, 3), round(duration, 3))]

    second_start = max(1.6, round(scene_duration * 0.5, 3))
    first_start = 0.35
    first_duration = max(1.2, second_start - first_start - 0.15)
    second_duration = max(1.2, scene_duration - second_start - 0.35)
    return [
        (round(first_start, 3), round(first_duration, 3)),
        (round(second_start, 3), round(second_duration, 3)),
    ]


def _build_dialogue_elements(scene: dict[str, Any]) -> list[dict[str, Any]]:
    dialogue = sorted(scene.get("dialogue", []), key=lambda item: item["bubble_order"])
    timing = _dialogue_timing(len(dialogue), float(scene["duration_seconds"]))
    elements: list[dict[str, Any]] = []

    for index, bubble in enumerate(dialogue):
        anchor_name = bubble["bubble_anchor"]
        anchor = ANCHORS[anchor_name]
        text = bubble["text"].strip()
        speaker_id = bubble["speaker_character_id"]
        accent = ACCENT_COLORS[speaker_id]
        height = _bubble_height(text, anchor["width"])
        font_size = _bubble_font_size(text, anchor["width"])
        start, duration = timing[index]

        elements.append(
            {
                "id": f"{scene['scene_id']}_bubble_{bubble['bubble_order']}",
                "type": "html",
                "html": _bubble_html(
                    text,
                    accent,
                    _tail_side(scene, speaker_id, anchor_name),
                    font_size,
                ),
                "position": "custom",
                "x": anchor["x"],
                "y": anchor["y"],
                "width": anchor["width"],
                "height": height,
                "start": start,
                "duration": duration,
                "fade-in": 0.15,
                "fade-out": 0.15,
                "wait": 0.4,
                "cache": True,
                "z-index": 20,
                "comment": f"Renderer-added dialogue for {speaker_id}; no text exists in source image.",
            }
        )

    return elements


def _primary_image_element(scene: dict[str, Any], asset: dict[str, Any]) -> dict[str, Any]:
    element: dict[str, Any] = {
        "id": f"{scene['scene_id']}_primary_image",
        "type": "image",
        "src": asset["primary_image_url"],
        "duration": -2,
        "resize": "cover",
        "cache": True,
        "z-index": 0,
        "comment": f"Approved scene image asset {asset['asset_id']}",
    }

    motion = scene["motion"]
    motion_type = motion["type"]
    direction = motion.get("direction", "none")

    if motion_type == "slow_zoom":
        if direction == "out":
            element["zoom"] = -2
        else:
            element["zoom"] = 2
        if direction in {"left", "right"}:
            element["pan"] = direction
            element["pan-distance"] = 0.025
            element["pan-crop"] = True

    elif motion_type == "slow_pan":
        element["pan"] = direction if direction in {"left", "right"} else "right"
        element["pan-distance"] = 0.035
        element["pan-crop"] = True

    elif motion_type == "slight_shake":
        element.pop("resize", None)
        element.update(
            {
                "position": "custom",
                "x": -6,
                "y": -6,
                "width": 1092,
                "height": 1932,
                "keyframes": [
                    {"time": 0.0, "x": -6, "y": -6, "easing": "linear"},
                    {"time": 0.14, "x": -9, "y": -5, "easing": "ease-out-sine"},
                    {"time": 0.28, "x": -3, "y": -7, "easing": "ease-in-out-sine"},
                    {"time": 0.42, "x": -8, "y": -6, "easing": "ease-in-out-sine"},
                    {"time": 0.58, "x": -6, "y": -6, "easing": "ease-out-sine"},
                ],
            }
        )

    return element


def _build_visual_elements(
    scene: dict[str, Any],
    asset: dict[str, Any],
    is_final_scene: bool,
) -> list[dict[str, Any]]:
    motion_type = scene["motion"]["type"]
    scene_duration = float(scene["duration_seconds"])
    elements: list[dict[str, Any]] = []

    if motion_type in ALTERNATE_IMAGE_MOTIONS and asset.get("alternate_image_url"):
        switch_time = round(scene_duration * 0.52, 3)
        primary = _primary_image_element(scene, asset)
        primary["duration"] = round(switch_time + 0.12, 3)
        elements.append(primary)

        alternate: dict[str, Any] = {
            "id": f"{scene['scene_id']}_alternate_image",
            "type": "image",
            "src": asset["alternate_image_url"],
            "start": switch_time,
            "duration": round(scene_duration - switch_time, 3),
            "resize": "cover",
            "fade-in": 0.12,
            "cache": True,
            "z-index": 1,
            "comment": f"Approved alternate state for {motion_type}",
        }
        if is_final_scene:
            alternate["fade-out"] = 0.45
        elements.append(alternate)
    else:
        primary = _primary_image_element(scene, asset)
        if motion_type in ALTERNATE_IMAGE_MOTIONS:
            primary["comment"] += f"; {motion_type} fell back to static because no approved alternate image was supplied"
        if is_final_scene:
            primary["fade-out"] = 0.45
        elements.append(primary)

    if motion_type == "minimal_environmental_overlay" and asset.get("environment_overlay_url"):
        elements.append(
            {
                "id": f"{scene['scene_id']}_environment_overlay",
                "type": "image",
                "src": asset["environment_overlay_url"],
                "duration": -2,
                "resize": "cover",
                "fade-in": 0.2,
                "fade-out": 0.2,
                "cache": True,
                "z-index": 5,
                "comment": "Approved transparent environmental overlay; opacity is encoded in the asset.",
            }
        )

    return elements


def _build_transition(scene: dict[str, Any], is_final_scene: bool) -> dict[str, Any] | None:
    if is_final_scene:
        return None
    transition = scene.get("transition_out")
    if transition == "cut":
        return None
    if transition == "crossfade":
        return {"type": "xfade", "style": "fade", "duration": 0.3}
    if transition == "fade":
        return {"type": "xfade", "style": "fade", "duration": 0.45}
    raise RenderContractError(f"{scene.get('scene_id')}: TRANSITION_INVALID")


def _build_audio_element(audio: dict[str, Any]) -> dict[str, Any] | None:
    if not audio["enabled"]:
        return None
    return {
        "id": "background_audio",
        "type": "audio",
        "src": audio["url"],
        "duration": -2,
        "loop": -1,
        "volume": float(audio["volume"]),
        "fade-in": 0.5,
        "fade-out": 0.7,
        "cache": True,
        "comment": f"Approved background-audio asset {audio['asset_id']}",
    }


def _build_exports(webhook: dict[str, Any]) -> list[dict[str, Any]] | None:
    strategy = webhook["strategy"]
    if strategy == "none":
        return None
    if strategy == "connection_id":
        destination = {"id": webhook["connection_id"]}
    else:
        destination = {
            "type": "webhook",
            "endpoint": webhook["endpoint"],
            "content-type": "json",
        }
    return [{"destinations": [destination]}]


def build_movie_payload(render_input: dict[str, Any]) -> dict[str, Any]:
    """Validate render_input and return an API-ready JSON2Video movie body."""

    asset_index = _validate_render_input(render_input)
    story = render_input["story"]
    scenes: list[dict[str, Any]] = []

    for index, scene in enumerate(story["scenes"]):
        is_final_scene = index == len(story["scenes"]) - 1
        asset = asset_index[scene["scene_id"]]
        visual_elements = _build_visual_elements(scene, asset, is_final_scene)
        dialogue_elements = _build_dialogue_elements(scene)

        rendered_scene: dict[str, Any] = {
            "id": scene["scene_id"],
            "comment": (
                f"Story {story['story_id']} scene {scene['scene_number']} "
                f"({scene['function']}); source asset {asset['asset_id']}"
            ),
            "duration": scene["duration_seconds"],
            "background-color": BACKGROUND_COLOR,
            "cache": bool(render_input["render_options"]["cache"]),
            "elements": [*visual_elements, *dialogue_elements],
        }
        transition = _build_transition(scene, is_final_scene)
        if transition is not None:
            rendered_scene["transition"] = transition
        scenes.append(rendered_scene)

    movie: dict[str, Any] = {
        "id": render_input["render_job_id"],
        "comment": (
            f"Moki & Luma render for {story['story_id']} revision "
            f"{render_input['render_revision']}"
        ),
        "resolution": "custom",
        "width": CANVAS_WIDTH,
        "height": CANVAS_HEIGHT,
        "quality": "high",
        "cache": bool(render_input["render_options"]["cache"]),
        "client-data": {
            "story_id": story["story_id"],
            "render_job_id": render_input["render_job_id"],
            "render_idempotency_key": render_input["render_idempotency_key"],
            "render_revision": render_input["render_revision"],
            "template_version": TEMPLATE_VERSION,
            "story_schema_version": story["schema_version"],
            "expected_duration_seconds": story["duration_seconds"],
            "scene_count": story["scene_count"],
            "expected_storage_bucket": "renders-public",
            "expected_storage_path": (
                f"{story['story_id']}/{render_input['render_job_id']}.mp4"
            ),
        },
        "scenes": scenes,
    }

    audio_element = _build_audio_element(render_input["background_audio"])
    if audio_element is not None:
        movie["elements"] = [audio_element]

    exports = _build_exports(render_input["webhook"])
    if exports is not None:
        movie["exports"] = exports

    return movie


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="WP08 render-input JSON file")
    parser.add_argument("--output", type=Path, help="Destination for API-ready movie JSON")
    parser.add_argument(
        "--compact",
        action="store_true",
        help="Write compact JSON rather than human-readable indented JSON",
    )
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    try:
        render_input = json.loads(args.input.read_text(encoding="utf-8"))
        movie = build_movie_payload(render_input)
    except (OSError, json.JSONDecodeError, RenderContractError) as exc:
        print(f"RENDER_CONTRACT_ERROR: {exc}", file=sys.stderr)
        return 1

    output = json.dumps(
        movie,
        ensure_ascii=False,
        indent=None if args.compact else 2,
        separators=(",", ":") if args.compact else None,
    )
    output += "\n"

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
