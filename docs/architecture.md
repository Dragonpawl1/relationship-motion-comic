# System Architecture – Moki & Luma

Status: configured_not_deployed
Version: 1.2
Implementation phase: WP08
Last updated: 2026-07-13
Canonical system status: active
Story contract status: completed
Supabase data-model status: completed_schema_not_applied
JSON2Video rendering-contract status: completed_template_not_deployed
Automation deployment status: not_deployed
Public publishing status: blocked_pending_e2e_validation

## 1. Purpose

This document defines the Phase 1 architecture for the automated Moki & Luma short-form video-production system.

It governs the integration between:

- GitHub
- Make
- OpenAI API
- Supabase Database
- Supabase Storage
- scene-image generation
- JSON2Video
- manual review
- Zernio
- TikTok
- Instagram Reels
- YouTube Shorts

The canonical visual system, WP06 story contract, WP07 database contract, and WP08 renderer contract are complete in the repository.

The live database, provider connections, Make scenarios, private publishing test, and public publishing remain undeployed.

## 2. Binding Architecture Principles

The system prioritizes:

1. consistency over complexity
2. validation before execution
3. idempotency before retries
4. private testing before public publishing
5. reusable assets before unnecessary generation
6. explicit status transitions
7. complete auditability
8. graceful fallback instead of complex animation
9. manual approval before publishing tests
10. low Phase 1 operating cost

No component may bypass:

- canonical character rules
- WP06 story and scene schemas
- semantic cross-field validation
- positive-ending requirements
- WP07 persistence constraints
- approved-asset requirements
- WP08 render-input validation
- render idempotency
- manual approval
- duplicate-post protection
- the development publishing gate

## 3. Sources of Truth

### GitHub

Source of truth for:

- architecture
- decisions
- content rules
- JSON Schemas
- prompts
- SQL schema
- renderer configuration
- deterministic payload builders
- validators
- fixtures
- audit records

### Supabase Database

Operational source of truth for:

- idempotency
- stories
- scenes
- generation runs
- validation results
- story fingerprints
- asset records
- scene-asset selections
- render jobs
- render outputs
- approval decisions
- publish jobs
- platform posts
- workflow errors

### Supabase Storage

Binary source of truth for:

- canonical reference images
- scene images
- approved audio
- rendered MP4 files

### External Providers

OpenAI and JSON2Video are execution providers, not authoritative workflow databases.

## 4. Canonical Repository Contracts

### WP06 – Story Generation

- `docs/story-generation-contract.md`
- `config/story-engine-config.json`
- `schemas/story.schema.json`
- `schemas/scene.schema.json`
- `prompts/story-generator-system.md`
- `prompts/story-generator-user-template.md`
- `tests/wp06/validate_story_contract.py`
- `docs/wp06-story-contract-audit.md`

### WP07 – Supabase Data Model

- `sql/schema.sql`
- `sql/seed_canonical_assets.sql`
- `sql/verify_wp07.sql`
- `config/database-config.json`
- `tests/wp07/validate_data_model.py`
- `docs/wp07-supabase-data-model.md`
- `docs/architecture-wp07-addendum.md`
- `docs/wp07-data-model-audit.md`

### WP08 – JSON2Video Rendering

- `config/render-engine-config.json`
- `schemas/render-input.schema.json`
- `renderers/json2video/build_render_payload.py`
- `templates/json2video/movie-template-v1.json`
- `examples/render-input-waiting-by-the-door.json`
- `tests/wp08/validate_render_contract.py`
- `docs/wp08-json2video-rendering-contract.md`
- `docs/architecture-wp08-addendum.md`
- `docs/wp08-rendering-audit.md`

Deprecated or placeholder paths must not be treated as alternate active contracts.

## 5. Current Readiness State

### Completed in Repository

- canonical Moki reference
- canonical Luma reference
- canonical couple-scale reference
- frozen character IDs
- frozen outfit IDs
- frozen style ID
- content categories
- story taxonomy
- motion limits
- WP05 consistency audit
- WP06 story-generation contract
- WP06 story and scene schemas
- WP06 prompts and examples
- WP06 validator and audit
- WP07 relational schema
- WP07 constraints, indexes, and RLS
- WP07 canonical asset seed
- WP07 verification scripts
- WP08 render-input schema
- WP08 deterministic JSON2Video builder
- WP08 speech-bubble and safe-area system
- WP08 motion and transition mappings
- WP08 validator and audit

### Not Yet Deployed

- WP07 schema in the live Supabase project
- Make production scenarios
- automatic story generation
- automatic asset resolution
- scene-image generation workflow
- JSON2Video provider connection
- live JSON2Video render
- render webhook or polling runtime
- approval interface
- Zernio publishing workflow
- private end-to-end test
- public publishing

## 6. End-to-End Phase 1 Flow

```text
Make Scheduler or Manual Trigger
→ create request_id, reserved_story_id, and workflow idempotency key
→ claim workflow idempotency in Supabase
→ select category and archetype
→ load recent-story exclusion context
→ build OpenAI request
→ resolve relative JSON Schema references
→ OpenAI structured story generation
→ parse JSON
→ validate story and scenes
→ run semantic, canonical, dialogue, visual, and novelty checks
→ persist generation run and validation results
→ persist story and normalized scenes
→ transition story to persisted
→ resolve reusable approved scene assets
→ generate missing scene assets when allowed
→ validate and register scene assets
→ select one approved primary image per scene
→ transition story to assets_ready
→ claim render idempotency key
→ construct WP08 render-input object
→ validate render input
→ build deterministic JSON2Video movie payload
→ store exact render request payload
→ submit JSON2Video movie
→ persist provider project ID immediately
→ receive webhook or poll bounded status endpoint
→ transfer completed MP4 to Supabase Storage
→ register render asset and output
→ run automated render quality checks
→ create manual approval record
→ reviewer approves private test, requests changes, or rejects
→ private or unlisted Zernio publishing test
→ persist external platform post ID
→ run WP10 end-to-end audit
→ later evaluate WP11 public launch gate
```

No direct path from rendering to public publishing exists.

## 7. Component Responsibilities

### 7.1 GitHub

GitHub stores all binding implementation contracts and tests.

Runtime secrets must not be committed.

### 7.2 Make

Make is the Phase 1 orchestrator.

Responsibilities:

- scheduling
- manual triggers
- identity and idempotency creation
- category and archetype selection
- OpenAI request assembly
- schema bundling
- provider calls
- validation routing
- Supabase persistence
- asset resolution
- scene-image generation calls
- WP08 render-input assembly
- payload-builder invocation
- JSON2Video submission
- webhook handling or polling
- output transfer
- approval-record creation
- Zernio calls after approval
- retry handling
- workflow-error persistence

Make must not invent undocumented states or bypass validation failures.

### 7.3 OpenAI API

OpenAI generates creative structured story content within the WP06 contract.

OpenAI may generate:

- title
- logline
- story metadata
- scene sequence
- concise English dialogue
- image briefs
- emotional beats
- approved motion IDs
- approved transition IDs

OpenAI may not decide:

- whether invalid output is accepted
- whether unapproved assets are used
- whether duplicate content proceeds
- whether a render is approved
- whether anything is published

### 7.4 Supabase Database

The database enforces:

- workflow state
- referential integrity
- idempotency
- duplicate protection
- persistence readiness
- asset identity
- render revisions
- approval history
- private-publishing gate
- platform-post persistence
- error auditability

The canonical schema is implemented in WP07 but remains unapplied to the live project.

### 7.5 Supabase Storage

Binding buckets:

- `assets-public`
- `audio-public`
- `renders-public`

Canonical keys:

```text
assets-public/canonical/moki/moki_standard_reference_v2.png
assets-public/canonical/luma/luma_standard_reference_v2.png
assets-public/canonical/couple/couple_scale_reference_v2.png
```

Production path patterns:

```text
assets-public/scenes/{story_id}/{scene_number}/{asset_id}.png
renders-public/{story_id}/{render_job_id}.mp4
audio-public/background/{audio_asset_id}.mp3
```

Replacing a binary under an immutable approved asset identity is forbidden.

### 7.6 Scene-Image Generation

Scene-image generation receives:

- approved canonical visual references
- scene composition
- location
- pose
- expression
- props
- negative-space requirement
- full-body and anatomy requirements

Generated images must not contain:

- speech bubbles
- dialogue
- captions
- panel numbers
- character names
- logos
- watermarks
- readable generated text

### 7.7 JSON2Video

JSON2Video receives one deterministic v2 movie payload.

Responsibilities:

- assemble 1080 × 1920 scenes
- apply supported image motion
- render HTML speech bubbles
- apply approved transitions
- mix approved optional background audio
- return project state and MP4 output

JSON2Video must not be expected to create missing character animation.

### 7.8 Manual Review

The reviewer inspects:

- story JSON
- validation results
- scene images
- rendered video
- dialogue readability
- visual identity
- publishing metadata
- target platform and visibility
- duplicate-check status

Allowed decisions:

- `pending_review`
- `approved_private_test`
- `changes_required`
- `rejected`

Public approval is unavailable.

### 7.9 Zernio

Zernio is the publishing gateway.

During development it may be used only for:

- private tests
- unlisted tests
- explicitly approved manual publishing tests

Automatic public publishing remains blocked.

## 8. Canonical Inputs

Every story and render uses:

- style ID: `plain_chubby_comic_v2`
- Moki character ID: `cat_moki_01`
- Luma character ID: `fox_luma_01`
- Moki reference ID: `ref_moki_standard_v2`
- Luma reference ID: `ref_luma_standard_v2`
- couple reference ID: `ref_couple_scale_v2`
- character freeze: `active`

Reference order is binding:

1. `ref_moki_standard_v2`
2. `ref_luma_standard_v2`
3. `ref_couple_scale_v2`

Deprecated IDs, unverified references, and unapproved outfits are rejected.

## 9. Story Request Assembly

Before OpenAI generation, Make supplies:

- reserved story ID
- requested archetype
- requested category
- requested secondary tags
- requested duration
- requested scene count
- novelty seed
- recent-story exclusion context
- optional creative constraint

These requested values are binding.

## 10. Story Schema Delivery

The repository story schema references:

`scene.schema.json`

Make must resolve the relative reference into a self-contained API schema before calling OpenAI.

An unresolved external reference must not be sent to the generation endpoint.

## 11. Story Validation Pipeline

Every candidate passes:

1. JSON syntax validation
2. story schema validation
3. scene schema validation
4. semantic cross-field validation
5. canonical-reference validation
6. dialogue validation
7. visual-producibility validation
8. novelty validation

Required semantic checks include:

- scene count equals array length
- scene IDs are consecutive
- scene numbers are consecutive
- final scene is a resolution
- scene durations equal story duration
- maximum 12 words per bubble
- bubble order is consecutive
- dialogue speaker appears in scene
- canonical references use binding order
- maximum three props
- long-distance tag and Boolean agree
- archetype metadata matches taxonomy
- positive ending exists
- deprecated values are absent

Failure blocks acceptance.

## 12. Story Generation Retry Policy

Maximum attempts:

`3`

Sequence:

1. initial generation
2. one structured repair
3. one complete regeneration
4. persistent failure becomes `validation_failed`

The original story ID and idempotency identity remain unchanged.

## 13. Identity and Idempotency

Workflow identity requires:

- request ID
- workflow idempotency key
- reserved story ID
- generation run ID

Render identity requires:

- render job ID
- render idempotency key
- render revision
- renderer template version

Publish identity requires:

- publish job ID
- publish idempotency key
- target platform
- publish revision

Duplicate keys return or continue an existing operation when the request hash matches.

Conflicting payload reuse fails.

## 14. Story State Machine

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

Database transition rules define permitted edges.

Future public states are absent.

## 15. Supabase Data Model

Binding tables:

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

A story may enter `persisted` only when its normalized scenes match its declared count, sequence, total duration, and resolution requirement.

## 16. Scene-Asset Resolution

Resolution order:

1. exact approved scene asset
2. compatible approved derivative
3. permitted static fallback
4. new generation when allowed
5. rejection when no compliant asset can be produced

Matching considers:

- characters
- outfits
- location
- pose
- emotional state
- props
- framing
- negative space
- motion capability
- canonical references

Only one passed primary image may be selected per scene.

## 17. Scene-Image Validation

Reject scene images containing:

- incorrect identity
- incorrect species markers
- incorrect outfit
- incorrect tail
- missing or duplicated anatomy
- child-sized Luma
- invalid relative scale
- unapproved shading complexity
- embedded text
- excessive background complexity

A failed image never reaches rendering.

## 18. WP08 Render Input

The deterministic builder receives one object matching:

`schemas/render-input.schema.json`

It includes:

- complete validated story
- current accepted story database state
- render identity and revision
- one approved HTTPS primary image per scene
- optional approved alternate image
- optional approved environmental overlay
- optional approved background audio
- webhook strategy
- render options

Provider credentials are not part of the object.

## 19. JSON2Video Movie Construction

Binding movie properties:

```text
resolution: custom
width: 1080
height: 1920
quality: high
cache: true by default
```

Each scene contains:

- primary image at z-index 0
- optional alternate image at z-index 1
- optional environmental overlay at z-index 5
- dialogue bubbles at z-index 20

The exact provider payload is persisted before submission.

## 20. Speech Bubbles and Safe Areas

Dialogue is rendered as HTML, not inside scene images.

Bubble rules:

- white rounded fill
- character-specific border and tail
- dark rounded bold text
- maximum 12 words
- escaped HTML
- fixed safe-area anchors

Accent colors:

- Moki: `#4C86C6`
- Luma: `#E982A1`

Safe margins:

- left 64 pixels
- top 120 pixels
- right 184 pixels
- bottom 300 pixels

The scene image must preserve matching negative space.

## 21. Motion and Fallbacks

Supported mappings:

- static hold → static image
- slow zoom → native image zoom
- slow pan → native image pan
- slight shake → subtle keyframes
- reaction, blush, or eye-close change → approved alternate image
- environmental motion → approved overlay

When an optional alternate or overlay is absent, the scene uses the approved static primary image.

No component invents complex character animation.

## 22. Transitions

- cut → no transition object
- crossfade → 0.3-second fade xfade
- fade → 0.45-second fade xfade
- final scene → no outgoing transition; final visual fades out

WP10 measures actual provider-rendered duration.

## 23. Background Audio

Background audio is disabled by default.

When enabled it requires:

- approved asset
- `audio-public` bucket
- HTTPS URL
- volume no greater than 0.25

Default volume is 0.12.

Voiceover is disabled in Phase 1.

## 24. Render Submission and Polling

Movie creation is treated as non-idempotent.

Before submission:

1. claim render idempotency key
2. search existing render job
3. reuse existing provider project when present
4. create only when absent
5. persist returned provider project ID immediately

Preferred completion mechanism:

`JSON2Video Dashboard webhook connection ID`

Fallback polling:

- every 5 seconds
- maximum 600 seconds
- terminal states done, error, timeout

## 25. Render Output and Quality Gate

Completed MP4 path:

```text
renders-public/{story_id}/{render_job_id}.mp4
```

Before manual review, confirm:

- provider status done
- MP4 exists
- width 1080
- height 1920
- duration 22–32 seconds
- story and render correlation matches
- scene count 3–5
- bubbles are readable
- bubbles do not cover faces
- approved audio only
- no duplicate selected output

Narrative and visual acceptance remains manual.

## 26. Publishing Gate

Current status:

`blocked_pending_e2e_validation`

Public publishing allowed:

`false`

Permitted development modes:

- private
- unlisted
- manual review without publishing

A publish job cannot be submitted without an `approved_private_test` decision.

Final blocker:

`wp10_private_end_to_end_test`

## 27. Duplicate Protection

### Story

- exact composite fingerprint uniqueness
- recent semantic novelty check

### Scene Asset

- one selected passed primary image per scene

### Render

- one active render per story, revision, and template
- one selected output per render job

### Publish

- one active publish job per render, platform, and revision
- unique external post ID per platform

## 28. Error Handling

Every workflow error records:

- timestamp
- workflow stage
- request ID
- story and scene when available
- provider and provider job ID
- error code
- sanitized message
- retryable flag
- attempt number
- resolution state

Secrets and raw authentication headers are never persisted.

## 29. Security and Versioning

Secrets remain in Make, Supabase protected configuration, or provider settings.

Historical records preserve:

- story schema version
- scene schema version
- prompt version
- story-engine version
- channel-config version
- database schema contract
- canonical reference IDs
- render template version
- render revision
- Make scenario version

Later changes must not silently reinterpret approved historical records.

## 30. Automated Repository Validation

`.github/workflows/contract-validation.yml` covers:

- WP06 story validation
- WP07 static data-model validation
- PostgreSQL schema application
- canonical asset seed
- transactional database verification
- WP08 render-input validation
- deterministic JSON2Video payload construction
- speech-bubble safe areas
- motion and transition mapping

Repository validation does not consume provider credits.

## 31. Work-Package Status

### WP05 – completed

Canonical character system and freeze.

### WP06 – completed

Story-generation contract, schemas, prompts, examples, validator, and audit.

### WP07 – completed_schema_not_applied

Relational data model, security, constraints, idempotency, seed, and verification assets.

Operational prerequisite before WP09 deployment:

`apply_and_verify_wp07_in_supabase`

### WP08 – completed_template_not_deployed

Render-input contract, deterministic payload builder, speech bubbles, safe areas, motions, transitions, audio, webhook contract, validator, and audit.

### WP09 – next

Make scenario architecture and provider integrations.

### WP10 – pending

Private end-to-end generation, rendering, approval, and publishing test.

### WP11 – pending

Public launch decision and monitored activation.

## 32. Completion State

Canonical visual system:

`completed`

WP06 story contract:

`completed`

WP07 database repository contract:

`completed_schema_not_applied`

WP08 renderer repository contract:

`completed_template_not_deployed`

Automation deployment:

`not_deployed`

Public publishing:

`blocked_pending_e2e_validation`

Next work package:

`WP09 – Make Automation`
