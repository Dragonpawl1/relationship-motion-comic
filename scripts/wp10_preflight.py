#!/usr/bin/env python3
"""Run non-network WP10 readiness checks without exposing secret values."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]

CONFIG_PATH = REPO_ROOT / "config" / "wp10-preflight-config.json"
DATABASE_CONFIG_PATH = REPO_ROOT / "config" / "database-config.json"
MAKE_CONFIG_PATH = REPO_ROOT / "config" / "make-automation-config.json"
RENDER_CONFIG_PATH = REPO_ROOT / "config" / "render-engine-config.json"
CHANNEL_CONFIG_PATH = REPO_ROOT / "config" / "channel-config.json"
RUNTIME_SQL_PATH = REPO_ROOT / "sql" / "wp09_runtime_bindings.sql"
APPLY_SCRIPT_PATH = REPO_ROOT / "scripts" / "apply_supabase_contract.sh"

REQUIRED_FILES = (
    REPO_ROOT / "sql" / "schema.sql",
    REPO_ROOT / "sql" / "seed_canonical_assets.sql",
    RUNTIME_SQL_PATH,
    REPO_ROOT / "sql" / "verify_wp07.sql",
    REPO_ROOT / "sql" / "verify_wp09_runtime_bindings.sql",
    REPO_ROOT / "automation" / "make" / "wp09-scenario-spec.json",
    REPO_ROOT / "automation" / "make" / "request-templates.json",
    REPO_ROOT / "schemas" / "workflow-trigger.schema.json",
    REPO_ROOT / "schemas" / "render-status-callback.schema.json",
    REPO_ROOT / "renderers" / "json2video" / "build_render_payload.py",
    APPLY_SCRIPT_PATH,
)

SECRET_LITERAL_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bsb_secret_[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\."),
    re.compile(r"postgres(?:ql)?://[^\s'\"]+:[^\s'\"]+@", re.IGNORECASE),
)


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise RuntimeError(f"missing required file: {path.relative_to(REPO_ROOT)}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"invalid JSON in {path.relative_to(REPO_ROOT)}: {exc}") from exc
    if not isinstance(value, dict):
        raise RuntimeError(f"{path.relative_to(REPO_ROOT)} must contain a JSON object")
    return value


def assert_condition(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def check_static_contract() -> tuple[list[str], list[str]]:
    errors: list[str] = []
    notes: list[str] = []

    for path in REQUIRED_FILES:
        assert_condition(path.exists(), f"missing file: {path.relative_to(REPO_ROOT)}", errors)

    preflight = load_json(CONFIG_PATH)
    database = load_json(DATABASE_CONFIG_PATH)
    make = load_json(MAKE_CONFIG_PATH)
    render = load_json(RENDER_CONFIG_PATH)
    channel = load_json(CHANNEL_CONFIG_PATH)

    assert_condition(preflight.get("status") == "prepared_not_executed", "WP10 status drifted", errors)
    assert_condition(preflight.get("execution_status") == "not_started", "WP10 falsely claims execution", errors)
    assert_condition(preflight.get("public_publishing_allowed") is False, "WP10 public publishing enabled", errors)
    assert_condition(
        preflight.get("default_test_visibility") == "manual_review_without_publishing",
        "WP10 default visibility is not the safest mode",
        errors,
    )

    live_prerequisites = preflight.get("live_prerequisites", {})
    for key, value in live_prerequisites.items():
        assert_condition(value is False, f"live prerequisite falsely marked complete: {key}", errors)

    assert_condition(database.get("deployment_status") == "not_applied_to_supabase", "database falsely claims live apply", errors)
    assert_condition(make.get("deployment_status") == "not_deployed_to_make", "Make falsely claims deployment", errors)
    assert_condition(render.get("output_requirements", {}).get("public_publishing_allowed") is False, "render config enables public publishing", errors)
    assert_condition(channel.get("publishing_safety", {}).get("public_publishing_allowed") is False, "channel config enables public publishing", errors)

    runtime_sql = RUNTIME_SQL_PATH.read_text(encoding="utf-8")
    assert_condition("persist_generated_story_bundle" in runtime_sql, "story persistence RPC missing", errors)
    assert_condition("finalize_render_output_bundle" in runtime_sql, "render finalization RPC missing", errors)
    assert_condition("to service_role" in runtime_sql.lower(), "runtime RPC service-role grant missing", errors)

    apply_script = APPLY_SCRIPT_PATH.read_text(encoding="utf-8")
    assert_condition("APPLY_MOKI_LUMA_CONTRACT" in apply_script, "explicit live apply confirmation missing", errors)
    assert_condition("--full" in apply_script, "full deployment mode missing", errors)
    assert_condition("--bindings-only" in apply_script, "bindings-only mode missing", errors)
    assert_condition("--verify-only" in apply_script, "verify-only mode missing", errors)
    assert_condition("--check" in apply_script, "read-only check mode missing", errors)
    assert_condition("set -euo pipefail" in apply_script, "strict shell mode missing", errors)

    scanned_paths = (
        CONFIG_PATH,
        APPLY_SCRIPT_PATH,
        REPO_ROOT / "docs" / "wp10-private-e2e-runbook.md",
    )
    for path in scanned_paths:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for pattern in SECRET_LITERAL_PATTERNS:
            assert_condition(
                pattern.search(text) is None,
                f"possible literal secret detected in {path.relative_to(REPO_ROOT)}",
                errors,
            )

    notes.append("Static repository contracts are checked without network or provider calls.")
    notes.append("Live prerequisite flags remain false until the operator records verified evidence.")
    return errors, notes


def check_environment(scope: str) -> tuple[list[str], list[str]]:
    preflight = load_json(CONFIG_PATH)
    groups = preflight["required_environment_names"]

    selected_groups: list[str]
    if scope == "all":
        selected_groups = list(groups)
    elif scope == "database":
        selected_groups = ["database_apply"]
    elif scope == "make":
        selected_groups = ["make_runtime", "test_client"]
    else:
        raise RuntimeError(f"unsupported environment scope: {scope}")

    missing: list[str] = []
    present: list[str] = []
    for group in selected_groups:
        for name in groups[group]:
            if os.environ.get(name):
                present.append(name)
            else:
                missing.append(name)

    notes = [f"present environment variable: {name}" for name in sorted(set(present))]
    errors = [f"missing environment variable: {name}" for name in sorted(set(missing))]

    if scope in {"database", "all"}:
        if shutil.which("psql"):
            notes.append("psql executable found")
        else:
            errors.append("psql executable not found")

    return errors, notes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-env",
        choices=("database", "make", "all"),
        help="Check only whether required variable names are present; values are never printed.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit a machine-readable result.",
    )
    args = parser.parse_args()

    errors, notes = check_static_contract()
    if args.check_env:
        env_errors, env_notes = check_environment(args.check_env)
        errors.extend(env_errors)
        notes.extend(env_notes)

    result = {
        "status": "pass" if not errors else "fail",
        "live_calls_performed": False,
        "errors": errors,
        "notes": notes,
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for note in notes:
            print(f"NOTE: {note}")
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"WP10 PREFLIGHT: {result['status'].upper()}")

    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
