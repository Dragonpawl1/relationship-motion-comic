#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path


def walk(flow: list[dict]):
    for module in flow:
        yield module
        for route in module.get("routes", []):
            yield from walk(route.get("flow", []))


def find_flow_containing(flow: list[dict], target_id: int) -> list[dict] | None:
    if any(candidate.get("id") == target_id for candidate in flow):
        return flow
    for candidate in flow:
        for route in candidate.get("routes", []):
            found = find_flow_containing(route.get("flow", []), target_id)
            if found is not None:
                return found
    return None


source = Path("/tmp/worker.json")
assert source.exists(), "read-only live worker export is required for this contract test"
with tempfile.TemporaryDirectory() as directory:
    destination = Path(directory) / "worker-v4.json"
    subprocess.run(["python", "scripts/prepare_make_worker_v4.py", str(source), str(destination)], check=True)
    payload = json.loads(destination.read_text())

blueprint = payload["params"]["arguments"]["blueprint"]
modules = {module["id"]: module for module in walk(blueprint["flow"])}
assert payload["params"]["arguments"]["scheduling"] == {"type": "daily", "time": "12:00"}
assert [module["id"] for module in blueprint["flow"]][:3] == [90, 92, 91]
assert modules[92]["mapper"]["url"] == "/rest/v1/rpc/seed_daily_story_v5"
assert modules[112]["mapper"]["url"] == "/rest/v1/rpc/resolve_production_assets_v4"
assert modules[113]["mapper"]["body"] == '{"status":"assets_ready"}'
assert all(module_id not in modules for module_id in (30, 46, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 96, 97, 98, 99, 100, 120, 121))
assert modules[31]["filter"]["name"] == "Private Edge render preparation"
assert '"scene_asset_rows":[]' in modules[31]["mapper"]["body"]
assert '"render_revision":30' in modules[31]["mapper"]["body"]
assert '"cache":false' in modules[31]["mapper"]["body"]
assert '"asset_id":"music:v5:soft-lofi-piano-mastered-cc0"' in modules[31]["mapper"]["body"]
assert '"storage_bucket":"audio-private"' in modules[31]["mapper"]["body"]
assert '"storage_path":"music/v5/soft-lofi-piano-mastered-cc0.mp3"' in modules[31]["mapper"]["body"]
assert "/audio-public/" not in modules[31]["mapper"]["body"]
assert '"contract_version":"13.0"' in modules[35]["mapper"]["body"]
assert '"production_contract":"five_profile_rotation_end_to_end_60fps_private_assets_v13"' in modules[35]["mapper"]["body"]
assert next(item["value"] for item in modules[1]["mapper"]["qs"] if item["key"] == "status").startswith("in.(draft_request,validation_failed,")
assert next(item["value"] for item in modules[1]["mapper"]["qs"] if item["key"] == "make_scenario_version") == "eq.make_daily_v5"
assert next(item["value"] for item in modules[1]["mapper"]["qs"] if item["key"] == "order") == "status.desc,updated_at.asc"

creative = json.loads(modules[14]["mapper"]["jsonStringBodyContent"])
assert creative["text"]["format"]["schema"]["properties"]["archetype_id"]["enum"] == [
    "{{1.body[1].story_payload.requested_content.archetype_id}}"
]
assert "Five production profiles rotate" in creative["input"][0]["content"]
assert "Return archetype_id exactly as requested" in creative["input"][1]["content"]
assert "exactly 12 seconds" in creative["input"][1]["content"]
assert "Every dialogue speaker must be on_screen" in creative["input"][1]["content"]
assert "scene 1 contains only Moki on_screen and only Moki may speak" in creative["input"][0]["content"]
assert "scene 2 contains only Luma on_screen and only Luma may speak" in creative["input"][1]["content"]
assert 110 not in modules
registration = json.loads(modules[111]["mapper"]["body"])
action_plan = registration["p_plan_payload"]
assert registration["p_provider"] == "make"
assert registration["p_model"] == "deterministic-plan-v4"
assert action_plan["story_id"] == "{{1.body[1].story_id}}"
assert [scene["scene_id"] for scene in action_plan["scenes"]] == ["scene_1", "scene_2", "scene_3"]
assert [scene["major_action_count"] for scene in action_plan["scenes"]] == [2, 2, 3]
assert all(scene["camera_mode"] == "static" for scene in action_plan["scenes"])
assert all(sum(beat["major_action"] for beat in scene["action_beats"]) >= 2 for scene in action_plan["scenes"])
assert [condition[0]["b"] for condition in modules[20]["filter"]["conditions"]] == ["persisted", "asset_resolution_pending"]
assert modules[31]["mapper"]["body"].count('"enabled":true') >= 2
assert '"scene_2":"luma_wait_wave"' in modules[31]["mapper"]["body"]
assert modules[35]["mapper"]["url"] == "/functions/v1/apply-production-v4"
assert "{{36.body.sound_effects}}" not in modules[35]["mapper"]["body"]
assert '"story_id":"{{1.body[1].story_id}}"' in modules[35]["mapper"]["body"]
assert "body" not in modules[33]["mapper"]
assert modules[33]["mapper"]["jsonStringBodyContent"] == '{{35.body.movie}}'
assert modules[44]["mapper"]["bucketID"] == "renders-private"
assert modules[114]["mapper"]["url"] == "/functions/v1/verify-render-output-v1"
assert '"expected_fps":[60]' in modules[114]["mapper"]["body"]
assert [module["id"] for module in find_flow_containing(blueprint["flow"], 44)][-3:] == [44, 114, 45]
assert '"p_storage_bucket":"renders-private"' in modules[45]["mapper"]["body"]
assert '"p_public_url":null' in modules[45]["mapper"]["body"]
assert '"p_verification_ok":{{114.body.ok}}' in modules[45]["mapper"]["body"]
assert '"p_verification_error_code":"{{114.body.error_code}}"' in modules[45]["mapper"]["body"]
assert '"container_fps_verified":true' in modules[45]["mapper"]["body"]
assert '"actual_fps":{{114.body.actual_fps}}' in modules[45]["mapper"]["body"]
assert '"requested_fps":60' in modules[45]["mapper"]["body"]
assert "renders-public" not in modules[45]["mapper"]["body"]
assert blueprint["name"] == "Moki & Luma — Pipeline Worker v10"

print("prepare-make-worker-v4: PASS")
