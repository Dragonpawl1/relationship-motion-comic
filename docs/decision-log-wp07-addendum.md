# Decision Log Addendum – WP07

Status: active
Version: 1.0
Implementation phase: WP07
Last updated: 2026-07-13

## Purpose

This addendum records the binding Supabase data-model decisions introduced in WP07.

The decisions in this file have the same binding force as the main decision log and the WP06 addendum. A future consolidated decision log must preserve their meaning.

---

## Decision 035 – Canonical Supabase Relational Data Model

Decision status:

`approved`

Implementation phase:

`WP07`

Canonical schema file:

`sql/schema.sql`

Canonical database configuration:

`config/database-config.json`

The Supabase PostgreSQL database becomes the operational source of truth for:

- workflow idempotency
- story workflow states
- stories
- scenes
- generation attempts
- validation results
- story fingerprints
- assets
- scene-asset selections
- render jobs
- render outputs
- manual approval decisions
- publish jobs
- platform posts
- workflow errors

Binding tables:

1. `idempotency_keys`
2. `story_status_transitions`
3. `stories`
4. `scenes`
5. `generation_runs`
6. `validation_results`
7. `story_fingerprints`
8. `assets`
9. `scene_assets`
10. `render_jobs`
11. `render_outputs`
12. `approval_decisions`
13. `publish_jobs`
14. `platform_posts`
15. `workflow_errors`

Binding operational views:

- `current_approval_decisions`
- `story_pipeline_overview`

Reason:

The production workflow requires one normalized and auditable database contract before Make, JSON2Video, and Zernio are connected.

A JSON-only persistence model would not provide sufficient control over:

- state transitions
- referential integrity
- retries
- duplicate prevention
- asset reuse
- render revisions
- approval history
- platform-post confirmation
- error resolution

The full original story and scene JSON remain preserved in JSONB columns, while operationally important fields are also normalized.

Affected systems:

- Supabase Database
- Supabase Storage metadata
- Make
- OpenAI structured output persistence
- JSON2Video
- Zernio
- manual review interfaces
- future monitoring

---

## Decision 036 – Database Idempotency and Duplicate Protection

Decision status:

`approved`

Implementation phase:

`WP07`

Every workflow request must use an idempotency record before creating an operational resource.

Binding idempotency scopes:

- `workflow`
- `story_generation`
- `asset_generation`
- `render`
- `publish`

Atomic database functions:

- `claim_idempotency_key`
- `complete_idempotency_key`

An existing key may be reused only when all of the following match:

- scope
- request ID
- request hash

A key reused with a different payload must fail with:

`IDEMPOTENCY_KEY_PAYLOAD_MISMATCH`

Binding duplicate protections:

- one exact composite story fingerprint
- one scene number and one scene ID per story
- one selected primary scene image per scene
- one active render job per story, render revision, and template version
- one selected render output per render job
- one active or successful publish job per render output, platform, and publish revision
- one unique external post ID per platform

Reason:

Make, JSON2Video, and publishing calls may be retried after timeouts. Retries must return or continue an existing operation instead of creating duplicate stories, renders, or posts.

---

## Decision 037 – Story Persistence State Guard

Decision status:

`approved`

Implementation phase:

`WP07`

A story may transition to `persisted` only when the database confirms:

- the story payload exists
- the persisted scene count equals `scene_count`
- scene numbers are consecutive
- scene IDs are consecutive
- the sum of scene durations equals `duration_seconds`
- the final scene function is `resolution`

The binding database function is:

`assert_story_persistence_ready`

The function is automatically invoked when the story status changes to:

`persisted`

Invalid state transitions are rejected through the binding transition table:

`story_status_transitions`

Reason:

The database must not accept a partially persisted or structurally inconsistent story simply because an upstream Make module reported success.

---

## Decision 038 – Immutable Approved Asset Identity

Decision status:

`approved`

Implementation phase:

`WP07`

Approved and archived assets use an immutable storage identity.

The following fields may not be silently changed after approval:

- asset key
- asset type
- canonical reference ID
- storage bucket
- storage path
- SHA-256 checksum

Approved immutable assets may not be deleted through normal database operations.

A new binary file requires a new asset record and a new asset ID.

Binding storage buckets:

- `assets-public`
- `audio-public`
- `renders-public`

Canonical asset records are seeded through:

`sql/seed_canonical_assets.sql`

Reason:

A historical story, scene, render, or approval must continue to refer to the exact binary asset that was reviewed.

---

## Decision 039 – Row-Level Security and Review Access

Decision status:

`approved`

Implementation phase:

`WP07`

Row-level security is enabled on every operational table.

Anonymous access:

`none`

Operational writes:

`service_role only`

Authenticated reviewer access:

- read stories
- read scenes
- read assets and scene-asset selections
- read render jobs and outputs
- read approval decisions
- read publish jobs and confirmed platform posts
- append a decision under the reviewer's own authenticated user ID

Authenticated reviewers may not:

- alter generated stories
- alter scenes
- change asset storage identity
- create render jobs
- create publish jobs
- modify idempotency records
- modify generation runs
- modify validation results
- modify workflow errors

Reason:

Make requires privileged controlled writes, while a future review interface needs narrowly scoped read access and append-only manual decisions.

---

## Decision 040 – Private Publishing State Only

Decision status:

`approved`

Implementation phase:

`WP07`

The WP07 database schema intentionally contains no public-publishing state.

Allowed publishing visibility values:

- `private`
- `unlisted`
- `manual_review_without_publishing`

Unavailable states:

- `approved_public`
- `live_public`
- public visibility

A publish job may not become `submitted`, `publishing`, or `succeeded` unless the selected render output has an `approved_private_test` decision.

The database guard error is:

`PRIVATE_TEST_APPROVAL_REQUIRED`

Public publishing remains blocked by:

`wp10_private_end_to_end_test`

A future public state requires a new decision and a new database migration after WP10 has passed.

---

## Decision 041 – WP07 Completion and Deployment Boundary

Decision status:

`approved`

Implementation phase:

`WP07`

WP07 repository implementation includes:

- relational schema
- status constraints
- foreign keys
- indexes
- row-level security
- idempotency functions
- state-transition guards
- duplicate protection
- canonical asset seed
- transactional verification script
- static repository validator
- data-model documentation
- WP07 audit

WP07 repository status:

`completed`

Supabase deployment status:

`not_applied_to_supabase`

The schema must be applied and transactionally verified before:

- WP09 Make runtime deployment
- WP10 private end-to-end testing

WP08 JSON2Video template design may proceed before the database is applied because it depends on the documented contract rather than a live database connection.

Next work package:

`WP08 – JSON2Video Rendering Template`
