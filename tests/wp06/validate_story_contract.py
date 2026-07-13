#!/usr/bin/env python3
"""Validate WP06 story fixtures against the JSON Schema and business rules."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = REPO_ROOT / "config" / "story-schema.json"
FIXTURE_DIR = REPO_ROOT / "tests" / "wp06"
FIXTURE_NAMES = (
    "waiting-by-the-door.json",
    "stealing-the-warm-sofa-spot.json",
    "shared-moon-long-distance.json",
)

CHARACTER_TO_SPEAKER = {
    "cat_moki_01": "moki",
    "fox_luma_01": "luma",
}

CHARACTER_TO_OUTFIT = {
    "cat_moki_01": "blue_hoodie_dark_trousers_v2",
    "fox_luma_01": "pink_hoodie_dark_trousers_v2",
}

CHARACTER_TO_REFERENCE = {
    "cat_moki_01": "ref_moki_standard_v2",
    "fox_luma_01": "ref_luma_standard_v2",
}


def load_json(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise AssertionError(f"Missing file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise AssertionError(f"Invalid JSON in {path}: {exc}") from exc


def count_words(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text))


def validate_business_rules(story: dict[str, Any], source: Path) -> list[str]:
    errors: list[str] = []
    scenes = story["scenes"]
    story_id = story["story_id"]

    if story["scene_count"] != len(scenes):
        errors.append(f"{story_id}: scene_count does not equal scenes length")

    expected_indexes = list(range(1, len(scenes) + 1))
    actual_indexes = [scene["scene_index"] for scene in scenes]
    if actual_indexes != expected_indexes:
        errors.append(f"{story_id}: scene indexes are not sequential from 1")

    duration_sum = sum(scene["duration_seconds"] for scene in scenes)
    if duration_sum != story["duration_seconds"]:
        errors.append(
            f"{story_id}: scene durations total {duration_sum}, "
            f"expected {story['duration_seconds']}"
        )

    if scenes[-1]["scene_function"] != "resolution":
        errors.append(f"{story_id}: final scene is not a resolution")

    if story["archetype_id"] == "shared_moon_long_distance":
        if story["secondary_tags"] != ["temporary_long_distance"]:
            errors.append(f"{story_id}: shared moon tag is invalid")
        if story["conflict_level"] != "none":
            errors.append(f"{story_id}: shared moon conflict level must be none")

    for scene in scenes:
        scene_index = scene["scene_index"]
        character_ids = set(scene["characters"])
        allowed_speakers = {
            CHARACTER_TO_SPEAKER[character_id] for character_id in character_ids
        }

        for dialogue in scene["dialogue"]:
            if dialogue["speaker"] not in allowed_speakers:
                errors.append(
                    f"{story_id} scene {scene_index}: dialogue speaker is absent"
                )
            if count_words(dialogue["text"]) > 12:
                errors.append(
                    f"{story_id} scene {scene_index}: dialogue exceeds 12 words"
                )

        expected_outfits = {
            CHARACTER_TO_OUTFIT[character_id] for character_id in character_ids
        }
        if set(scene["outfit_ids"]) != expected_outfits:
            errors.append(
                f"{story_id} scene {scene_index}: outfit IDs do not match characters"
            )

        expected_references = {
            CHARACTER_TO_REFERENCE[character_id] for character_id in character_ids
        }
        if len(character_ids) == 2:
            expected_references.add("ref_couple_scale_v2")

        actual_references = set(
            scene["asset_requirements"]["canonical_reference_ids"]
        )
        if actual_references != expected_references:
            errors.append(
                f"{story_id} scene {scene_index}: canonical references do not match"
            )

        if len(scene["asset_requirements"]["required_props"]) > 3:
            errors.append(
                f"{story_id} scene {scene_index}: more than three props requested"
            )

        if scene["asset_requirements"]["embedded_text_allowed"] is not False:
            errors.append(
                f"{story_id} scene {scene_index}: embedded text must be forbidden"
            )

        if scene["asset_requirements"]["complete_anatomy_required"] is not True:
            errors.append(
                f"{story_id} scene {scene_index}: complete anatomy must be required"
            )

    if errors:
        errors.insert(0, f"Business-rule failures in {source}")
    return errors


def main() -> int:
    schema = load_json(SCHEMA_PATH)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)

    all_errors: list[str] = []

    for fixture_name in FIXTURE_NAMES:
        fixture_path = FIXTURE_DIR / fixture_name
        story = load_json(fixture_path)

        schema_errors = sorted(
            validator.iter_errors(story),
            key=lambda error: list(error.absolute_path),
        )
        for error in schema_errors:
            path = ".".join(str(part) for part in error.absolute_path) or "$"
            all_errors.append(f"{fixture_name} [{path}]: {error.message}")

        all_errors.extend(validate_business_rules(story, fixture_path))

    if all_errors:
        for error in all_errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"PASS: {len(FIXTURE_NAMES)} WP06 story fixtures are valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
