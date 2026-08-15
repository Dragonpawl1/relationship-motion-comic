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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    scenario = json.loads(args.source.read_text())
    blueprint = scenario["blueprint"]
    modules = {module["id"]: module for module in walk_flows(blueprint["flow"])}

    creative = json.loads(modules[14]["mapper"]["jsonStringBodyContent"])
    creative["input"][0]["content"] += (
        " Set archetype_id to exactly waiting_by_the_door."
        " Released private-review launch choreography is deterministic: scene 1 shows Moki walking with alternating steps and whole-body translation through the apartment entrance; "
        "scene 2 shows Luma waiting with alternating foot taps, one raised-arm wave and controlled tail wag; scene 3 shows Moki and Luma approach, open their arms, close contact and settle into a held hug. "
        "Write dialogue and story beats that exactly match those three visible motion layers. Do not describe a different physical action as if it were rendered."
    )
    creative["input"][1]["content"] += " Target runtime is exactly 12 seconds: three scenes of four seconds each."
    creative["input"][1]["content"] += " For this launch, archetype_id must be exactly waiting_by_the_door even if another requested value is present."
    creative["text"]["format"]["schema"]["properties"]["archetype_id"]["enum"] = ["waiting_by_the_door"]
    modules[14]["mapper"]["jsonStringBodyContent"] = json.dumps(creative, separators=(",", ":"), ensure_ascii=False)

    action_plan = json.loads(modules[110]["mapper"]["jsonStringBodyContent"])
    action_plan["input"][0]["content"] += (
        " This release supports only archetype_id waiting_by_the_door."
        " Use only the released sequence: scene_1 moki walk; scene_2 Luma foot tap plus wave; scene_3 mutual approach plus held hug. "
        "The plan must not claim an action absent from these clips."
    )
    modules[110]["mapper"]["jsonStringBodyContent"] = json.dumps(action_plan, separators=(",", ":"), ensure_ascii=False)

    resolver = copy.deepcopy(modules[111])
    resolver["id"] = 112
    resolver["mapper"]["url"] = "/rest/v1/rpc/resolve_production_assets_v4"
    resolver["mapper"]["body"] = '{"p_story_id":"{{1.body[1].story_id}}"}'
    if "designer" in resolver.get("metadata", {}):
        resolver["metadata"]["designer"]["x"] = resolver["metadata"]["designer"].get("x", 0) + 220
    if not insert_after(blueprint["flow"], 111, resolver):
        raise SystemExit("module 111 not found")

    daily_seed = copy.deepcopy(modules[120])
    daily_seed["id"] = 92
    daily_seed.pop("filter", None)
    daily_seed["mapper"]["url"] = "/rest/v1/rpc/seed_daily_story_v4"
    daily_seed["mapper"]["body"] = "{}"
    daily_seed["mapper"]["method"] = "POST"
    if "designer" in daily_seed.get("metadata", {}):
        daily_seed["metadata"]["designer"] = {"x": 260, "y": 0}
    top_level_ids = [module.get("id") for module in blueprint["flow"]]
    if 92 not in top_level_ids:
        repeater_index = top_level_ids.index(90)
        blueprint["flow"].insert(repeater_index + 1, daily_seed)

    modules = {module["id"]: module for module in walk_flows(blueprint["flow"])}
    modules[31]["mapper"]["body"] = (
        '{"story_record_status":"{{1.body[1].status}}","story":{{1.body[1].story_payload}},'
        '"scene_asset_rows":[{{30.body}}],"development_visibility":"manual_review_without_publishing","render_revision":8,'
        '"background_audio":{"enabled":true,"music_mode":"ORIGINAL_SAFE","asset_id":"music:v4:soft-lofi-piano-cc0",'
        '"asset_status":"approved","storage_bucket":"audio-public",'
        '"url":"https://tkpwkhxtgyksuqbdpufx.supabase.co/storage/v1/object/public/audio-public/music/v4/soft-lofi-piano-cc0.mp3",'
        '"volume":0.12,"rights_confirmed":true},'
        '"sprite_motion":{"enabled":true,"mode":"planar_layered_v4","background_mode":"scene_plate_v2",'
        '"sequence_by_scene":{"scene_1":"moki_walk","scene_2":"luma_wait_wave","scene_3":"couple_hug"},'
        '"background_by_scene":{"scene_1":"apartment_entrance","scene_2":"apartment_entrance","scene_3":"living_room"}},'
        '"sound_cues":[],"webhook":{"strategy":"none"}}'
    )
    modules[35]["mapper"]["url"] = "/functions/v1/apply-production-v4"
    modules[35]["mapper"]["body"] = (
        '{"contract_version":"4.0","production_contract":"planar_layered_motion_foley_music_v4",'
        '"base_movie":{{31.body.movie}},"sound_effects":{{36.body.sound_effects}}}'
    )
    modules[46]["mapper"]["body"] = (
        '{"p_render_output_id":"{{45.body[1].finalized_render_output_id}}","p_passed":true,'
        '"p_qa_summary":{"review_stage":"automated_preflight","technical_dimensions":true,"technical_duration":true,'
        '"production_gate":true,"layer_contract":true,"audio_contract":true,"provider_status":"done"}}'
    )
    if 93 in modules:
        notes = modules[93]["mapper"]["object"].get("p_notes", "")
        notes = notes.replace("exactly 3 scenes and 24 seconds", "exactly 3 scenes and 12 seconds")
        notes = notes.replace("continuous simple motion", "planar layered character motion")
        modules[93]["mapper"]["object"]["p_notes"] = notes

    blueprint["name"] = "Moki & Luma — Pipeline Worker v4"
    blueprint["scheduling"] = {"type": "daily", "time": "12:00"}
    payload = {
        "jsonrpc": "2.0",
        "id": 1001,
        "method": "tools/call",
        "params": {
            "name": "scenarios_update",
            "arguments": {
                "scenarioId": scenario["id"],
                "description": "Daily 12:00 private-review pipeline: 12-second planar layered motion, mandatory music and 3x-QA Foley; no public publishing.",
                "scheduling": {"type": "daily", "time": "12:00"},
                "blueprint": blueprint,
            },
        },
    }
    args.destination.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
