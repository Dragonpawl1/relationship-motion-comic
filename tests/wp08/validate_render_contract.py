#!/usr/bin/env python3
"""Validate the WP08 JSON2Video rendering contract without external API calls."""

from __future__ import annotations

import copy
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, RefResolver

REPO_ROOT = Path(__file__).resolve().parents[2]
BUILDER_PATH = REPO_ROOT / "renderers" / "json2video" / "build_render_payload.py"
INPUT_SCHEMA_PATH = REPO_ROOT / "schemas" / "render-input.schema.json"
STORY_SCHEMA_PATH = REPO_ROOT / "schemas" / "story.schema.json"
SCENE_SCHEMA_PATH = REPO_ROOT / "schemas" / "scene.schema.json"
CONFIG_PATH = REPO_ROOT / "config" / "render-engine-config.json"
TEMPLATE_PATH = REPO_ROOT / "templates" / "json2video" / "movie-template-v1.json"
EXAMPLE_PATH = REPO_ROOT / "examples" / "render-input-waiting-by-the-door.json"


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def require(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot load {path.relative_to(REPO_ROOT)}: {exc}")
    require(isinstance(value, dict), f"{path.relative_to(REPO_ROOT)} must contain a JSON object")
    return value


def load_builder_module() -> Any:
    spec = importlib.util.spec_from_file_location("wp08_builder", BUILDER_PATH)
    require(spec is not None and spec.loader is not None, "cannot load payload builder module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_render_input_schema(render_input: dict[str, Any]) -> None:
    input_schema = load_json(INPUT_SCHEMA_PATH)
    story_schema = load_json(STORY_SCHEMA_PATH)
    scene_schema = load_json(SCENE_SCHEMA_PATH)

    store = {
        story_schema["$id"]: story_schema,
        scene_schema["$id"]: scene_schema,
        "story.schema.json": story_schema,
        "scene.schema.json": scene_schema,
    }
    resolver = RefResolver.from_schema(input_schema, store=store)
    validator = Draft202012Validator(input_schema, resolver=resolver)
    errors = sorted(validator.iter_errors(render_input), key=lambda error: list(error.absolute_path))
    if errors:
        rendered = []
        for error in errors:
            path = ".".join(str(part) for part in error.absolute_path) or "<root>"
            rendered.append(f"{path}: {error.message}")
        fail("render-input schema validation failed:\n" + "\n".join(rendered))


def collect_scene_elements(movie: dict[str, Any], element_type: str) -> list[dict[str, Any]]:
    return [
        element
        for scene in movie["scenes"]
        for element in scene["elements"]
        if element.get("type") == element_type
    ]


def expect_builder_error(builder: Any, render_input: dict[str, Any], code: str) -> None:
    try:
        builder.build_movie_payload(render_input)
    except builder.RenderContractError as exc:
        require(code in str(exc), f"expected {code}, received {exc}")
        return
    fail(f"expected builder error {code}")


def main() -> int:
    required_paths = (
        BUILDER_PATH,
        INPUT_SCHEMA_PATH,
        STORY_SCHEMA_PATH,
        SCENE_SCHEMA_PATH,
        CONFIG_PATH,
        TEMPLATE_PATH,
        EXAMPLE_PATH,
    )
    for path in required_paths:
        require(path.exists(), f"missing required file: {path.relative_to(REPO_ROOT)}")

    config = load_json(CONFIG_PATH)
    template = load_json(TEMPLATE_PATH)
    render_input = load_json(EXAMPLE_PATH)
    builder = load_builder_module()

    validate_render_input_schema(render_input)
    movie = builder.build_movie_payload(render_input)

    story = render_input["story"]
    require(config["status"] == "edge_payload_builder_deployed_provider_not_invoked", "render config status drifted")
    require(config["edge_builder_path"] == "supabase/functions/build-render-payload", "Edge builder path drifted")
    require(config["edge_function_slug"] == "build-render-payload", "Edge function slug drifted")
    require(config["edge_function_status"] == "active_v1", "Edge function deployment status drifted")
    require(config["edge_function_verify_jwt"] is True, "Edge function JWT verification disabled")
    require(config["webhook"]["inline_endpoint_allowed_for_development"] is False, "inline webhook endpoint enabled")
    require(config["provider_api_version"] == "v2", "provider API version drifted")
    require(config["output_requirements"]["public_publishing_allowed"] is False, "public publishing enabled")
    require(config["template"]["template_version"] == "1.0", "template config version drifted")

    require(template["resolution"] == "custom", "reference template resolution must be custom")
    require(template["width"] == 1080 and template["height"] == 1920, "reference template dimensions invalid")
    require(template["client-data"]["template_version"] == "json2video_moki_luma_v1", "reference template ID drifted")

    require(movie["resolution"] == "custom", "movie resolution invalid")
    require(movie["width"] == 1080 and movie["height"] == 1920, "movie dimensions invalid")
    require(movie["quality"] == "high", "movie quality invalid")
    require(movie["cache"] is True, "movie cache should be enabled in fixture")
    require(movie["id"] == render_input["render_job_id"], "movie ID mismatch")
    require(len(movie["scenes"]) == story["scene_count"], "rendered scene count mismatch")
    require(
        sum(scene["duration"] for scene in movie["scenes"]) == story["duration_seconds"],
        "rendered scene-duration total mismatch",
    )

    client_data = movie["client-data"]
    require(client_data["story_id"] == story["story_id"], "client-data story ID mismatch")
    require(client_data["render_job_id"] == render_input["render_job_id"], "client-data render ID mismatch")
    require(client_data["template_version"] == "json2video_moki_luma_v1", "client-data template mismatch")
    require(client_data["expected_storage_bucket"] == "renders-public", "output bucket mismatch")
    require(client_data["expected_storage_path"].endswith(".mp4"), "output path must be MP4")

    expected_dialogue_count = sum(len(scene["dialogue"]) for scene in story["scenes"])
    html_elements = collect_scene_elements(movie, "html")
    image_elements = collect_scene_elements(movie, "image")
    require(len(html_elements) == expected_dialogue_count, "speech-bubble count mismatch")
    require(len(image_elements) == 5, "fixture should produce four primary images and one alternate image")

    for element in html_elements:
        require(element["z-index"] == 20, "speech bubble z-index invalid")
        require(element["position"] == "custom", "speech bubble must use custom positioning")
        require(element["width"] in {430, 720}, "speech bubble width invalid")
        require(element["x"] >= 64, "speech bubble violates left safe area")
        require(element["x"] + element["width"] <= 896, "speech bubble violates right safe area")
        require(element["y"] >= 120, "speech bubble violates top safe area")
        require(element["y"] + element["height"] <= 1620, "speech bubble violates bottom safe area")
        require("class='bubble'" in element["html"], "speech bubble HTML missing bubble class")
        require("border-radius:32px" in element["html"], "speech bubble corner radius missing")
        require("<script" not in element["html"].lower(), "speech bubble HTML must not contain scripts")

    for element in image_elements:
        require(element["src"].startswith("https://"), "scene image URL must use HTTPS")
        require("text" not in element, "image element must not contain generated text")
        require(element.get("cache") is True, "image cache must be enabled")

    scene_1 = movie["scenes"][0]
    scene_2 = movie["scenes"][1]
    scene_3 = movie["scenes"][2]
    scene_4 = movie["scenes"][3]

    require("transition" not in scene_1, "cut transition should be omitted")
    require("transition" not in scene_2, "cut transition should be omitted")
    require(scene_3["transition"] == {"type": "xfade", "style": "fade", "duration": 0.3}, "crossfade mapping invalid")
    require("transition" not in scene_4, "final scene must not have a transition")

    scene_1_primary = next(element for element in scene_1["elements"] if element["id"] == "scene_1_primary_image")
    require(scene_1_primary["zoom"] == 2, "slow zoom-in mapping invalid")

    scene_3_ids = {element["id"] for element in scene_3["elements"]}
    require("scene_3_primary_image" in scene_3_ids, "scene 3 base image missing")
    require("scene_3_alternate_image" in scene_3_ids, "scene 3 alternate-state image missing")

    scene_4_primary = next(element for element in scene_4["elements"] if element["id"] == "scene_4_primary_image")
    require(scene_4_primary["fade-out"] == 0.45, "final scene fade-out invalid")

    require("elements" not in movie, "disabled background audio must not create movie-level audio")
    require("exports" not in movie, "webhook strategy none must not create exports")

    invalid_asset = copy.deepcopy(render_input)
    invalid_asset["scene_assets"][0]["asset_status"] = "uploaded"
    expect_builder_error(builder, invalid_asset, "ASSET_NOT_APPROVED")

    insecure_url = copy.deepcopy(render_input)
    insecure_url["scene_assets"][0]["primary_image_url"] = "http://example.com/scene.png"
    expect_builder_error(builder, insecure_url, "PRIMARY_IMAGE_URL_INVALID")

    long_dialogue = copy.deepcopy(render_input)
    long_dialogue["story"]["scenes"][0]["dialogue"][0]["text"] = (
        "This dialogue deliberately contains more than twelve separate words and must be rejected now"
    )
    expect_builder_error(builder, long_dialogue, "DIALOGUE_WORD_LIMIT_EXCEEDED")

    missing_mapping = copy.deepcopy(render_input)
    missing_mapping["scene_assets"].pop()
    expect_builder_error(builder, missing_mapping, "SCENE_ASSET_COUNT_MISMATCH")

    print("PASS: WP08 render-input schema validates")
    print("PASS: deterministic JSON2Video payload builder produces the expected contract")
    print("PASS: speech-bubble safe areas, motion fallbacks, transitions, and guards validate")
    print("NOTE: no live JSON2Video render was submitted by this test")
    return 0


if __name__ == "__main__":
    sys.exit(main())
