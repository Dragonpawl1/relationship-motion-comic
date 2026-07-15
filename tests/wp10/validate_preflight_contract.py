#!/usr/bin/env python3
"""Validate the WP10 private E2E preflight contract without live calls."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = REPO_ROOT / "config" / "wp10-preflight-config.json"
PREFLIGHT_SCRIPT_PATH = REPO_ROOT / "scripts" / "wp10_preflight.py"
APPLY_SCRIPT_PATH = REPO_ROOT / "scripts" / "apply_supabase_contract.sh"
RUNBOOK_PATH = REPO_ROOT / "docs" / "wp10-private-e2e-runbook.md"
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "contract-validation.yml"

REQUIRED_STAGE_IDS = [
    "database_deployment",
    "make_dry_run_ingestion",
    "structured_story_generation",
    "approved_asset_gate",
    "private_render",
    "manual_quality_review",
    "optional_private_publish",
]

ALLOWED_VISIBILITY = {
    "manual_review_without_publishing",
    "private",
    "unlisted",
}

SECRET_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bsb_secret_[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\."),
    re.compile(r"postgres(?:ql)?://[^\s'\"]+:[^\s'\"]+@", re.IGNORECASE),
)


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def require(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        fail(f"missing required file: {path.relative_to(REPO_ROOT)}")
        raise AssertionError from exc
    except json.JSONDecodeError as exc:
        fail(f"invalid JSON in {path.relative_to(REPO_ROOT)}: {exc}")
        raise AssertionError from exc
    require(isinstance(value, dict), f"{path.relative_to(REPO_ROOT)} must contain an object")
    return value


def main() -> int:
    for path in (
        CONFIG_PATH,
        PREFLIGHT_SCRIPT_PATH,
        APPLY_SCRIPT_PATH,
        RUNBOOK_PATH,
        WORKFLOW_PATH,
    ):
        require(path.exists(), f"missing required file: {path.relative_to(REPO_ROOT)}")

    config = load_json(CONFIG_PATH)
    preflight_script = PREFLIGHT_SCRIPT_PATH.read_text(encoding="utf-8")
    apply_script = APPLY_SCRIPT_PATH.read_text(encoding="utf-8")
    runbook = RUNBOOK_PATH.read_text(encoding="utf-8")
    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")

    require(config["status"] == "prepared_not_executed", "WP10 status drifted")
    require(config["execution_status"] == "not_started", "WP10 falsely claims execution")
    require(config["public_publishing_allowed"] is False, "public publishing enabled")
    require(config["default_test_visibility"] == "manual_review_without_publishing", "unsafe default visibility")
    require(set(config["allowed_test_visibility"]) == ALLOWED_VISIBILITY, "test visibility set drifted")

    prerequisites = config["live_prerequisites"]
    require(prerequisites, "live prerequisite map missing")
    for name, completed in prerequisites.items():
        require(completed is False, f"live prerequisite falsely completed: {name}")

    stages = config["test_stages"]
    require([stage["stage"] for stage in stages] == list(range(1, 8)), "WP10 stage numbering drifted")
    require([stage["id"] for stage in stages] == REQUIRED_STAGE_IDS, "WP10 stage sequence drifted")

    require(config["automation"]["automatic_activation_allowed"] is False, "automatic activation enabled")
    require(config["automation"]["automatic_publication_allowed"] is False, "automatic publication enabled")
    require(config["automation"]["manual_stage_confirmation_required"] is True, "manual stage confirmation disabled")

    hard_stops = set(config["hard_stop_conditions"])
    require("any_public_publish_route_or_state" in hard_stops, "public route hard stop missing")
    require("missing_or_unapproved_scene_asset" in hard_stops, "approved-asset hard stop missing")
    require("duplicate_provider_submission_risk" in hard_stops, "duplicate-provider hard stop missing")

    acceptance = set(config["acceptance_criteria"])
    require("no_public_publish_action_occurs" in acceptance, "no-public-publish acceptance criterion missing")
    require(
        "duplicate_render_callback_does_not_create_a_second_output" in acceptance,
        "duplicate callback criterion missing",
    )

    require("set -euo pipefail" in apply_script, "deployment script strict mode missing")
    require("APPLY_MOKI_LUMA_CONTRACT" in apply_script, "explicit confirmation token missing")
    require("--check" in apply_script, "read-only deployment check mode missing")
    require("--full" in apply_script, "full apply mode missing")
    require("--bindings-only" in apply_script, "bindings-only mode missing")
    require("--verify-only" in apply_script, "verification-only mode missing")
    require("to_regclass('public.stories')" in apply_script, "existing schema safety check missing")
    require("sql/wp09_runtime_bindings.sql" in apply_script, "runtime binding migration missing")
    require("sql/verify_wp09_runtime_bindings.sql" in apply_script, "runtime binding verification missing")
    require("set -x" not in apply_script, "deployment script could echo secrets")

    require("live_calls_performed" in preflight_script, "preflight live-call disclosure missing")
    require("False" in preflight_script, "preflight does not declare no live calls")
    require("--check-env" in preflight_script, "environment-name check missing")
    require("print(os.environ" not in preflight_script, "preflight may print environment values")
    require("requests" not in preflight_script, "preflight unexpectedly imports network client")
    require("urllib" not in preflight_script, "preflight unexpectedly imports network client")

    required_runbook_tokens = (
        "manual_review_without_publishing",
        "persist_generated_story_bundle",
        "finalize_render_output_bundle",
        "approved_private_test",
        "duplicate",
        "public visibility",
        "1080 × 1920",
        "22 and 32 seconds",
    )
    for token in required_runbook_tokens:
        require(token in runbook, f"runbook requirement missing: {token}")

    require("wp10-preflight-contract:" in workflow, "WP10 CI job missing")
    require(
        "python tests/wp10/validate_preflight_contract.py" in workflow,
        "WP10 validator is not executed in CI",
    )
    require("python scripts/wp10_preflight.py --json" in workflow, "WP10 preflight utility is not exercised in CI")

    for path, text in (
        (CONFIG_PATH, CONFIG_PATH.read_text(encoding="utf-8")),
        (PREFLIGHT_SCRIPT_PATH, preflight_script),
        (APPLY_SCRIPT_PATH, apply_script),
        (RUNBOOK_PATH, runbook),
    ):
        for pattern in SECRET_PATTERNS:
            require(
                pattern.search(text) is None,
                f"possible literal secret in {path.relative_to(REPO_ROOT)}",
            )

    print("PASS: WP10 private E2E preflight contract and deployment guards validate")
    print("NOTE: no live Supabase, Make, OpenAI, JSON2Video, Zernio, or platform call was performed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
