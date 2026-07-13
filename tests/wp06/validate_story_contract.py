#!/usr/bin/env python3
"""Validate the canonical WP06 story examples and cross-field rules."""

from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

REPO_ROOT = Path(__file__).resolve().parents[2]
STORY_SCHEMA_PATH = REPO_ROOT / "schemas" / "story.schema.json"
SCENE_SCHEMA_PATH = REPO_ROOT / "schemas" / "scene.schema.json"
EXAMPLE_DIR = REPO_ROOT / "examples"
EXAMPLE_NAMES = (
    "story-example-waiting-by-the-door.json",
    "story-example-sofa-spot.json",
    "story-example-shared-moon.json",
)

CANONICAL_REFERENCE_ORDER = [
    "ref_moki_standard_v2",
    "ref_luma_standard_v2",
    "ref_couple_scale_v2",
]

DEPRECATED_VALUES = {
    "bright_plain_comic_v1",
    "cat_luma_01",
    "ref_moki_standard_v1",
    "ref_luma_standard_v1",
}

ARCHETYPE_RULES = {
    "waiting_by_the_door": {
        "primary_categories": {"sweet_everyday", "light_misunderstanding"},
        "conflict_level": "very_light",
        "conflict_type": "timing_mismatch",
        "resolution_type": "reunion",
        "ending_tone": "affectionate_reunion",
        "temporary_long_distance": False,
    },
    "stealing_the_warm_sofa_spot": {
        "primary_categories": {"cheeky_romantic", "light_misunderstanding"},
        "conflict_level": "very_light",
        "conflict_type": "shared_space_dispute",
        "resolution_type": "making_room",
        "ending_tone": "cozy_affection",
        "temporary_long_distance": False,
    },
    "shared_moon_long_distance": {
        "primary_categories": {"sweet_everyday"},
        "conflict_level": "none",
        "conflict_type": "temporary_distance",
        "resolution_type": "reassuring_message",
        "ending_tone": "romantic_reassurance",
        "temporary_long_distance": True,
    },
}


def load_json(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise AssertionError(f"Missing file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise AssertionError(f"Invalid JSON in {path}: {exc}") from exc


def bundle_story_schema(
    story_schema: dict[str, Any], scene_schema: dict[str, Any]
) -> dict[str, Any]:
    """Replace the repository-relative scene reference for standalone validation."""
    bundled = copy.deepcopy(story_schema)
    embedded_scene = copy.deepcopy(scene_schema)
    embedded_scene.pop("$schema", None)
    embedded_scene.pop("$id", None)
    bundled["properties"]["scenes"]["items"] = embedded_scene
    return bundled


def word_count(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text))


def validate_business_rules(story: dict[str, Any], source: Path) -> list[str]:
    errors: list[str] = []
    story_id = story["story_id"]
    scenes = story["scenes"]

    if story["scene_count"] != len(scenes):
        errors.append(f"{story_id}: scene_count does not equal scenes length")

    expected_numbers = list(range(1, len(scenes) + 1))
    actual_numbers = [scene["scene_number"] for scene in scenes]
    if actual_numbers != expected_numbers:
        errors.append(f"{story_id}: scene numbers are not consecutive from 1")

    expected_ids = [f"scene_{number}" for number in expected_numbers]
    actual_ids = [scene["scene_id"] for scene in scenes]
    if actual_ids != expected_ids:
        errors.append(f"{story_id}: scene IDs are not consecutive")

    duration_sum = sum(scene["duration_seconds"] for scene in scenes)
    if duration_sum != story["duration_seconds"]:
        errors.append(
            f"{story_id}: scene durations total {duration_sum}, "
            f"expected {story['duration_seconds']}"
        )

    if scenes[-1]["function"] != "resolution":
        errors.append(f"{story_id}: final scene is not a resolution")

    if story["canonical_system"]["reference_ids"] != CANONICAL_REFERENCE_ORDER:
        errors.append(f"{story_id}: story canonical reference order is invalid")

    archetype_id = story["archetype_id"]
    rules = ARCHETYPE_RULES.get(archetype_id)
    if rules is None:
        errors.append(f"{story_id}: unsupported archetype {archetype_id}")
    else:
        if story["primary_category"] not in rules["primary_categories"]:
            errors.append(f"{story_id}: archetype primary category is invalid")
        for field in (
            "conflict_level",
            "conflict_type",
            "resolution_type",
            "ending_tone",
            "temporary_long_distance",
        ):
            if story[field] != rules[field]:
                errors.append(f"{story_id}: archetype field {field} is invalid")

    has_long_distance_tag = "temporary_long_distance" in story["secondary_tags"]
    if story["temporary_long_distance"] != has_long_distance_tag:
        errors.append(f"{story_id}: long-distance Boolean and tag disagree")

    serialized_story = json.dumps(story, ensure_ascii=False)
    for deprecated_value in DEPRECATED_VALUES:
        if deprecated_value in serialized_story:
            errors.append(f"{story_id}: deprecated value present: {deprecated_value}")

    for scene in scenes:
        scene_number = scene["scene_number"]
        character_ids = [entry["character_id"] for entry in scene["characters"]]

        if len(character_ids) != len(set(character_ids)):
            errors.append(f"{story_id} scene {scene_number}: duplicate character")

        if scene["canonical_reference_ids"] != CANONICAL_REFERENCE_ORDER:
            errors.append(
                f"{story_id} scene {scene_number}: canonical reference order invalid"
            )

        bubble_orders = [line["bubble_order"] for line in scene["dialogue"]]
        expected_orders = list(range(1, len(bubble_orders) + 1))
        if bubble_orders != expected_orders:
            errors.append(
                f"{story_id} scene {scene_number}: dialogue order is not consecutive"
            )

        for line in scene["dialogue"]:
            if word_count(line["text"]) > 12:
                errors.append(
                    f"{story_id} scene {scene_number}: dialogue exceeds 12 words"
                )
            if line["speaker_character_id"] not in character_ids:
                errors.append(
                    f"{story_id} scene {scene_number}: dialogue speaker is absent"
                )

        if len(scene["prop_ids"]) > 3:
            errors.append(f"{story_id} scene {scene_number}: more than three props")

        declared_maximum = scene["quality_requirements"][
            "maximum_important_props"
        ]
        if len(scene["prop_ids"]) > declared_maximum:
            errors.append(
                f"{story_id} scene {scene_number}: prop count exceeds declared maximum"
            )

        if scene["image_brief"]["generated_text_forbidden"] is not True:
            errors.append(
                f"{story_id} scene {scene_number}: generated text is not forbidden"
            )

        if scene["quality_requirements"]["embedded_text_forbidden"] is not True:
            errors.append(
                f"{story_id} scene {scene_number}: embedded text is not forbidden"
            )

        if scene["quality_requirements"]["complete_anatomy_required"] is not True:
            errors.append(
                f"{story_id} scene {scene_number}: complete anatomy is not required"
            )

    if errors:
        errors.insert(0, f"Business-rule failures in {source}")
    return errors


def main() -> int:
    story_schema = load_json(STORY_SCHEMA_PATH)
    scene_schema = load_json(SCENE_SCHEMA_PATH)
    bundled_schema = bundle_story_schema(story_schema, scene_schema)

    Draft202012Validator.check_schema(story_schema)
    Draft202012Validator.check_schema(scene_schema)
    Draft202012Validator.check_schema(bundled_schema)

    validator = Draft202012Validator(bundled_schema)
    all_errors: list[str] = []

    for example_name in EXAMPLE_NAMES:
        example_path = EXAMPLE_DIR / example_name
        story = load_json(example_path)

        schema_errors = sorted(
            validator.iter_errors(story),
            key=lambda error: list(error.absolute_path),
        )
        for error in schema_errors:
            path = ".".join(str(part) for part in error.absolute_path) or "$"
            all_errors.append(f"{example_name} [{path}]: {error.message}")

        all_errors.extend(validate_business_rules(story, example_path))

    if all_errors:
        for error in all_errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"PASS: {len(EXAMPLE_NAMES)} canonical WP06 story examples are valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
