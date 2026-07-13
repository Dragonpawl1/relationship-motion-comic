#!/usr/bin/env python3
"""Static repository validation for the WP07 Supabase data model.

This validator does not connect to Supabase. It confirms that the repository
contains one coherent WP07 schema contract before database application.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = REPO_ROOT / "sql" / "schema.sql"
DATABASE_CONFIG_PATH = REPO_ROOT / "config" / "database-config.json"
CANONICAL_SEED_PATH = REPO_ROOT / "sql" / "seed_canonical_assets.sql"
VERIFY_PATH = REPO_ROOT / "sql" / "verify_wp07.sql"
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "contract-validation.yml"

REQUIRED_TABLES = (
    "idempotency_keys",
    "story_status_transitions",
    "stories",
    "scenes",
    "generation_runs",
    "validation_results",
    "story_fingerprints",
    "assets",
    "scene_assets",
    "render_jobs",
    "render_outputs",
    "approval_decisions",
    "publish_jobs",
    "platform_posts",
    "workflow_errors",
)

REQUIRED_VIEWS = (
    "current_approval_decisions",
    "story_pipeline_overview",
)

REQUIRED_FUNCTIONS = (
    "claim_idempotency_key",
    "complete_idempotency_key",
    "assert_story_persistence_ready",
    "guard_story_status_transition",
    "guard_immutable_asset_identity",
    "guard_approval_decision",
    "guard_publish_job",
    "guard_platform_post",
)

REQUIRED_UNIQUE_INDEXES = (
    "render_jobs_one_active_revision_idx",
    "render_outputs_one_selected_per_job_idx",
    "publish_jobs_one_active_revision_idx",
    "scene_assets_one_selected_primary_idx",
)

REQUIRED_CANONICAL_VALUES = (
    "plain_chubby_comic_v2",
    "cat_moki_01",
    "fox_luma_01",
    "ref_moki_standard_v2",
    "ref_luma_standard_v2",
    "ref_couple_scale_v2",
)

FORBIDDEN_ACTIVE_VALUES = (
    "approved_public",
    "live_public",
    "public_publishing_allowed true",
)


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def require(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def main() -> int:
    for path in (
        SCHEMA_PATH,
        DATABASE_CONFIG_PATH,
        CANONICAL_SEED_PATH,
        VERIFY_PATH,
        WORKFLOW_PATH,
    ):
        require(path.exists(), f"missing required file: {path.relative_to(REPO_ROOT)}")

    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    seed = CANONICAL_SEED_PATH.read_text(encoding="utf-8")
    verify = VERIFY_PATH.read_text(encoding="utf-8")
    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
    config = json.loads(DATABASE_CONFIG_PATH.read_text(encoding="utf-8"))

    require("Status: not configured" not in schema, "schema placeholder is still active")
    require("begin;" in schema.lower() and "commit;" in schema.lower(), "schema must be transactional")
    require("create extension if not exists pgcrypto" in schema.lower(), "pgcrypto extension is missing")

    for table in REQUIRED_TABLES:
        require(
            re.search(rf"create\s+table\s+public\.{re.escape(table)}\b", schema, re.IGNORECASE) is not None,
            f"missing table: {table}",
        )
        require(
            re.search(rf"alter\s+table\s+public\.{re.escape(table)}\s+enable\s+row\s+level\s+security", schema, re.IGNORECASE) is not None,
            f"RLS is not enabled for table: {table}",
        )

    for view in REQUIRED_VIEWS:
        require(f"view public.{view}" in schema.lower(), f"missing view: {view}")

    for function in REQUIRED_FUNCTIONS:
        require(f"function public.{function}" in schema.lower(), f"missing function: {function}")

    for index in REQUIRED_UNIQUE_INDEXES:
        require(f"unique index {index}" in schema.lower(), f"missing unique index: {index}")

    for value in REQUIRED_CANONICAL_VALUES:
        require(value in schema, f"canonical value missing from schema: {value}")

    schema_lower = schema.lower()
    for forbidden in FORBIDDEN_ACTIVE_VALUES:
        require(forbidden not in schema_lower, f"forbidden public state found: {forbidden}")

    require("create policy" in schema_lower, "no RLS policies were created")
    require("to anon" not in schema_lower, "anon policy or grant detected")
    require("PRIVATE_TEST_APPROVAL_REQUIRED" in schema, "publishing approval guard is missing")
    require("APPROVED_ASSET_STORAGE_IDENTITY_IMMUTABLE" in schema, "asset immutability guard is missing")
    require("SCENE_COUNT_MISMATCH" in schema, "story persistence scene-count guard is missing")
    require("DURATION_TOTAL_MISMATCH" in schema, "story persistence duration guard is missing")
    require("RESOLUTION_SCENE_MISSING" in schema, "story persistence resolution guard is missing")

    require(config["status"] == "completed_schema_not_applied", "database config status is incorrect")
    require(config["deployment_status"] == "not_applied_to_supabase", "deployment status must remain explicit")
    require(config["publishing_gate"]["public_publishing_allowed"] is False, "public publishing must remain disabled")
    require(config["tables"] == list(REQUIRED_TABLES), "database config table order or content drifted")

    for value in REQUIRED_CANONICAL_VALUES[3:]:
        require(value in seed, f"canonical seed missing reference: {value}")

    require("rollback;" in verify.lower(), "verification script must roll back test records")
    require("validation_layers(validation_layer)" in verify, "validation-layer enumeration is not explicitly aliased")
    require("PRIVATE_TEST_APPROVAL_REQUIRED" in verify, "verification script does not test the publishing gate")
    require("assert_story_persistence_ready" in schema, "persistence assertion function missing")

    require("postgres:15" in workflow, "PostgreSQL 15 service is missing from CI")
    require("psql -v ON_ERROR_STOP=1 -f sql/schema.sql" in workflow, "CI does not apply the WP07 schema")
    require("psql -v ON_ERROR_STOP=1 -f sql/seed_canonical_assets.sql" in workflow, "CI does not apply canonical asset seed")
    require("psql -v ON_ERROR_STOP=1 -f sql/verify_wp07.sql" in workflow, "CI does not run transactional verification")

    print("PASS: WP07 static data-model contract is internally consistent")
    print("NOTE: target Supabase deployment remains a separate controlled step")
    return 0


if __name__ == "__main__":
    sys.exit(main())
