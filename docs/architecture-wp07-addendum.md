# System Architecture Addendum – WP07 Supabase Data Model

Status: configured_not_deployed
Version: 1.0
Implementation phase: WP07
Last updated: 2026-07-13
Canonical system status: active
WP06 story contract status: completed
WP07 repository implementation status: completed
Supabase deployment status: not_applied
Public publishing status: blocked_pending_e2e_validation

## 1. Purpose

This addendum extends `docs/architecture.md` with the binding WP07 relational architecture.

It defines how validated WP06 story JSON is persisted and controlled in Supabase before Make, JSON2Video, and Zernio are deployed.

## 2. Canonical Files

- schema: `sql/schema.sql`
- database configuration: `config/database-config.json`
- canonical asset seed: `sql/seed_canonical_assets.sql`
- transactional verification: `sql/verify_wp07.sql`
- static validator: `tests/wp07/validate_data_model.py`
- data-model documentation: `docs/wp07-supabase-data-model.md`
- decision record: `docs/decision-log-wp07-addendum.md`
- audit: `docs/wp07-data-model-audit.md`

## 3. Database Responsibility

Supabase Database is the operational source of truth for:

- idempotency
- story lifecycle state
- normalized story metadata
- normalized scenes
- generation attempts
- validation results
- exact duplicate fingerprints
- asset identity and approval state
- scene-asset selection
- render requests and outputs
- manual review decisions
- private or unlisted publish jobs
- confirmed platform post identifiers
- workflow errors and resolution state

Supabase Storage remains the binary source of truth for images, audio, and rendered videos.

GitHub remains the source of truth for schema, prompts, templates, migrations, validators, and decisions.

## 4. Persistence Flow

```text
Make creates request_id and idempotency_key
→ claim_idempotency_key()
→ create story in draft_request or generating state
→ record generation run
→ persist OpenAI response
→ record all validation results
→ set story to generated
→ insert normalized scenes in one transaction
→ insert exact story fingerprint
→ transition story to persisted
→ assert_story_persistence_ready() validates the complete story
→ begin asset resolution
```

The transition to `persisted` is the database acceptance boundary.

## 5. Story and Scene Model

### stories

Stores:

- reserved story ID
- request and idempotency identity
- workflow status
- WP06 version metadata
- normalized category and archetype fields
- duration and scene count
- canonical identities
- complete original story JSON
- validation and novelty summaries
- lifecycle timestamps

### scenes

Stores:

- stable UUID
- story relationship
- binding scene ID and scene number
- scene function
- duration
- location and time of day
- emotional beat
- character plan
- renderer dialogue
- image brief
- props
- motion
- transition
- canonical references
- quality requirements
- complete original scene JSON

The database preserves both normalized fields and the original JSON contract.

## 6. Generation and Validation Model

### generation_runs

One row represents one OpenAI attempt:

- initial generation
- structured repair
- complete regeneration

A story may have no more than three attempt numbers.

### validation_results

Each generation run records one result for every validation layer:

1. JSON syntax
2. story schema
3. scene schema
4. semantic cross-field validation
5. canonical-reference validation
6. dialogue validation
7. visual-producibility validation
8. novelty validation

A failed required layer blocks persistence.

## 7. Novelty and Duplicate Control

`story_fingerprints` stores:

- normalized title
- logline hash
- structure hash
- dialogue hash
- composite fingerprint
- archetype
- resolution type

The exact composite fingerprint is unique.

Semantic similarity remains a Make/OpenAI validation responsibility, but exact duplicate insertion is blocked by PostgreSQL.

## 8. Asset Model

### assets

One immutable asset registry supports:

- Moki canonical reference
- Luma canonical reference
- couple-scale reference
- scene images
- background audio
- renderer outputs
- future overlay templates

Each stored asset preserves:

- asset type
- source
- approval status
- bucket and path
- SHA-256 checksum
- dimensions or duration
- canonical identities
- story and scene relationships
- metadata

Approved storage identity is immutable.

### scene_assets

Stores candidate and selected asset relationships for a scene.

Only one validated primary scene image may be selected for a scene.

## 9. Rendering Model

### render_jobs

Stores:

- story
- render revision
- renderer template version
- idempotency key
- exact request payload
- JSON2Video external job ID
- polling count
- provider status
- failure information

Only one active render job may exist for the same story, revision, and template version.

### render_outputs

Stores:

- resulting render asset
- output revision
- QA state
- dimensions
- duration
- selection state

A QA-passed or selected output must be exactly:

- 1080 pixels wide
- 1920 pixels high
- 22–32 seconds long

Only one output may be selected per render job.

## 10. Approval Model

`approval_decisions` is append-only.

Allowed states:

- `pending_review`
- `approved_private_test`
- `changes_required`
- `rejected`

A reviewer decision is associated with the authenticated Supabase user ID.

`approved_public` does not exist.

The current decision is exposed through:

`current_approval_decisions`

## 11. Publishing Model

### publish_jobs

Stores one idempotent publishing request for:

- selected render output
- platform
- private or unlisted visibility
- publish revision
- exact request payload
- provider request ID
- result status

A job cannot be submitted without an approved private-test decision.

### platform_posts

Stores the external platform post ID after provider confirmation.

The pair of platform and external post ID is unique.

Publishing is not considered complete until this record exists.

## 12. Error Model

`workflow_errors` stores sanitized errors with:

- stage
- request ID
- story and scene when available
- provider and provider job ID
- error code
- sanitized message
- retryable flag
- attempt number
- resolution status

Top-level secret-bearing keys are rejected from the JSON details field.

## 13. Idempotency Model

Every external or asynchronous operation reserves a key through:

`claim_idempotency_key()`

The same key returns the existing state only when the scope, request ID, and request hash match.

A conflicting payload fails.

Completion is written through:

`complete_idempotency_key()`

Make must not bypass these functions for external jobs.

## 14. Row-Level Security

All operational tables have RLS enabled.

### anon

No access.

### authenticated reviewer

Read-only access to review-relevant records and permission to append an own approval decision.

### service_role

Controlled operational access used by Make.

Service-role secrets remain in Make or protected Supabase configuration and are never committed.

## 15. Storage Integration

Registered buckets:

- `assets-public`
- `audio-public`
- `renders-public`

Binding paths:

```text
assets-public/canonical/moki/moki_standard_reference_v2.png
assets-public/canonical/luma/luma_standard_reference_v2.png
assets-public/canonical/couple/couple_scale_reference_v2.png
assets-public/scenes/{story_id}/{scene_number}/{asset_id}.png
renders-public/{story_id}/{render_id}.mp4
audio-public/background/{audio_asset_id}.mp3
```

The three canonical assets are registered with their verified SHA-256 values through `sql/seed_canonical_assets.sql`.

## 16. Deployment Sequence

The binding application order is:

1. open the target Supabase SQL Editor
2. apply `sql/schema.sql`
3. apply `sql/seed_canonical_assets.sql`
4. apply `sql/verify_wp07.sql`
5. confirm that verification completes and rolls back
6. inspect RLS policies and table grants
7. mark database deployment as applied

The verification script intentionally leaves no test rows.

## 17. Current Boundary

Repository implementation:

`completed`

Supabase application:

`not_applied`

WP08 may proceed.

WP09 runtime deployment may not proceed until the schema and canonical seed have been applied and the verification script has passed in the actual Supabase project.
