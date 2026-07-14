#!/usr/bin/env python3
"""Validate the repository-side WP09 Make automation contract without live calls."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

REPO_ROOT = Path(__file__).resolve().parents[2]

CONFIG_PATH = REPO_ROOT / "config" / "make-automation-config.json"
TRIGGER_SCHEMA_PATH = REPO_ROOT / "schemas" / "workflow-trigger.schema.json"
CALLBACK_SCHEMA_PATH = REPO_ROOT / "schemas" / "render-status-callback.schema.json"
TRIGGER_EXAMPLE_PATH = REPO_ROOT / "examples" / "workflow-trigger-example.json"
CALLBACK_EXAMPLE_PATH = REPO_ROOT / "examples" / "render-status-callback-example.json"
SCENARIO_SPEC_PATH = REPO_ROOT / "automation" / "make" / "wp09-scenario-spec.json"
REQUEST_TEMPLATES_PATH = REPO_ROOT / "automation" / "make" / "request-templates.json"
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "contract-validation.yml"

EXISTING_CONTRACT_PATHS = (
    REPO_ROOT / "schemas" / "story.schema.json",
    REPO_ROOT / "schemas" / "scene.schema.json",
    REPO_ROOT / "schemas" / "render-input.schema.json",
    REPO_ROOT / "sql" / "schema.sql",
    REPO_ROOT / "renderers" / "json2video" / "build_render_payload.py",
)

REQUIRED_SCENARIOS = {
    "wp09_ingest_story_request",
    "wp09_pipeline_worker",
    "wp09_render_callback",
}

REQUIRED_SECRET_NAMES = {
    "SUPABASE_URL",
    "SUPABASE_SERVICE_ROLE_KEY",
    "OPENAI_API_KEY",
    "JSON2VIDEO_API_KEY",
    "MAKE_INGEST_WEBHOOK_API_KEY",
    "MAKE_RENDER_CALLBACK_API_KEY",
}

ALLOWED_DEVELOPMENT_VISIBILITY = {
    "private",
    "unlisted",
    "manual_review_without_publishing",
}

PROVIDER_SIDE_EFFECT_OPERATIONS = {
    "openai_responses_post",
    "openai_image_edit_post",
    "json2video_post",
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
    except FileNotFoundError as exc:
        fail(f"missing required file: {path.relative_to(REPO_ROOT)}")
        raise AssertionError from exc
    except json.JSONDecodeError as exc:
        fail(f"invalid JSON in {path.relative_to(REPO_ROOT)}: {exc}")
        raise AssertionError from exc
    require(isinstance(value, dict), f"{path.relative_to(REPO_ROOT)} must contain an object")
    return value


def validate_example(schema: dict[str, Any], example: dict[str, Any], name: str) -> None:
    Draft202012Validator.check_schema(schema)
    errors = sorted(
        Draft202012Validator(schema).iter_errors(example),
        key=lambda error: list(error.absolute_path),
    )
    if errors:
        rendered = []
        for error in errors:
            path = ".".join(str(part) for part in error.absolute_path) or "$"
            rendered.append(f"{name} [{path}]: {error.message}")
        fail("schema validation failed:\n" + "\n".join(rendered))


def scenario_by_id(spec: dict[str, Any], scenario_id: str) -> dict[str, Any]:
    for scenario in spec["scenarios"]:
        if scenario.get("scenario_id") == scenario_id:
            return scenario
    fail(f"missing scenario: {scenario_id}")
    raise AssertionError


def module_index(scenario: dict[str, Any]) -> dict[str, int]:
    modules = scenario.get("sequence")
    require(isinstance(modules, list) and modules, f"{scenario['scenario_id']} has no modules")
    ids = [module.get("module_id") for module in modules]
    require(len(ids) == len(set(ids)), f"{scenario['scenario_id']} contains duplicate module IDs")
    return {module_id: index for index, module_id in enumerate(ids)}


def validate_idempotency_order(spec: dict[str, Any]) -> None:
    for scenario in spec["scenarios"]:
        indexes = module_index(scenario)
        for module in scenario["sequence"]:
            if module.get("operation") not in PROVIDER_SIDE_EFFECT_OPERATIONS:
                continue
            require(module.get("external_side_effect") is True, f"{module['module_id']} side effect not declared")
            claim_id = module.get("idempotency_claim_module")
            require(isinstance(claim_id, str), f"{module['module_id']} missing idempotency claim reference")
            require(claim_id in indexes, f"{module['module_id']} references unknown claim {claim_id}")
            require(
                indexes[claim_id] < indexes[module["module_id"]],
                f"{module['module_id']} occurs before its idempotency claim",
            )


def validate_operation_identities(spec: dict[str, Any], templates: dict[str, Any]) -> None:
    worker = scenario_by_id(spec, "wp09_pipeline_worker")
    callback = scenario_by_id(spec, "wp09_render_callback")
    worker_indexes = module_index(worker)
    callback_indexes = module_index(callback)

    expected_worker_order = (
        ("WORKER_23A", "WORKER_24"),
        ("WORKER_31A", "WORKER_32"),
    )
    for identity_id, claim_id in expected_worker_order:
        require(identity_id in worker_indexes, f"missing operation identity module {identity_id}")
        require(claim_id in worker_indexes, f"missing operation claim module {claim_id}")
        require(worker_indexes[identity_id] < worker_indexes[claim_id], f"{claim_id} runs before {identity_id}")

    require("CALLBACK_03A" in callback_indexes, "callback identity derivation missing")
    require(callback_indexes["CALLBACK_03A"] < callback_indexes["CALLBACK_04"], "callback claim precedes identity derivation")

    values = templates["templates"]
    require(
        values["supabase_claim_asset_generation"]["body"]["p_request_id"] == "{{asset_operation_request_id}}",
        "asset claim does not use operation-specific request UUID",
    )
    require(
        values["supabase_claim_render"]["body"]["p_request_id"] == "{{render_operation_request_id}}",
        "render claim does not use operation-specific request UUID",
    )
    callback_claim = values["supabase_claim_render_callback"]["body"]
    require(callback_claim["p_scope"] == "workflow", "callback finalization scope conflicts with render claim")
    require(
        callback_claim["p_request_id"] == "{{callback_operation_request_id}}",
        "callback claim does not use operation-specific request UUID",
    )
    require("stable_uuid_derivation" in templates, "stable operation UUID derivation is undocumented")


def validate_render_submission(worker: dict[str, Any]) -> None:
    indexes = module_index(worker)
    submit = next(
        module for module in worker["sequence"]
        if module.get("operation") == "json2video_post"
    )
    persist = next(
        module for module in worker["sequence"]
        if module.get("action") == "persist_json2video_project_immediately"
    )
    require(submit.get("guard") == "render_job.external_job_id is null", "JSON2Video resubmit guard missing")
    require(
        persist.get("must_run_immediately_after") == submit["module_id"],
        "project persistence is not bound to the submit module",
    )
    require(
        indexes[persist["module_id"]] == indexes[submit["module_id"]] + 1,
        "project persistence must be the module immediately after submission",
    )

    gate = next(
        module for module in worker["sequence"]
        if module.get("action") == "recheck_render_asset_gate"
    )
    require(
        gate.get("guard") == "every_scene_has_one_selected_approved_primary_https_asset",
        "render asset approval gate drifted",
    )

    reuse = next(
        module for module in worker["sequence"]
        if module.get("action") == "route_existing_project"
    )
    require(
        set(reuse.get("routes", [])) == {"submit_new_project", "reuse_existing_project"},
        "existing project reuse route missing",
    )


def validate_asset_review_gate(worker: dict[str, Any], templates: dict[str, Any]) -> None:
    register = next(
        module for module in worker["sequence"]
        if module.get("action") == "register_generated_asset_for_review"
    )
    require(register.get("asset_status") == "validation_pending", "generated asset is not queued for validation")
    require(register.get("scene_asset_validation_status") == "pending", "scene asset validation is not pending")
    require(register.get("is_selected") is False, "generated asset is automatically selected")
    require(register.get("auto_approval") is False, "generated asset is automatically approved")

    image_template = templates["templates"]["openai_scene_image"]
    require(image_template.get("url") == "https://api.openai.com/v1/images/edits", "image reference endpoint invalid")
    require(image_template.get("content_type") == "multipart/form-data", "image edit request is not multipart")
    require(len(image_template.get("multipart", {}).get("image[]", [])) == 3, "canonical reference images missing")
    postconditions = image_template.get("postconditions", {})
    require(postconditions.get("auto_approve") is False, "image template enables automatic approval")
    require(postconditions.get("database_asset_status") == "validation_pending", "image template asset status invalid")
    require(postconditions.get("database_is_selected") is False, "image template selects generated assets")


def validate_atomic_bindings(spec: dict[str, Any], config: dict[str, Any]) -> None:
    requirements = spec.get("runtime_binding_requirements", {})
    bindings = requirements.get("supabase_atomic_operations", [])
    binding_ids = {binding.get("binding_id") for binding in bindings}
    require(
        binding_ids == {"persist_generated_story_bundle", "finalize_render_output_bundle"},
        "atomic Supabase binding set drifted",
    )
    require(
        requirements.get("separate_non_transactional_rest_calls_allowed") is False,
        "non-transactional persistence fallback enabled",
    )
    for binding in bindings:
        require(
            binding.get("repository_implementation_status") == "binding_specified_not_deployed",
            f"{binding.get('binding_id')} falsely claims deployment",
        )

    config_bindings = config.get("runtime_binding_requirements", {})
    require(
        config_bindings.get("persist_generated_story_bundle") == "specified_not_deployed",
        "story persistence binding status drifted",
    )
    require(
        config_bindings.get("finalize_render_output_bundle") == "specified_not_deployed",
        "render finalization binding status drifted",
    )
    require(
        config_bindings.get("non_transactional_rest_fallback_allowed") is False,
        "config enables non-transactional fallback",
    )


def validate_no_publishing_modules(spec: dict[str, Any]) -> None:
    forbidden_tokens = ("zernio", "tiktok", "instagram", "youtube", "publish_post", "social_publish")
    for scenario in spec["scenarios"]:
        for module in scenario["sequence"]:
            searchable = " ".join(
                str(module.get(key, "")).lower()
                for key in ("action", "app", "operation")
            )
            require(
                not any(token in searchable for token in forbidden_tokens),
                f"publishing module detected: {module.get('module_id')}",
            )


def validate_templates(templates: dict[str, Any]) -> None:
    values = templates.get("templates")
    require(isinstance(values, dict), "request templates object missing")

    required = {
        "supabase_claim_workflow",
        "supabase_complete_workflow",
        "supabase_insert_draft_story",
        "supabase_claim_story_generation",
        "supabase_complete_story_generation",
        "openai_story_response",
        "supabase_claim_asset_generation",
        "openai_scene_image",
        "supabase_claim_render",
        "json2video_create",
        "json2video_status",
        "supabase_claim_render_callback",
        "supabase_complete_render_callback",
    }
    require(required.issubset(values), "one or more required request templates are missing")

    story_request = values["openai_story_response"]["body"]
    output_format = story_request.get("text", {}).get("format", {})
    require(output_format.get("type") == "json_schema", "OpenAI story request is not JSON Schema mode")
    require(output_format.get("strict") is True, "OpenAI story request is not strict")
    require(output_format.get("schema") == "{{bundled_story_schema_object}}", "story schema is not resolved bundle input")

    render_request = values["json2video_create"]
    preconditions = render_request.get("preconditions", {})
    require(preconditions.get("render_job_external_job_id") is None, "render template allows existing project resubmit")
    require(preconditions.get("all_primary_image_urls_https") is True, "render template HTTPS guard missing")
    body = render_request.get("body_contract", {})
    require(body.get("resolution") == "custom", "JSON2Video resolution invalid")
    require(body.get("width") == 1080 and body.get("height") == 1920, "JSON2Video dimensions invalid")
    require(body.get("client-data", {}).get("expected_storage_bucket") == "renders-public", "render output bucket invalid")

    serialized = json.dumps(templates, ensure_ascii=False)
    literal_secret_patterns = (
        r"\bsk-[A-Za-z0-9_-]{16,}\b",
        r"\bsb_secret_[A-Za-z0-9_-]{16,}\b",
        r"\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.",
    )
    for pattern in literal_secret_patterns:
        require(re.search(pattern, serialized) is None, "literal credential-like value detected")


def main() -> int:
    for path in (
        CONFIG_PATH,
        TRIGGER_SCHEMA_PATH,
        CALLBACK_SCHEMA_PATH,
        TRIGGER_EXAMPLE_PATH,
        CALLBACK_EXAMPLE_PATH,
        SCENARIO_SPEC_PATH,
        REQUEST_TEMPLATES_PATH,
        WORKFLOW_PATH,
        *EXISTING_CONTRACT_PATHS,
    ):
        require(path.exists(), f"missing required file: {path.relative_to(REPO_ROOT)}")

    config = load_json(CONFIG_PATH)
    trigger_schema = load_json(TRIGGER_SCHEMA_PATH)
    callback_schema = load_json(CALLBACK_SCHEMA_PATH)
    trigger_example = load_json(TRIGGER_EXAMPLE_PATH)
    callback_example = load_json(CALLBACK_EXAMPLE_PATH)
    spec = load_json(SCENARIO_SPEC_PATH)
    templates = load_json(REQUEST_TEMPLATES_PATH)

    validate_example(trigger_schema, trigger_example, TRIGGER_EXAMPLE_PATH.name)
    validate_example(callback_schema, callback_example, CALLBACK_EXAMPLE_PATH.name)

    require(config["status"] == "completed_scenario_contract_not_deployed", "WP09 config status drifted")
    require(config["deployment_status"] == "not_deployed_to_make", "WP09 falsely claims deployment")
    prerequisites = config["runtime_prerequisites"]
    require(prerequisites["supabase_schema_applied"] is False, "config falsely claims Supabase application")
    require(prerequisites["make_scenarios_created"] is False, "config falsely claims Make scenario creation")
    require(prerequisites["live_activation_allowed"] is False, "live activation is enabled")

    secret_names = set(config["connection_variables"]["required_secret_values"])
    require(secret_names == REQUIRED_SECRET_NAMES, "required connection secret names drifted")
    require(config["connection_variables"]["repository_secret_values_allowed"] is False, "repository secrets enabled")

    publishing = config["publishing"]
    require(publishing["included_in_wp09"] is False, "publishing included in WP09")
    require(publishing["zernio_modules_allowed"] is False, "Zernio allowed in WP09")
    require(publishing["social_platform_modules_allowed"] is False, "social modules allowed in WP09")
    require(publishing["public_publishing_allowed"] is False, "public publishing enabled")
    require(
        set(publishing["allowed_development_visibility"]) == ALLOWED_DEVELOPMENT_VISIBILITY,
        "development visibility set drifted",
    )

    scenario_ids = {scenario.get("scenario_id") for scenario in spec.get("scenarios", [])}
    require(scenario_ids == REQUIRED_SCENARIOS, "scenario set drifted")
    require(spec["make_blueprint_import_status"] == "not_generated_account_binding_required", "blueprint status drifted")

    for scenario in spec["scenarios"]:
        require(scenario.get("enabled") is False, f"{scenario['scenario_id']} is enabled")
        require(scenario.get("sequential_processing") is True, f"{scenario['scenario_id']} is not sequential")
        require(scenario.get("maximum_errors") == 3, f"{scenario['scenario_id']} max errors drifted")
        module_index(scenario)

    worker = scenario_by_id(spec, "wp09_pipeline_worker")
    require(worker["trigger"]["interval_minutes"] == 5, "worker schedule drifted")
    require(worker["maximum_stories_per_run"] == 1, "worker concurrency drifted")

    callback = scenario_by_id(spec, "wp09_render_callback")
    terminal = next(
        module for module in callback["sequence"]
        if module.get("action") == "route_terminal_status"
    )
    require(set(terminal.get("terminal_statuses", [])) == {"done", "error", "timeout"}, "callback terminal statuses drifted")

    validate_idempotency_order(spec)
    validate_operation_identities(spec, templates)
    validate_render_submission(worker)
    validate_asset_review_gate(worker, templates)
    validate_atomic_bindings(spec, config)
    validate_no_publishing_modules(spec)
    validate_templates(templates)

    render_config = config["rendering"]
    require(render_config["persist_external_project_id_immediately"] is True, "project persistence disabled")
    require(render_config["resubmit_when_external_project_id_exists"] is False, "duplicate render submission enabled")
    require(render_config["polling_fallback_enabled"] is True, "polling fallback disabled")
    require(render_config["terminal_statuses"] == ["done", "error", "timeout"], "render terminal statuses drifted")

    asset_config = config["asset_resolution"]
    require(asset_config["render_requires_selected_approved_asset_for_every_scene"] is True, "approved-asset gate disabled")
    require(asset_config["generated_assets_auto_approved"] is False, "generated assets auto-approved")
    require(asset_config["generated_asset_initial_status"] == "validation_pending", "generated asset status drifted")

    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
    require("wp09-make-contract:" in workflow, "WP09 GitHub Actions job missing")
    require("python tests/wp09/validate_make_contract.py" in workflow, "WP09 validator not executed in CI")

    print("PASS: WP09 trigger and callback examples validate")
    print("PASS: Make scenario order, idempotency, retry, asset-review, and render guards validate")
    print("PASS: publishing modules are absent and public publishing remains blocked")
    print("NOTE: this validator performs no Make, Supabase, OpenAI, or JSON2Video live calls")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
