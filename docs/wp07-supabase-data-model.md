# WP07 Supabase Data Model – Moki & Luma

Status: completed_schema_not_applied
Version: 1.0
Project phase: phase_1
Last updated: 2026-07-13
Provider: Supabase PostgreSQL
Canonical schema: `sql/schema.sql`

## 1. Purpose

WP07 converts the WP06 story-generation contract into a relational, auditable, and retry-safe Supabase data model.

The schema is designed for:

- Make orchestration
- OpenAI structured-output persistence
- reusable scene assets
- JSON2Video jobs
- manual review
- private or unlisted Zernio tests
- duplicate protection
- failure recovery
- future monitoring

## 2. Completion Boundary

Repository implementation:

`completed`

Applied to Supabase:

`not_applied`

Runtime database validation:

`pending_after_apply`

WP08 may proceed from the documented contract. WP09 may not be deployed until the schema is applied and verified in Supabase.

## 3. Canonical Files

| Purpose | File |
|---|---|
| Relational schema | `sql/schema.sql` |
| Database configuration | `config/database-config.json` |
| Canonical asset records | `sql/seed_canonical_assets.sql` |
| Transactional runtime verification | `sql/verify_wp07.sql` |
| Static repository validator | `tests/wp07/validate_data_model.py` |
| Architecture addendum | `docs/architecture-wp07-addendum.md` |
| Decisions | `docs/decision-log-wp07-addendum.md` |
| Audit | `docs/wp07-data-model-audit.md` |

## 4. Table Inventory

### idempotency_keys

Atomic retry and duplicate protection for workflow, generation, assets, renders, and publishing.

Important controls:

- globally unique key
- unique scope/request pair
- request-hash comparison
- completion snapshot
- expiry

### story_status_transitions

Binding allow-list for story workflow changes.

Undocumented transitions fail.

### stories

One record per reserved story ID.

Stores:

- request identity
- workflow state
- WP06 contract versions
- normalized story metadata
- exact canonical IDs
- full source JSON
- validation summary
- novelty summary
- lifecycle timestamps

### scenes

One normalized row per scene.

Unique constraints:

- story plus scene number
- story plus scene ID

The source scene JSON is also preserved.

### generation_runs

One row per OpenAI attempt.

Allowed attempt types:

- initial generation
- structured repair
- full regeneration

Allowed attempt numbers:

`1–3`

### validation_results

One result per run and validation layer.

Layers:

- JSON syntax
- story schema
- scene schema
- semantic cross-field
- canonical reference
- dialogue
- visual producibility
- novelty

### story_fingerprints

Exact duplicate protection using normalized and hashed story characteristics.

The composite fingerprint is unique.

### assets

Unified asset registry for:

- canonical characters
- couple-scale reference
- scene images
- background audio
- render videos
- overlay templates

Approved storage identity is immutable.

### scene_assets

Maps candidate or selected assets to scenes.

Only one passed primary image may be selected for a scene.

### render_jobs

Stores idempotent JSON2Video submissions, revisions, payloads, external job IDs, polling, and failures.

### render_outputs

Stores the resulting video asset and quality-check result.

A selected output must be:

- 1080 × 1920
- 22–32 seconds
- QA-passed

### approval_decisions

Append-only manual review events.

Allowed states:

- pending review
- approved private test
- changes required
- rejected

### publish_jobs

One private or unlisted publication attempt per render, platform, and revision.

Public visibility is not available.

### platform_posts

Confirmed external platform identifiers.

Publishing is not complete until the platform post ID is persisted.

### workflow_errors

Sanitized operational errors with retry and resolution tracking.

## 5. Story State Machine

Binding development states:

```text
draft_request
generating
validation_failed
generated
persisted
asset_resolution_pending
assets_ready
render_pending
rendering
render_failed
rendered
quality_check_failed
pending_review
changes_required
approved_private_test
private_test_published
rejected
archived
```

The transition table defines all permitted edges.

The database rejects direct jumps such as:

```text
generated → rendered
rendered → private_test_published
pending_review → public
```

## 6. Persistence Acceptance Guard

The transition to `persisted` invokes:

`assert_story_persistence_ready(story_id)`

Required conditions:

- full story JSON exists
- number of scene rows matches the declared count
- scene numbers are consecutive
- scene IDs are consecutive
- scene duration sum equals story duration
- final scene is a resolution

Relevant error codes:

- `STORY_PAYLOAD_MISSING`
- `SCENE_COUNT_MISMATCH`
- `DURATION_TOTAL_MISMATCH`
- `SCENE_SEQUENCE_INVALID`
- `RESOLUTION_SCENE_MISSING`

## 7. Canonical Identity Enforcement

Every story and scene stores the binding values:

```text
plain_chubby_comic_v2
cat_moki_01
fox_luma_01
ref_moki_standard_v2
ref_luma_standard_v2
ref_couple_scale_v2
```

The reference array order is fixed.

Deprecated v1 IDs are not used by the WP07 schema or seed.

## 8. Canonical Asset Seed

`sql/seed_canonical_assets.sql` registers:

- Moki canonical turnaround
- Luma canonical turnaround
- couple-scale reference

Each row includes:

- reference ID
- asset type
- approved status
- verified bucket and path
- MIME type
- SHA-256 checksum
- canonical character IDs
- production-eligibility metadata

The seed is repeatable through `ON CONFLICT DO NOTHING`, followed by strict identity checks.

## 9. Idempotency API

### claim_idempotency_key

Reserves a key or returns the existing record.

A reused key must preserve:

- scope
- request ID
- request hash

Payload drift fails with:

`IDEMPOTENCY_KEY_PAYLOAD_MISMATCH`

### complete_idempotency_key

Marks the key as succeeded or failed and binds it to the created resource.

Only `service_role` may call these functions.

## 10. Duplicate Protection

The database enforces:

- exact composite story-fingerprint uniqueness
- unique scene order per story
- one selected scene image per scene
- one active render per story/revision/template
- one selected output per render
- one active publication per render/platform/revision
- one external post ID per platform

Semantic similarity remains part of the WP06 novelty layer.

## 11. Asset Immutability

After approval or archival, these fields are frozen:

- asset key
- type
- canonical reference ID
- storage bucket
- storage path
- checksum

Deletion of approved immutable assets is blocked.

A replacement binary requires a new asset record.

## 12. Row-Level Security

RLS is enabled for every operational table.

### Anonymous role

No access.

### Authenticated reviewer

May read review-relevant records and append a decision tied to `auth.uid()`.

### Service role

Used by Make for controlled operational writes and idempotency functions.

The following internal tables have no authenticated review policy:

- idempotency keys
- generation runs
- validation results
- story fingerprints
- workflow errors

## 13. Publishing Gate

Allowed visibility values:

- private
- unlisted
- manual review without publishing

Public values do not exist in the enum system.

Before a publish job can become submitted, publishing, or succeeded, the render output must have an approved-private-test decision.

Missing approval fails with:

`PRIVATE_TEST_APPROVAL_REQUIRED`

## 14. Application Order

Apply in the target Supabase project:

```text
1. sql/schema.sql
2. sql/seed_canonical_assets.sql
3. sql/verify_wp07.sql
```

`verify_wp07.sql` creates a complete test chain inside a transaction and ends with:

`ROLLBACK`

No test data remains.

## 15. Post-Application Checks

After application, confirm:

- all 15 tables exist
- both views exist
- RLS is enabled on every table
- no anon policies exist
- authenticated review policies exist
- three canonical asset rows exist
- transactional verification completes successfully
- public publishing states remain absent
- `service_role` can claim and complete idempotency keys

## 16. Secret Handling

Do not store:

- OpenAI API keys
- Supabase service-role keys
- JSON2Video credentials
- Zernio credentials
- authorization headers
- refresh tokens
- access tokens

Workflow error details reject common top-level secret keys.

## 17. Next Work Package

`WP08 – JSON2Video Rendering Template`
