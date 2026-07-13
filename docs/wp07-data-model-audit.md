# WP07 Supabase Data Model Audit

Status: passed_repository_review
Version: 1.0
Audit date: 2026-07-13
Implementation phase: WP07
Repository implementation status: completed
Supabase deployment status: not_applied
Live database verification status: pending_after_apply
Public publishing status: blocked_pending_e2e_validation

## 1. Purpose

This document records the formal repository-level audit of the WP07 Supabase relational data model.

WP07 defines and validates the database contract required by later Make, JSON2Video, approval, and publishing workflows.

This audit does not claim that the schema has already been applied to the user's Supabase project.

## 2. Audited Files

- `sql/schema.sql`
- `sql/seed_canonical_assets.sql`
- `sql/verify_wp07.sql`
- `config/database-config.json`
- `config/channel-config.json`
- `tests/wp07/validate_data_model.py`
- `.github/workflows/contract-validation.yml`
- `docs/wp07-supabase-data-model.md`
- `docs/architecture-wp07-addendum.md`
- `docs/decision-log-wp07-addendum.md`
- `docs/wp07-data-model-audit.md`

## 3. Schema Inventory Audit

Required tables:

- `idempotency_keys`
- `story_status_transitions`
- `stories`
- `scenes`
- `generation_runs`
- `validation_results`
- `story_fingerprints`
- `assets`
- `scene_assets`
- `render_jobs`
- `render_outputs`
- `approval_decisions`
- `publish_jobs`
- `platform_posts`
- `workflow_errors`

Result:

`passed`

Required views:

- `current_approval_decisions`
- `story_pipeline_overview`

Result:

`passed`

## 4. Referential Integrity Audit

Verified relationships include:

- stories to scenes
- stories to generation runs
- generation runs to validation results
- stories to fingerprints
- stories and scenes to assets
- scenes to selected assets
- stories to render jobs
- render jobs to render outputs
- render outputs to approvals
- render outputs to publish jobs
- publish jobs to platform posts
- stories and scenes to workflow errors
- operational resources to idempotency records

Deletion behavior is explicitly defined through cascade, restrict, or set-null actions.

Result:

`passed`

## 5. Story Contract Persistence Audit

Verified database constraints:

- story IDs follow the WP06 format
- English is fixed
- primary category values are restricted
- conflict levels are restricted
- duration remains 22–32 seconds
- scene count remains 3–5
- positive ending is required
- adult established-couple context is required
- style ID is fixed
- character IDs are fixed
- canonical reference IDs and order are fixed
- character freeze remains active
- temporary-long-distance Boolean and tag must agree

The transition to `persisted` invokes a database assertion covering:

- story payload presence
- scene-count equality
- consecutive scene numbers
- consecutive scene IDs
- duration-total equality
- final resolution scene

Result:

`passed`

## 6. State-Machine Audit

The binding story states from `docs/architecture.md` are present.

Allowed transitions are stored in:

`story_status_transitions`

Undocumented transitions fail through:

`guard_story_status_transition`

Public workflow states are absent.

Result:

`passed`

## 7. Idempotency Audit

Verified:

- unique idempotency key
- unique scope/request pair
- request-hash storage
- atomic claim function
- completion function
- payload mismatch rejection
- service-role-only execution grants

Binding error:

`IDEMPOTENCY_KEY_PAYLOAD_MISMATCH`

Result:

`passed`

## 8. Duplicate-Protection Audit

Verified unique protections:

- exact composite story fingerprint
- scene ID and scene number per story
- selected primary scene image per scene
- active render per story/revision/template
- selected output per render job
- active publish job per render/platform/revision
- external post ID per platform

Result:

`passed`

## 9. Asset Integrity Audit

Verified:

- supported storage buckets only
- valid relative storage paths
- bucket/type alignment
- SHA-256 format
- approved asset storage requirements
- immutable approved storage identity
- approved immutable asset deletion protection

Canonical asset seed contains the approved Moki, Luma, and couple-scale references with their verified paths and checksums.

Result:

`passed`

## 10. Rendering Audit

Verified:

- render revision tracking
- renderer template version tracking
- exact request-payload persistence
- external job ID persistence
- polling count
- output asset relationship
- QA metadata
- one selected output per render job
- selected output requires 1080 × 1920 and 22–32 seconds

Result:

`passed`

## 11. Approval and Publishing Gate Audit

Approval states are limited to:

- `pending_review`
- `approved_private_test`
- `changes_required`
- `rejected`

Publishing visibility is limited to:

- `private`
- `unlisted`
- `manual_review_without_publishing`

Unavailable:

- public visibility
- `approved_public`
- `live_public`

The database blocks submission without an approved-private-test decision.

Binding error:

`PRIVATE_TEST_APPROVAL_REQUIRED`

Result:

`passed`

## 12. Row-Level Security Audit

Verified:

- RLS enabled on every operational table
- no anonymous policies
- operational writes reserved for service role
- authenticated reviewers receive read access only to review-relevant tables
- authenticated reviewers may append only their own final decision
- internal idempotency, generation, validation, fingerprint, and error records have no authenticated review policy

Result:

`passed`

## 13. Error-Sanitization Audit

Workflow errors preserve:

- workflow stage
- request ID
- story and scene references
- provider and provider job ID
- error code
- sanitized message
- retryability
- attempt number
- resolution state

Common top-level secret-bearing JSON keys are rejected.

Result:

`passed`

## 14. Verification Assets Audit

Static validator:

`tests/wp07/validate_data_model.py`

Transactional database verification:

`sql/verify_wp07.sql`

Automated workflow:

`.github/workflows/contract-validation.yml`

The workflow provisions a PostgreSQL 15 service with Supabase-compatible roles and auth stubs, then:

1. runs the WP06 validator
2. runs the WP07 static validator
3. applies the WP07 schema
4. seeds canonical assets
5. runs the transactional WP07 verification

Repository configuration result:

`passed`

First workflow-run result:

`pending_or_not_observed_at_audit_time`

Live Supabase execution result:

`pending_after_manual_application`

## 15. Deployment Boundary Audit

WP07 repository implementation:

`completed`

Supabase schema application:

`not_applied`

Canonical asset database seed application:

`not_applied`

Target-project transactional verification:

`not_run`

The repository does not falsely describe these steps as deployed.

Result:

`passed`

## 16. Final Decision

Relational data model:

`passed`

Constraints and foreign keys:

`passed`

Indexes and duplicate protection:

`passed`

Story persistence guard:

`passed`

Idempotency contract:

`passed`

Asset immutability:

`passed`

RLS and review access:

`passed`

Private publishing gate:

`passed`

Repository consistency:

`passed`

WP07 repository status:

`completed`

Supabase deployment status:

`not_applied`

Remaining WP07 repository blockers:

`none`

Operational prerequisite before WP09:

`apply_and_verify_wp07_in_supabase`

Next work package:

`WP08 – JSON2Video Rendering Template`
