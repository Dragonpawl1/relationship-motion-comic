#!/usr/bin/env python3
"""Validate the continuous_motion_foley_v2 production gate without network calls."""

from __future__ import annotations

import copy
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, RefResolver

REPO_ROOT = Path(__file__).resolve().parents[2]
BUILDER_PATH = REPO_ROOT / "renderers" / "json2video" / "build_render_payload_v2.py"
PRODUCTION_SCHEMA_PATH = REPO_ROOT / "schemas" / "production-render-v2.schema.json"
INPUT_SCHEMA_PATH = REPO_ROOT / "schemas" / "render-input.schema.json"
STORY_SCHEMA_PATH = REPO_ROOT / "schemas" / "story.schema.json"
SCENE_SCHEMA_PATH = REPO_ROOT / "schemas" / "scene.schema.json"
EXAMPLE_PATH = REPO_ROOT / "examples" / "render-input-waiting-by-the-door.json"


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def require(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_builder() -> Any:
    spec = importlib.util.spec_from_file_location("production_builder", BUILDER_PATH)
    require(spec is not None and spec.loader is not None, "cannot load v2 production builder")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def qa_passes() -> list[dict[str, Any]]:
    return [
        {
            "pass_number": number,
            "result": "pass",
            "semantic_match": True,
            "realism": True,
            "timing": True,
            "clean_audio": True,
            "mix_compatible": True,
        }
        for number in (1, 2, 3)
    ]


def production_fixture(render_input: dict[str, Any]) -> dict[str, Any]:
    motion_assets = [
        {
            "scene_id": scene["scene_id"],
            "asset_id": f"motion_{scene['scene_id']}_approved_001",
            "asset_status": "approved",
            "storage_bucket": "assets-public",
            "url": f"https://example.com/motion/{scene['scene_id']}.mp4",
            "contains_character_motion": True,
            "muted": True,
            "qa_status": "passed",
        }
        for scene in render_input["story"]["scenes"]
    ]
    return {
        "contract_version": "2.0",
        "production_contract": "continuous_motion_foley_v2",
        "render_input": render_input,
        "motion_assets": motion_assets,
        "sound_effects": [
            {
                "event_id": "door_close_001",
                "scene_id": "scene_2",
                "sfx_key": "door_close_interior",
                "asset_id": "sfx_door_close_master_001",
                "asset_status": "approved",
                "storage_bucket": "audio-public",
                "url": "https://example.com/audio/door-close.wav",
                "start_seconds": 1.15,
                "duration_seconds": 0.85,
                "volume": 0.55,
                "qa_passes": qa_passes(),
            },
            {
                "event_id": "hug_rustle_001",
                "scene_id": "scene_4",
                "sfx_key": "hug_clothing_rustle",
                "asset_id": "sfx_hug_rustle_master_001",
                "asset_status": "approved",
                "storage_bucket": "audio-public",
                "url": "https://example.com/audio/hug-rustle.wav",
                "start_seconds": 1.6,
                "duration_seconds": 1.1,
                "volume": 0.48,
                "qa_passes": qa_passes(),
            },
        ],
    }


def validate_schema(production: dict[str, Any]) -> None:
    schema = load_json(PRODUCTION_SCHEMA_PATH)
    render_input_schema = load_json(INPUT_SCHEMA_PATH)
    story_schema = load_json(STORY_SCHEMA_PATH)
    scene_schema = load_json(SCENE_SCHEMA_PATH)
    store = {
        render_input_schema["$id"]: render_input_schema,
        story_schema["$id"]: story_schema,
        scene_schema["$id"]: scene_schema,
        "render-input.schema.json": render_input_schema,
        "story.schema.json": story_schema,
        "scene.schema.json": scene_schema,
    }
    resolver = RefResolver.from_schema(schema, store=store)
    errors = sorted(Draft202012Validator(schema, resolver=resolver).iter_errors(production), key=lambda error: list(error.absolute_path))
    if errors:
        fail("production schema validation failed:\n" + "\n".join(
            f"{'.'.join(str(part) for part in error.absolute_path) or '<root>'}: {error.message}"
            for error in errors
        ))


def expect_error(builder: Any, production: dict[str, Any], code: str) -> None:
    try:
        builder.build_production_movie(production)
    except builder.ProductionRenderError as exc:
        require(code in str(exc), f"expected {code}, received {exc}")
        return
    fail(f"expected production error {code}")


def main() -> int:
    for path in (BUILDER_PATH, PRODUCTION_SCHEMA_PATH, INPUT_SCHEMA_PATH, STORY_SCHEMA_PATH, SCENE_SCHEMA_PATH, EXAMPLE_PATH):
        require(path.exists(), f"missing {path.relative_to(REPO_ROOT)}")

    render_input = load_json(EXAMPLE_PATH)
    production = production_fixture(render_input)
    validate_schema(production)
    builder = load_builder()
    movie = builder.build_production_movie(copy.deepcopy(production))

    require(movie["client-data"]["production_contract"] == "continuous_motion_foley_v2", "production contract marker missing")
    require(movie["client-data"]["continuous_motion_scene_count"] == render_input["story"]["scene_count"], "motion scene count mismatch")
    require(movie["client-data"]["foley_event_count"] == 2, "Foley event count mismatch")
    require(movie["client-data"]["foley_qa_required_passes"] == 3, "Foley QA pass count drifted")

    for scene in movie["scenes"]:
        elements = scene["elements"]
        require(elements[0]["type"] == "video", f"{scene['id']}: first visual element must be motion video")
        require(elements[0]["muted"] is True, f"{scene['id']}: generated motion clip must be muted")
        require(elements[0]["duration"] == -2, f"{scene['id']}: motion clip must fill scene")
        require(not any(element.get("type") == "image" for element in elements), f"{scene['id']}: flattened scene images survived production gate")
        require(any(element.get("type") == "html" for element in elements) or not next(s for s in render_input["story"]["scenes"] if s["scene_id"] == scene["id"])["dialogue"], f"{scene['id']}: dialogue overlay missing")

    scene_2_audio = [element for element in movie["scenes"][1]["elements"] if element.get("type") == "audio"]
    require(len(scene_2_audio) == 1, "scene 2 door Foley missing")
    require(scene_2_audio[0]["start"] == 1.15, "door Foley timing drifted")
    require(scene_2_audio[0]["volume"] == 0.55, "door Foley volume drifted")
    require("3/3 QA passes" in scene_2_audio[0]["comment"], "Foley QA provenance missing")

    missing_motion = copy.deepcopy(production)
    missing_motion["motion_assets"].pop()
    expect_error(builder, missing_motion, "MOTION_ASSET_COUNT_MISMATCH")

    failed_qa = copy.deepcopy(production)
    failed_qa["sound_effects"][0]["qa_passes"][1]["realism"] = False
    expect_error(builder, failed_qa, "SFX_QA_REALISM_FAILED")

    bad_order = copy.deepcopy(production)
    bad_order["sound_effects"][0]["qa_passes"][1]["pass_number"] = 3
    expect_error(builder, bad_order, "SFX_QA_PASS_ORDER_INVALID")

    silent_cartoon = copy.deepcopy(production)
    silent_cartoon["sound_effects"][0]["sfx_key"] = "eye_roll"
    expect_error(builder, silent_cartoon, "SFX_KEY_INVALID_OR_CANONICALLY_SILENT")

    loud_music = copy.deepcopy(production)
    loud_music["render_input"]["background_audio"] = {
        "enabled": True,
        "asset_id": "music_test_approved",
        "asset_status": "approved",
        "storage_bucket": "audio-public",
        "url": "https://example.com/audio/music.mp3",
        "volume": 0.21,
    }
    expect_error(builder, loud_music, "MUSIC_BED_TOO_LOUD_FOR_FOLEY")

    print("PASS: production-render-v2 schema validates")
    print("PASS: every scene is forced onto an approved continuous-motion clip")
    print("PASS: scene-local Foley timing and 3/3 QA gate validate")
    print("PASS: canonical silent actions cannot receive decorative SFX")
    print("PASS: music bed is capped for Foley intelligibility")
    print("NOTE: test uses non-network fixture URLs; no provider render or publish call is made")
    return 0


if __name__ == "__main__":
    sys.exit(main())
