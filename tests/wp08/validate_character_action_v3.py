#!/usr/bin/env python3
import json
import math
from pathlib import Path

from jsonschema import Draft202012Validator, RefResolver

ROOT = Path(__file__).resolve().parents[2]


def load(path):
    with open(ROOT / path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def fail(message):
    raise AssertionError(message)


def main():
    story_schema = load("schemas/story.schema.json")
    scene_schema = load("schemas/scene.schema.json")
    action_schema = load("schemas/character-action-plan-v3.schema.json")
    story = load("examples/story-example-one-minute-late-v3.json")
    plan = load("examples/character-action-plan-one-minute-late-v3.json")
    contract = load("config/production-contract-v3.json")
    make_override = load("automation/make/production-v3-overrides.json")

    store = {scene_schema["$id"]: scene_schema}
    resolver = RefResolver(base_uri=story_schema["$id"], referrer=story_schema, store=store)
    Draft202012Validator(story_schema, resolver=resolver).validate(story)
    Draft202012Validator(action_schema).validate(plan)

    if contract.get("production_contract") != "character_action_first_v3":
        fail("production-contract-v3 must bind character_action_first_v3")
    if contract["camera_policy"].get("default") != "static":
        fail("v3 default camera must be static")
    if contract["character_action_policy"].get("continuous_motion_required") is not False:
        fail("v3 must not require uninterrupted motion")
    if contract["character_action_policy"].get("micro_motion_counts_as_major_action") is not False:
        fail("micro motion must never count as a major action")

    if make_override.get("production_contract") != "character_action_first_v3":
        fail("Make v3 override must bind character_action_first_v3")
    required_pipeline = [
        "story_generation",
        "story_validation",
        "character_action_plan_generation",
        "character_action_plan_validation",
        "motion_clip_generation_or_resolution",
        "motion_clip_manual_or_qa_approval",
        "foley_resolution_and_3x_qa",
        "production_v2_render_gate",
        "json2video_render",
        "manual_review_handoff",
    ]
    if make_override.get("pipeline_order") != required_pipeline:
        fail("Make v3 pipeline order is incomplete or out of order")
    motion_stage = make_override["pipeline_requirements"]["character_action_plan_generation"]
    if motion_stage.get("camera_mode_must_be_static") is not True:
        fail("Make v3 motion-plan stage must force static camera")
    if motion_stage.get("micro_motion_may_not_be_major") is not True:
        fail("Make v3 motion-plan stage must reject micro-motion as major")
    if motion_stage.get("minimum_major_actions_per_scene") != 2:
        fail("Make v3 motion-plan stage must require two major actions per scene")

    if story["story_id"] != plan["story_id"]:
        fail("story and action plan story_id mismatch")
    if story["scene_count"] != plan["scene_count"]:
        fail("story and action plan scene_count mismatch")
    if len(story["scenes"]) != len(plan["scenes"]):
        fail("story and action plan scene array length mismatch")

    banned_camera_terms = ("slow zoom", "slow pan", "camera shake", "ken burns", "push-in", "crop drift")
    secondary_only = {
        "blink",
        "gaze_shift",
        "eye_roll",
        "head_turn",
        "idle_breathing",
        "ear_or_tail_secondary_motion",
    }

    displacement_scenes = 0
    all_major_types = []

    for story_scene, motion_scene in zip(story["scenes"], plan["scenes"]):
        scene_id = story_scene["scene_id"]
        if scene_id != motion_scene["scene_id"]:
            fail(f"scene order mismatch at {scene_id}")

        legacy_motion = story_scene["motion"]
        if legacy_motion != {"type": "static_hold", "direction": "none", "intensity": "very_subtle"}:
            fail(f"{scene_id}: legacy camera hint must be static_hold/none/very_subtle")

        action_text = story_scene["image_brief"]["action"].lower()
        for term in banned_camera_terms:
            if term in action_text:
                fail(f"{scene_id}: camera-driven motion term found in story action: {term}")

        if motion_scene["camera_mode"] != "static":
            fail(f"{scene_id}: camera_mode must be static")
        if motion_scene["micro_motion_role"] != "secondary_only":
            fail(f"{scene_id}: micro motion must be secondary_only")

        major_beats = [beat for beat in motion_scene["action_beats"] if beat["major_action"]]
        if len(major_beats) < 2:
            fail(f"{scene_id}: fewer than two major character actions")
        if len(major_beats) != motion_scene["major_action_count"]:
            fail(f"{scene_id}: major_action_count does not match marked beats")

        for beat in major_beats:
            if beat["action_type"] in secondary_only:
                fail(f"{scene_id}: secondary micro-motion marked as major: {beat['action_type']}")
            description = beat["description"].lower()
            for term in banned_camera_terms:
                if term in description:
                    fail(f"{scene_id}: camera-driven motion used inside major action: {term}")
            all_major_types.append(beat["action_type"])

        if motion_scene["visible_limb_or_body_displacement"]:
            displacement_scenes += 1

        requirement = motion_scene["motion_asset_requirement"]
        if not requirement["real_character_motion_required"]:
            fail(f"{scene_id}: real character motion must be required")
        if not requirement["camera_motion_cannot_substitute"]:
            fail(f"{scene_id}: camera motion substitution must be rejected")
        if not requirement["static_still_with_zoom_rejected"]:
            fail(f"{scene_id}: static still plus zoom must be rejected")

    minimum_displacement = math.ceil(len(plan["scenes"]) * 0.67)
    if displacement_scenes < minimum_displacement:
        fail("not enough scenes contain visible limb or whole-body displacement")

    required_story_actions = {"walk", "hug", "kiss", "sit_down"}
    missing = required_story_actions.difference(all_major_types)
    if missing:
        fail(f"reference plan is missing required action types: {sorted(missing)}")

    scene_4 = next(scene for scene in plan["scenes"] if scene["scene_id"] == "scene_4")
    kiss_count = sum(1 for beat in scene_4["action_beats"] if beat["action_type"] == "kiss" and beat["major_action"])
    if kiss_count < 2:
        fail("scene_4 must contain two distinct visible kiss beats")

    print("PASS: character_action_first_v3 schema and semantic gate")
    print(f"PASS: {len(plan['scenes'])} scenes; {displacement_scenes} with visible limb/body displacement")
    print(f"PASS: {sum(scene['major_action_count'] for scene in plan['scenes'])} major character-action beats")
    print("PASS: camera static; micro-motion secondary only; walk/hug/kiss/sit present")
    print("PASS: Make pipeline contains story -> action plan -> motion clips -> v2 render gate")


if __name__ == "__main__":
    main()
