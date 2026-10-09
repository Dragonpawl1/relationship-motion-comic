#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path


def walk_flows(flow: list[dict]):
    for module in flow:
        yield module
        for route in module.get("routes", []):
            yield from walk_flows(route.get("flow", []))


def insert_after(flow: list[dict], target_id: int, module: dict) -> bool:
    for index, candidate in enumerate(flow):
        if candidate.get("id") == target_id:
            if not any(item.get("id") == module["id"] for item in flow):
                flow.insert(index + 1, module)
            return True
        for route in candidate.get("routes", []):
            if insert_after(route.get("flow", []), target_id, module):
                return True
    return False


def remove_module(flow: list[dict], target_id: int) -> bool:
    for index, candidate in enumerate(flow):
        if candidate.get("id") == target_id:
            del flow[index]
            return True
        for route in candidate.get("routes", []):
            if remove_module(route.get("flow", []), target_id):
                return True
    return False


def find_flow_containing(flow: list[dict], target_id: int) -> list[dict] | None:
    if any(candidate.get("id") == target_id for candidate in flow):
        return flow
    for candidate in flow:
        for route in candidate.get("routes", []):
            found = find_flow_containing(route.get("flow", []), target_id)
            if found is not None:
                return found
    return None


def remove_route_starting_with(flow: list[dict], target_id: int) -> bool:
    for candidate in flow:
        routes = candidate.get("routes", [])
        for index, route in enumerate(routes):
            route_flow = route.get("flow", [])
            if route_flow and route_flow[0].get("id") == target_id:
                del routes[index]
                return True
            if remove_route_starting_with(route_flow, target_id):
                return True
    return False


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    scenario = json.loads(args.source.read_text())
    blueprint = scenario["blueprint"]
    modules = {module["id"]: module for module in walk_flows(blueprint["flow"])}

    for parameter in modules[1]["mapper"]["qs"]:
        if parameter.get("key") == "status":
            parameter["value"] = "in.(draft_request,validation_failed,persisted,asset_resolution_pending,assets_ready,render_pending,rendering)"
            break
    else:
        raise SystemExit("module 1 status query not found")
    if not any(parameter.get("key") == "make_scenario_version" for parameter in modules[1]["mapper"]["qs"]):
        modules[1]["mapper"]["qs"].append({"key": "make_scenario_version", "value": "eq.make_daily_v4"})
    for parameter in modules[1]["mapper"]["qs"]:
        if parameter.get("key") == "order":
            # PostgreSQL enum order follows the workflow: rendering and
            # render_pending sort above fresh draft_request rows.
            parameter["value"] = "status.desc,updated_at.asc"
            break
    else:
        raise SystemExit("module 1 order query not found")

    creative = json.loads(modules[14]["mapper"]["jsonStringBodyContent"])
    if "Released private-review launch choreography is deterministic" not in creative["input"][0]["content"]:
        creative["input"][0]["content"] += (
            " Set archetype_id to exactly waiting_by_the_door."
            " Released private-review launch choreography is deterministic: scene 1 shows Moki walking with alternating steps and whole-body translation through the apartment entrance; "
            "scene 2 shows Luma waiting with alternating foot taps, one raised-arm wave and controlled tail wag; scene 3 shows Moki and Luma approach, open their arms, close contact and settle into a held hug. "
            "Write dialogue and story beats that exactly match those three visible motion layers. Do not describe a different physical action as if it were rendered."
        )
    if "Target runtime is exactly 12 seconds" not in creative["input"][1]["content"]:
        creative["input"][1]["content"] += " Target runtime is exactly 12 seconds: three scenes of four seconds each."
    if "archetype_id must be exactly waiting_by_the_door" not in creative["input"][1]["content"]:
        creative["input"][1]["content"] += " For this launch, archetype_id must be exactly waiting_by_the_door even if another requested value is present."
    if "Every dialogue speaker must be on_screen" not in creative["input"][1]["content"]:
        creative["input"][1]["content"] += (
            " Every dialogue speaker must be on_screen in the same scene."
            " Characters marked off_screen_voice or off_screen_message must not have dialogue bubbles in that scene."
        )
    creative["text"]["format"]["schema"]["properties"]["archetype_id"]["enum"] = ["waiting_by_the_door"]
    modules[14]["mapper"]["jsonStringBodyContent"] = json.dumps(creative, separators=(",", ":"), ensure_ascii=False)

    deterministic_action_plan = {
        "schema_version": "3.0",
        "story_id": "{{1.body[1].story_id}}",
        "motion_standard": "character_action_first_v3",
        "camera_policy": "static_default_no_camera_motion_credit",
        "scene_count": 3,
        "scenes": [
            {
                "scene_id": "scene_1",
                "camera_mode": "static",
                "start_pose": "Moki stands just inside the apartment entrance, weight ready to move forward.",
                "action_beats": [
                    {"order": 1, "actor": "moki", "action_type": "walk", "description": "Moki advances with a clearly visible left step and whole-body translation.", "major_action": True},
                    {"order": 2, "actor": "moki", "action_type": "walk", "description": "Moki follows with a clearly visible right step and continued whole-body translation.", "major_action": True},
                    {"order": 3, "actor": "moki", "action_type": "hold_pose", "description": "Moki settles near Luma while the tail remains only secondary motion.", "major_action": False},
                ],
                "end_pose": "Moki has crossed the entrance area and settles facing Luma.",
                "major_action_count": 2,
                "visible_limb_or_body_displacement": True,
                "micro_motion_role": "secondary_only",
                "motion_asset_requirement": {"real_character_motion_required": True, "camera_motion_cannot_substitute": True, "static_still_with_zoom_rejected": True},
            },
            {
                "scene_id": "scene_2",
                "camera_mode": "static",
                "start_pose": "Luma waits by the door with both feet grounded and one arm relaxed.",
                "action_beats": [
                    {"order": 1, "actor": "luma", "action_type": "foot_tap", "description": "Luma lifts and taps one foot with readable leg displacement.", "major_action": True},
                    {"order": 2, "actor": "luma", "action_type": "wave", "description": "Luma raises one arm and gives Moki a clearly readable welcoming wave.", "major_action": True},
                    {"order": 3, "actor": "luma", "action_type": "hold_pose", "description": "Luma lowers the arm into a warm waiting pose while the tail wag stays secondary.", "major_action": False},
                ],
                "end_pose": "Luma finishes the wave facing Moki in a warm waiting stance.",
                "major_action_count": 2,
                "visible_limb_or_body_displacement": True,
                "micro_motion_role": "secondary_only",
                "motion_asset_requirement": {"real_character_motion_required": True, "camera_motion_cannot_substitute": True, "static_still_with_zoom_rejected": True},
            },
            {
                "scene_id": "scene_3",
                "camera_mode": "static",
                "start_pose": "Moki and Luma face each other at arm's length in the living room.",
                "action_beats": [
                    {"order": 1, "actor": "moki_and_luma", "action_type": "step_toward", "description": "Both take a visible step toward each other with whole-body displacement.", "major_action": True},
                    {"order": 2, "actor": "moki_and_luma", "action_type": "open_arms", "description": "Both open and extend their arms toward one another.", "major_action": True},
                    {"order": 3, "actor": "moki_and_luma", "action_type": "hug", "description": "Their arms close into contact and they settle into a held embrace.", "major_action": True},
                ],
                "end_pose": "Moki and Luma remain together in a settled held hug.",
                "major_action_count": 3,
                "visible_limb_or_body_displacement": True,
                "micro_motion_role": "secondary_only",
                "motion_asset_requirement": {"real_character_motion_required": True, "camera_motion_cannot_substitute": True, "static_still_with_zoom_rejected": True},
            },
        ],
    }
    remove_module(blueprint["flow"], 110)
    modules[111]["mapper"]["body"] = json.dumps(
        {
            "p_story_id": "{{1.body[1].story_id}}",
            "p_model": "deterministic-plan-v4",
            "p_plan_payload": deterministic_action_plan,
            "p_provider": "make",
        },
        separators=(",", ":"),
        ensure_ascii=False,
    )

    if 112 not in modules:
        resolver = copy.deepcopy(modules[111])
        resolver["id"] = 112
        if "designer" in resolver.get("metadata", {}):
            resolver["metadata"]["designer"]["x"] = resolver["metadata"]["designer"].get("x", 0) + 220
        if not insert_after(blueprint["flow"], 111, resolver):
            raise SystemExit("module 111 not found")
        modules = {module["id"]: module for module in walk_flows(blueprint["flow"])}
    modules[112]["mapper"]["url"] = "/rest/v1/rpc/resolve_production_assets_v4"
    modules[112]["mapper"]["body"] = '{"p_story_id":"{{1.body[1].story_id}}"}'

    asset_flow = find_flow_containing(blueprint["flow"], 112)
    if asset_flow is None:
        raise SystemExit("module 112 flow not found")
    resolver_index = next(index for index, module in enumerate(asset_flow) if module.get("id") == 112)
    del asset_flow[resolver_index + 1 :]

    assets_ready = modules.get(113)
    if assets_ready is None:
        assets_ready = copy.deepcopy(modules[121])
        assets_ready["id"] = 113
    assets_ready.pop("filter", None)
    assets_ready["mapper"]["qs"] = [
        {"key": "story_id", "value": "eq.{{1.body[1].story_id}}"},
        {"key": "status", "value": "eq.asset_resolution_pending"},
    ]
    assets_ready["mapper"]["body"] = '{"status":"assets_ready"}'
    asset_flow.append(assets_ready)
    remove_route_starting_with(blueprint["flow"], 120)

    top_level_ids = [module.get("id") for module in blueprint["flow"]]
    if 92 not in top_level_ids:
        daily_seed = copy.deepcopy(modules[120])
        daily_seed["id"] = 92
        daily_seed.pop("filter", None)
        daily_seed["mapper"]["url"] = "/rest/v1/rpc/seed_daily_story_v4"
        daily_seed["mapper"]["body"] = "{}"
        daily_seed["mapper"]["method"] = "POST"
        if "designer" in daily_seed.get("metadata", {}):
            daily_seed["metadata"]["designer"] = {"x": 260, "y": 0}
        repeater_index = top_level_ids.index(90)
        blueprint["flow"].insert(repeater_index + 1, daily_seed)

    modules = {module["id"]: module for module in walk_flows(blueprint["flow"])}

    modules[20]["filter"]["conditions"] = [
        [{"a": "{{1.body[1].status}}", "b": "persisted", "o": "text:equal"}],
        [{"a": "{{1.body[1].status}}", "b": "asset_resolution_pending", "o": "text:equal"}],
    ]
    if 30 in modules:
        modules[31]["filter"] = copy.deepcopy(modules[30]["filter"])
        remove_module(blueprint["flow"], 30)
    modules[31]["mapper"]["body"] = (
        '{"story_record_status":"{{1.body[1].status}}","story":{{1.body[1].story_payload}},'
        '"scene_asset_rows":[],"development_visibility":"manual_review_without_publishing","render_revision":23,'
        '"render_options":{"quality":"high","cache":false,"dialogue_mode":"speech_bubbles_only"},'
        '"background_audio":{"enabled":true,"music_mode":"ORIGINAL_SAFE","asset_id":"music:v5:soft-lofi-piano-mastered-cc0",'
        '"asset_status":"approved","storage_bucket":"audio-private",'
        '"storage_path":"music/v5/soft-lofi-piano-mastered-cc0.mp3",'
        '"volume":0.12,"rights_confirmed":true},'
        '"sprite_motion":{"enabled":true,"mode":"planar_layered_v4","background_mode":"scene_plate_v2",'
        '"sequence_by_scene":{"scene_1":"moki_walk","scene_2":"luma_wait_wave","scene_3":"couple_hug"},'
        '"background_by_scene":{"scene_1":"apartment_entrance","scene_2":"apartment_entrance","scene_3":"living_room"}},'
        '"sound_cues":[],"webhook":{"strategy":"none"}}'
    )
    modules[35]["mapper"]["url"] = "/functions/v1/apply-production-v4"
    modules[35]["mapper"]["body"] = (
        '{"contract_version":"8.0","production_contract":"normalized_geometry_30fps_private_assets_v8",'
        '"story_id":"{{1.body[1].story_id}}","base_movie":{{31.body.movie}}}'
    )
    modules[33]["mapper"].pop("body", None)
    # The HTTP module's jsonString input must receive serialized JSON. Mapping
    # the collection directly can fall back to provider defaults; explicitly
    # set and serialize fps at the final boundary so JSON2Video receives 30.
    modules[33]["mapper"]["jsonStringBodyContent"] = '{{toJSON(setProperty(35.body.movie; "fps"; 30))}}'

    modules[44]["mapper"]["bucketID"] = "renders-private"
    modules = {module["id"]: module for module in walk_flows(blueprint["flow"])}
    verifier = modules.get(114)
    if verifier is None:
        verifier = copy.deepcopy(modules[35])
        verifier["id"] = 114
        verifier.pop("filter", None)
        if "designer" in verifier.get("metadata", {}):
            verifier["metadata"]["designer"]["x"] = verifier["metadata"]["designer"].get("x", 0) + 220
        if not insert_after(blueprint["flow"], 44, verifier):
            raise SystemExit("module 44 not found")
    verifier["mapper"]["url"] = "/functions/v1/verify-render-output-v1"
    verifier["mapper"]["method"] = "POST"
    verifier["mapper"]["body"] = (
        '{"storage_bucket":"renders-private",'
        '"storage_path":"stories/{{40.body[1].story_id}}/renders/{{40.body[1].render_job_id}}.mp4",'
        '"expected_fps":[30,60],"expected_duration_seconds":{{1.body[1].duration_seconds}}}'
    )
    modules[45]["mapper"]["body"] = (
        '{"p_render_job_id":"{{40.body[1].render_job_id}}","p_provider_status":"done",'
        '"p_output_asset_key":"render:{{40.body[1].render_job_id}}:r1",'
        '"p_storage_bucket":"renders-private",'
        '"p_storage_path":"stories/{{40.body[1].story_id}}/renders/{{40.body[1].render_job_id}}.mp4",'
        '"p_public_url":null,"p_mime_type":"video/mp4",'
        '"p_sha256":"{{sha256(43.data; \\"hex\\")}}","p_byte_size":{{length(43.data)}},'
        '"p_width_px":1080,"p_height_px":1920,"p_duration_seconds":{{1.body[1].duration_seconds}},'
        '"p_qa_summary":{"provider_status":"done","source":"json2video_authenticated_poll",'
        '"access":"private_signed_url","container_fps_verified":true,'
        '"actual_fps":{{114.body.actual_fps}},"requested_fps":30},"p_output_revision":1}'
    )
    # Provider completion proves only that a file exists. Visual quality,
    # continuous motion and the final mix still require the review gate.
    remove_module(blueprint["flow"], 46)
    if 93 in modules:
        notes = modules[93]["mapper"]["object"].get("p_notes", "")
        notes = notes.replace("exactly 3 scenes and 24 seconds", "exactly 3 scenes and 12 seconds")
        notes = notes.replace("continuous simple motion", "planar layered character motion")
        modules[93]["mapper"]["object"]["p_notes"] = notes

    blueprint["name"] = "Moki & Luma — Pipeline Worker v8"
    # scenarios_get returns these convenience fields, but scenarios_update's
    # blueprint schema accepts only name, flow and metadata.
    blueprint.pop("scheduling", None)
    blueprint.pop("interface", None)
    payload = {
        "jsonrpc": "2.0",
        "id": 1001,
        "method": "tools/call",
        "params": {
            "name": "scenarios_update",
            "arguments": {
                "scenarioId": scenario["id"],
                "description": "Daily 12:00 private-review pipeline: 12-second 30-fps normalized motion, mastered audio and 3x-QA Foley; no public publishing.",
                "scheduling": {"type": "daily", "time": "12:00"},
                "blueprint": blueprint,
                "confirmed": True,
            },
        },
    }
    args.destination.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
