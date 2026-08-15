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


source = Path("/tmp/worker.json")
assert source.exists(), "read-only live worker export is required for this contract test"
with tempfile.TemporaryDirectory() as directory:
    destination = Path(directory) / "worker-v4.json"
    subprocess.run(["python", "scripts/prepare_make_worker_v4.py", str(source), str(destination)], check=True)
    payload = json.loads(destination.read_text())

blueprint = payload["params"]["arguments"]["blueprint"]
modules = {module["id"]: module for module in walk(blueprint["flow"])}
assert blueprint["scheduling"] == {"type": "daily", "time": "12:00"}
assert [module["id"] for module in blueprint["flow"]][:3] == [90, 92, 91]
assert modules[92]["mapper"]["url"] == "/rest/v1/rpc/seed_daily_story_v4"
assert modules[112]["mapper"]["url"] == "/rest/v1/rpc/resolve_production_assets_v4"

creative = json.loads(modules[14]["mapper"]["jsonStringBodyContent"])
assert creative["text"]["format"]["schema"]["properties"]["archetype_id"]["enum"] == ["waiting_by_the_door"]
assert "exactly 12 seconds" in creative["input"][1]["content"]
assert modules[31]["mapper"]["body"].count('"enabled":true') >= 2
assert '"scene_2":"luma_wait_wave"' in modules[31]["mapper"]["body"]
assert modules[35]["mapper"]["url"] == "/functions/v1/apply-production-v4"
assert '"review_stage":"automated_preflight"' in modules[46]["mapper"]["body"]

print("prepare-make-worker-v4: PASS")
