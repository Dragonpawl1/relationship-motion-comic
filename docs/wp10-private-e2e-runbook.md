# WP10 – Private End-to-End Test Runbook

**Status:** `prepared_not_executed`  
**Date:** 2026-07-15  
**Default visibility:** `manual_review_without_publishing`

## 1. Objective

WP10 proves that one story can move from a secure Make request through OpenAI generation, Supabase persistence, approved scene assets, JSON2Video rendering, and manual review without partial state, duplicate provider submissions, or public publishing.

The first test stops at `pending_review`. A private or unlisted platform test is optional and may occur only after an explicit `approved_private_test` decision.

## 2. Non-negotiable safety boundary

The following remain prohibited throughout WP10:

- public visibility;
- an automatic route from rendering to publishing;
- use of unapproved scene assets;
- retrying a JSON2Video submission when an external project ID already exists;
- automatic approval of generated scene images;
- storing credentials, authorization headers, or signed URLs in repository files or error records.

A failed stage stops the test. The operator records the failure in `workflow_errors`, corrects the cause, and starts a controlled new attempt or approved retry path.

## 3. Stage 0 – Repository preflight

Run:

```bash
python scripts/wp10_preflight.py
```

Expected result:

```text
WP10 PREFLIGHT: PASS
```

This check performs no network calls. It confirms that the repository contracts, deployment guards, and public-publishing blocks are present.

To check only the names of required database environment variables without printing values:

```bash
python scripts/wp10_preflight.py --check-env database
```

## 4. Stage 1 – Live Supabase deployment

### 4.1 Read-only deployment-state check

```bash
SUPABASE_DB_URL='set-in-local-shell-or-secret-manager' \
./scripts/apply_supabase_contract.sh --check
```

The script prints only deployment-state counts and never prints the connection URL.

### 4.2 New Supabase project

Use `--full` only when `public.stories` does not exist:

```bash
SUPABASE_DB_URL='set-in-local-shell-or-secret-manager' \
CONFIRM_SUPABASE_APPLY='APPLY_MOKI_LUMA_CONTRACT' \
./scripts/apply_supabase_contract.sh --full
```

Application order:

1. `sql/schema.sql`
2. `sql/seed_canonical_assets.sql`
3. `sql/wp09_runtime_bindings.sql`
4. `sql/verify_wp07.sql`
5. `sql/verify_wp09_runtime_bindings.sql`

Both verification files run in transactions and roll back their fixtures.

### 4.3 Existing WP07 deployment

When the WP07 schema and all three canonical asset registry rows already exist, apply only the runtime functions:

```bash
SUPABASE_DB_URL='set-in-local-shell-or-secret-manager' \
CONFIRM_SUPABASE_APPLY='APPLY_MOKI_LUMA_CONTRACT' \
./scripts/apply_supabase_contract.sh --bindings-only
```

### 4.4 Verification-only rerun

```bash
SUPABASE_DB_URL='set-in-local-shell-or-secret-manager' \
CONFIRM_SUPABASE_APPLY='APPLY_MOKI_LUMA_CONTRACT' \
./scripts/apply_supabase_contract.sh --verify-only
```

### 4.5 Required evidence

Record without secrets:

- deployment date and operator;
- target Supabase project reference or internal environment name;
- successful completion of both verification scripts;
- existence of 15 tables and both operational views;
- existence of `persist_generated_story_bundle` and `finalize_render_output_bundle`;
- presence of the three canonical asset rows;
- existence and accessibility of `assets-public`, `audio-public`, and `renders-public`;
- HTTPS reachability of the three canonical reference images.

Do not commit database URLs, passwords, service-role keys, signed URLs, or SQL output containing credentials.

## 5. Stage 2 – Make scenario construction

Create the following scenarios from `automation/make/wp09-scenario-spec.json`:

1. `wp09_ingest_story_request`
2. `wp09_pipeline_worker`
3. `wp09_render_callback`

Bind module request bodies from `automation/make/request-templates.json`.

Required settings:

- sequential processing enabled on all scenarios;
- worker interval of five minutes;
- maximum one story per worker run;
- scenarios disabled during construction;
- webhook authentication through `x-make-apikey`;
- errors sanitized before persistence;
- no Zernio or social-platform module in the WP09 worker.

Bind the story persistence route to the Supabase RPC `persist_generated_story_bundle` and the render completion route to `finalize_render_output_bundle`. Separate multi-table REST writes are not an accepted substitute.

## 6. Stage 3 – Connections and secret storage

Create encrypted Make connections or keychain entries for:

- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `OPENAI_API_KEY`
- `JSON2VIDEO_API_KEY`
- `MAKE_INGEST_WEBHOOK_API_KEY`
- `MAKE_RENDER_CALLBACK_API_KEY`

Configure non-secret values:

- `OPENAI_STORY_MODEL`
- `OPENAI_IMAGE_MODEL`
- `MAKE_SCENARIO_VERSION=wp09_v1`

After Make creates the ingestion webhook, store `MAKE_INGEST_WEBHOOK_URL` outside the repository.

Run the environment-name check from the machine that will send the test request:

```bash
python scripts/wp10_preflight.py --check-env make
```

This command checks presence only and does not print values.

## 7. Stage 4 – Dry-run ingestion and idempotency

Use `examples/workflow-trigger-example.json` as the structural basis. For the first run:

- use a new request UUID;
- use a new idempotency key;
- set visibility to `manual_review_without_publishing`;
- use `approved_assets_only` unless approved scene assets already exist;
- keep public publishing unavailable.

Send the request once and record the returned `story_id`. Send the identical request again with the same idempotency key.

Acceptance criteria:

- both responses refer to the same `story_id`;
- only one story row exists;
- only one workflow idempotency row exists;
- no provider call occurs for the duplicate request;
- the story begins at `draft_request`.

## 8. Stage 5 – Structured story generation

Enable or manually run the worker for one execution.

Acceptance criteria:

- exactly one generation attempt is active at a time;
- OpenAI output validates against the resolved strict story schema;
- semantic, canonical, dialogue, producibility, and novelty validation pass;
- the atomic story RPC persists the story, scenes, validation results, fingerprint, and generation completion together;
- the story reaches `persisted`;
- three to five consecutive scenes exist;
- total scene duration equals 22–32 seconds and matches the story duration;
- the final scene is `resolution`;
- no generated image contains text instructions.

A persistent generation failure must end at `validation_failed`, not continue to assets or rendering.

## 9. Stage 6 – Approved scene-asset gate

The first private test should prefer pre-approved scene assets. Each scene must have exactly one selected primary scene asset satisfying all of the following:

- asset status `approved`;
- scene-asset validation status `passed`;
- `is_selected = true`;
- HTTPS public URL;
- correct story and scene linkage;
- no embedded text, bubble, caption, logo, or watermark;
- canonical Moki and Luma identity, outfit, anatomy, tail, and relative scale.

Generated candidate images remain `validation_pending`, `pending`, and unselected until separately reviewed. The worker must wait at `asset_resolution_pending` rather than approving them automatically.

## 10. Stage 7 – JSON2Video render

After all scene assets pass the gate:

1. create one render revision and claim render idempotency;
2. build and validate the WP08 render input;
3. build the deterministic JSON2Video payload;
4. submit only when `external_job_id` is empty;
5. persist the returned project ID immediately;
6. use callback completion when available and scheduled polling as fallback;
7. transfer the completed MP4 to `renders-public/<story_id>/<render_job_id>.mp4`;
8. finalize through `finalize_render_output_bundle`.

Acceptance criteria:

- one JSON2Video project per render revision;
- one render asset and one render output;
- 1080 × 1920 MP4;
- duration between 22 and 32 seconds;
- one pending-review decision;
- story status `pending_review`;
- replaying the same successful callback creates no duplicate output or review row.

## 11. Stage 8 – Manual quality review

Review the video on a mobile-sized display and record one append-only decision.

### Story and dialogue

- clear setup, turn, and positive resolution;
- no unsupported conflict or unsafe content;
- dialogue concise and natural;
- no bubble exceeds 12 words;
- speaker is visibly present.

### Visual identity

- Moki is the canonical orange cat in the blue hoodie;
- Luma is the canonical snow-white fox in the pink hoodie;
- Moki remains only subtly taller;
- anatomy, paws, tails, clothing, and expressions remain coherent;
- no embedded text appears inside source scene images.

### Render quality

- speech bubbles remain inside safe areas;
- text is readable throughout;
- transitions and camera motion remain subtle;
- no clipping, black frames, broken URLs, or audio spikes;
- final fade behaves as designed.

Allowed decisions:

- `approved_private_test`
- `changes_required`
- `rejected`

Approval does not authorize public publishing.

## 12. Stage 9 – Optional private or unlisted publishing test

This stage may be skipped. It requires `approved_private_test`, a selected QA-approved render, and an explicitly bound private publishing connection.

Allowed visibility:

- `private`
- `unlisted`

Required evidence:

- one publish job;
- one external platform post ID persisted;
- visibility confirmed as private or unlisted;
- duplicate retry does not create another post.

Any route that proposes public visibility stops WP10 immediately.

## 13. WP10 result

WP10 passes only when all required acceptance criteria are supported by persisted evidence. A repository contract pass or a successful render alone is insufficient.

After success, update the WP10 audit and configuration with non-secret evidence. Public launch remains a separate WP11 decision and is not activated automatically.
