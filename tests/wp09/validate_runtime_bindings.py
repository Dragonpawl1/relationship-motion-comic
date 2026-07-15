#!/usr/bin/env python3
"""Validate WP09 atomic Supabase runtime bindings without external calls."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = REPO_ROOT / "config" / "runtime-bindings-config.json"
MIGRATION_PATH = REPO_ROOT / "sql" / "wp09_runtime_bindings.sql"
VERIFICATION_PATH = REPO_ROOT / "sql" / "verify_wp09_runtime_bindings.sql"
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "contract-validation.yml"

REQUIRED_FUNCTIONS = {
    "persist_generated_story_bundle",
    "finalize_render_output_bundle",
}

FORBIDDEN_PUBLISHING_TOKENS = {
    "public_publish",
    "zernio",
    "tiktok",
    "instagram_reels",
    "youtube_shorts",
}


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def require(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"missing required file: {path.relative_to(REPO_ROOT)}")
    except json.JSONDecodeError as exc:
        fail(f"invalid JSON in {path.relative_to(REPO_ROOT)}: {exc}")
    require(isinstance(value, dict), f"{path.relative_to(REPO_ROOT)} must contain an object")
    return value


def load_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        fail(f"missing required file: {path.relative_to(REPO_ROOT)}")
    raise AssertionError


def validate_config(config: dict[str, Any]) -> None:
    require(config.get("status") == "completed_sql_not_applied", "runtime binding status drifted")
    require(
        config.get("deployment_status") == "not_applied_to_live_supabase",
        "live Supabase deployment is falsely claimed",
    )
    require(config.get("migration_path") == "sql/wp09_runtime_bindings.sql", "migration path drifted")
    require(
        config.get("verification_path") == "sql/verify_wp09_runtime_bindings.sql",
        "verification path drifted",
    )

    functions = config.get("functions")
    require(isinstance(functions, dict), "functions config missing")
    require(set(functions) == REQUIRED_FUNCTIONS, "runtime function set drifted")

    story_binding = functions["persist_generated_story_bundle"]
    render_binding = functions["finalize_render_output_bundle"]
    require(
        story_binding.get("final_story_status") == "persisted",
        "story binding final status drifted",
    )
    require(
        render_binding.get("final_story_status") == "pending_review",
        "render binding final status drifted",
    )
    require(
        render_binding.get("duplicate_finalization_behavior")
        == "return_existing_output_without_duplicate_rows",
        "duplicate render finalization guard missing",
    )

    prerequisites = config.get("runtime_prerequisites", {})
    require(prerequisites.get("runtime_activation_allowed") is False, "runtime activation enabled")
    require(config.get("public_publishing_allowed") is False, "public publishing enabled")


def validate_migration(sql: str) -> None:
    lowered = sql.lower()
    for function_name in REQUIRED_FUNCTIONS:
        require(
            f"create or replace function public.{function_name}" in lowered,
            f"missing SQL function {function_name}",
        )
        require(
            f"grant execute on function public.{function_name}" in lowered,
            f"service-role grant missing for {function_name}",
        )
        require(
            f"revoke execute on function public.{function_name}" in lowered,
            f"public execution revoke missing for {function_name}",
        )

    require(lowered.count("security definer") >= 2, "runtime functions are not security definer")
    require("perform public.complete_idempotency_key" in lowered, "idempotency completion missing")
    require("status = 'persisted'" in lowered, "persisted story transition missing")
    require("status = 'pending_review'" in lowered, "pending-review transition missing")
    require("duplicate_finalization" in lowered, "duplicate finalization response missing")
    require("insert into public.approval_decisions" in lowered, "manual review handoff missing")

    for token in FORBIDDEN_PUBLISHING_TOKENS:
        require(token not in lowered, f"publishing token present in runtime migration: {token}")


def validate_verification(sql: str) -> None:
    lowered = sql.lower()
    require(lowered.lstrip().startswith("-- moki & luma"), "verification header missing")
    require("begin;" in lowered and "rollback;" in lowered, "verification must roll back")
    require("public.persist_generated_story_bundle" in lowered, "story binding is not tested")
    require("public.finalize_render_output_bundle" in lowered, "render binding is not tested")
    require(
        lowered.count("public.finalize_render_output_bundle") >= 2,
        "duplicate render finalization is not tested",
    )
    require("wp09_verify_render_output_duplicated" in lowered, "duplicate output assertion missing")
    require("wp09_verify_pending_review_duplicated" in lowered, "review duplication assertion missing")


def validate_workflow(workflow: str) -> None:
    require("Apply WP09 atomic runtime bindings" in workflow, "workflow does not apply runtime bindings")
    require(
        "Run transactional WP09 runtime binding verification" in workflow,
        "workflow does not verify runtime bindings",
    )


def main() -> int:
    config = load_json(CONFIG_PATH)
    migration = load_text(MIGRATION_PATH)
    verification = load_text(VERIFICATION_PATH)
    workflow = load_text(WORKFLOW_PATH)

    validate_config(config)
    validate_migration(migration)
    validate_verification(verification)
    validate_workflow(workflow)

    print("PASS: WP09 atomic runtime binding files and deployment guards validate")
    print("NOTE: no live Supabase migration or Make execution was performed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
