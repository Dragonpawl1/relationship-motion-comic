# WP09 – Make Automation Contract

**Status:** `completed_scenario_contract_not_deployed`  
**Date:** 2026-07-14  
**Scope:** Repository-side Make scenario architecture, mappings, guards, retry policy, and deployment checklist.

## 1. Delivery boundary

WP09 defines how Make must orchestrate the canonical WP06 story contract, the WP07 Supabase model, and the WP08 JSON2Video renderer contract. It does not contain Make account IDs, webhook IDs, connection IDs, API keys, or live credentials.

The target Make organization must still create or import the scenarios, bind encrypted connections, configure webhook data structures, and activate the schedules. The live Supabase schema must be applied first.

## 2. Scenario set

### `wp09_ingest_story_request`

A secure custom webhook accepts a strict `workflow-trigger.schema.json` payload. It:

1. validates the request;
2. calculates a stable request hash;
3. calls `claim_idempotency_key` with scope `workflow`;
4. inserts a `draft_request` only for a new claim;
5. completes the idempotency record; and
6. returns HTTP 202.

Duplicate requests return the existing story correlation instead of inserting a second record.

### `wp09_pipeline_worker`

A sequential worker runs every five minutes and advances at most one story per execution. The worker routes by the persisted story status rather than holding a long-running synchronous execution.

The worker covers:

- OpenAI structured story generation;
- schema, semantic, canonical, dialogue, visual-producibility, and novelty validation;
- story, scene, validation, and fingerprint persistence;
- approved scene-asset resolution;
- optional candidate image generation for later review;
- JSON2Video payload construction and submission;
- render polling and output storage; and
- creation of the manual-review handoff.

### `wp09_render_callback`

A second secure webhook is the JSON2Video fast path. It validates correlation metadata, updates the matching render job, finalizes a completed output idempotently, and returns HTTP 202. Scheduled polling remains mandatory as the fallback.

## 3. State-machine routing

The database remains the source of truth. Make never relies on transient scenario memory for the durable pipeline state.

| Story status | Worker action |
|---|---|
| `draft_request`, `validation_failed` | claim and execute story generation |
| `persisted` | enter asset resolution |
| `asset_resolution_pending` | resolve approved assets or queue candidates for review |
| `assets_ready` | create the render revision and move to `render_pending` |
| `render_pending` | claim and submit JSON2Video unless a project already exists |
| `rendering` | poll the persisted project; completed output finalization atomically transitions through `rendered` to `pending_review` |

No public-publishing status or module is part of WP09.

## 4. Idempotency

Every external side effect is preceded by a Supabase RPC claim.

- workflow request: `workflow`
- story generation: `story_generation`
- candidate scene image: `asset_generation`
- JSON2Video submission: `render`
- render callback finalization: `workflow` with an operation-specific UUID

The request hash must match on a reused key. Because WP07 enforces uniqueness for `(scope, request_id)`, each scene candidate, render revision, and callback status uses a deterministic operation-specific UUID derived from its stable seed. Provider identifiers are persisted immediately. A JSON2Video request is never submitted again when `render_jobs.external_job_id` is already present; the existing project is polled instead.

## 4.1 Atomic Supabase bindings

Two multi-table operations must execute atomically in the deployed runtime:

- `persist_generated_story_bundle`
- `finalize_render_output_bundle`

The repository scenario specification defines their required semantics. Make must bind each operation to a Supabase database RPC or another trusted single-transaction service. Chaining unrelated REST writes is not an accepted production substitute because a mid-route failure could leave partial scenes, fingerprints, outputs, or approval records.

## 5. Story generation

The worker calls the OpenAI Responses API using strict JSON Schema output. The repository-relative reference from `story.schema.json` to `scene.schema.json` must be resolved before the request is sent.

Strict schema output does not replace the repository business rules. The Make flow must also validate:

- scene count and consecutive scene identifiers;
- duration totals;
- final resolution scene;
- canonical reference order;
- dialogue speaker presence and the 12-word maximum;
- approved taxonomy values;
- image producibility constraints; and
- novelty against recent story fingerprints.

A schema or semantic failure receives one repair attempt and one full-regeneration attempt. Persistent failure moves the story to `validation_failed`.

## 6. Scene assets

`approved_assets_only` is the default mode. The worker waits in `asset_resolution_pending` until every scene has one selected, validation-passed, approved primary image with an HTTPS URL.

`generate_and_queue_review` may create missing candidates with the configured OpenAI image model. Generated candidates are uploaded to `assets-public` and registered as:

- asset status `validation_pending`;
- scene-asset validation status `pending`; and
- `is_selected = false`.

WP09 never automatically approves or selects a generated candidate.

## 7. Rendering

The Make mapping must reproduce the WP08 renderer contract:

- 1080 × 1920 custom canvas;
- renderer-added HTML speech bubbles;
- canonical safe areas;
- approved scene images only;
- documented motion fallbacks;
- optional approved audio;
- JSON2Video client-data correlation; and
- output target `renders-public/<story_id>/<render_job_id>.mp4`.

After a successful provider response, the JSON2Video project ID is written to `render_jobs.external_job_id` immediately. Polling maps `queued`, `running`, `done`, `error`, and `timeout` to the database render statuses.

A completed MP4 is stored and registered as available. Automatic visual QA is not claimed. The output is handed to the existing manual-review gate.

## 8. Error handling

Retryable HTTP statuses are 408, 409, 425, 429, 500, 502, 503, and 504. The maximum is three external attempts with 10-, 30-, and 90-second backoff. Contract errors and other non-retryable 4xx responses are persisted without blind retry.

Errors are sanitized before insertion into `workflow_errors`. API keys, authorization headers, signed URLs, and full provider payloads containing secrets must not be persisted.

## 9. Required Make connections

Secrets belong in Make keychains or encrypted app connections:

- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `OPENAI_API_KEY`
- `JSON2VIDEO_API_KEY`
- `MAKE_INGEST_WEBHOOK_API_KEY`
- `MAKE_RENDER_CALLBACK_API_KEY`

The repository contains names and mapping placeholders only.

## 10. Activation checklist

1. Apply `sql/schema.sql`.
2. Apply `sql/seed_canonical_assets.sql`.
3. Run `sql/verify_wp07.sql`.
4. Create the three Make scenarios from `automation/make/wp09-scenario-spec.json`.
5. Bind all connections and webhook data structures.
6. Confirm sequential processing on all three scenarios.
7. Keep every scenario disabled.
8. Run the repository validator.
9. Execute one dry-run ingestion request.
10. Proceed to WP10 for a private end-to-end render.

Public publishing remains blocked.
