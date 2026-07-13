# System Architecture – Moki & Luma

Status: configured_not_deployed
Version: 1.1
Implementation phase: WP06
Last updated: 2026-07-13
Canonical system status: active
Story contract status: completed
Automation deployment status: not_deployed
Public publishing status: blocked_pending_e2e_validation

## 1. Purpose

This document defines the phase 1 technical architecture for the automated Moki & Luma short-form video production system.

It governs the integration between:

- Make
- OpenAI API
- Supabase Database
- Supabase Storage
- JSON2Video
- Zernio
- GitHub

The canonical visual system and WP06 story-generation contract are complete. Database, renderer, automation, approval, and publishing integrations remain undeployed until their later work packages are completed.

## 2. Binding Architecture Principles

The system must prioritize:

1. consistency over complexity
2. validation before execution
3. idempotency before retries
4. private testing before public publishing
5. reusable assets before unnecessary regeneration
6. explicit status transitions
7. complete auditability
8. graceful fallback instead of complex animation
9. manual approval before public launch
10. low phase 1 operating cost

No component may bypass:

- the canonical reference rules
- the WP06 story schemas
- semantic cross-field validation
- the positive-ending requirement
- the development publishing gate
- duplicate-post protection

## 3. Canonical WP06 Story Engine

The binding WP06 implementation consists of:

- contract: `docs/story-generation-contract.md`
- engine configuration: `config/story-engine-config.json`
- story schema: `schemas/story.schema.json`
- scene schema: `schemas/scene.schema.json`
- system prompt: `prompts/story-generator-system.md`
- user template: `prompts/story-generator-user-template.md`
- waiting example: `examples/story-example-waiting-by-the-door.json`
- sofa example: `examples/story-example-sofa-spot.json`
- shared-moon example: `examples/story-example-shared-moon.json`
- validator: `tests/wp06/validate_story_contract.py`
- audit: `docs/wp06-story-contract-audit.md`

These paths are canonical.

The following former placeholder paths are not active contracts and must not be used:

- `config/story-schema.json`
- `prompts/story-system.md`

## 4. Current Readiness State

### Ready

- canonical Moki reference
- canonical Luma reference
- canonical couple-scale reference
- frozen character IDs
- frozen outfit IDs
- frozen style ID
- content categories
- story taxonomy
- motion limits
- Supabase storage buckets
- WP05 consistency audit
- WP06 story-generation contract
- WP06 story and scene schemas
- WP06 prompts
- WP06 representative examples

### Not Yet Deployed

- Supabase relational schema
- Make production scenarios
- automatic story generation
- asset-selection service
- scene-image generation workflow
- JSON2Video production template
- render polling
- approval queue
- Zernio publishing workflow
- duplicate-post protection
- platform-post persistence
- end-to-end monitoring

## 5. High-Level Flow

The binding phase 1 flow is:

```text
Make Scheduler or Manual Trigger
→ Create reserved_story_id, request_id, and idempotency_key
→ Select target category and archetype
→ Load recent-story exclusion context
→ Build OpenAI request from system prompt and user template
→ Resolve story and scene schemas into one API-ready bundle
→ OpenAI structured story generation
→ JSON parsing
→ Story-schema and scene-schema validation
→ Semantic cross-field validation
→ Novelty validation
→ Canonical-reference validation
→ Persist story and scenes in Supabase
→ Resolve reusable scene assets
→ Generate missing scene assets when permitted
→ Validate and store scene assets
→ Build JSON2Video render payload
→ Submit render request
→ Poll render status
→ Store rendered video in Supabase Storage
→ Run automated quality checks
→ Create manual approval item
→ Private or unlisted publishing test through Zernio
→ Persist platform post identifiers
→ End-to-end audit
→ Public publishing gate decision
```

Public publishing is not part of the active development path until the WP10 gate has passed.

## 6. Component Responsibilities

### 6.1 GitHub

GitHub is the source of truth for:

- binding documentation
- JSON schemas
- prompts
- renderer templates
- SQL migrations
- workflow specifications
- test examples
- validators
- audit records

Runtime secrets must not be committed to GitHub.

### 6.2 Make

Make is the phase 1 workflow orchestrator.

Make is responsible for:

- scheduling
- manual test triggers
- reserved story-ID creation
- request-ID creation
- idempotency-key creation
- category and archetype selection
- loading recent production context
- bundling relative JSON Schema references
- calling OpenAI
- parsing and validating output
- one repair attempt when permitted
- one complete regeneration attempt when permitted
- writing to Supabase
- calling asset-generation services
- calling JSON2Video
- polling asynchronous jobs
- creating approval records
- calling Zernio after approval
- retry handling
- error routing
- status updates

Make must not invent undocumented status values or bypass a failed validation.

### 6.3 OpenAI API

OpenAI is responsible only for structured creative generation within the binding WP06 contract.

OpenAI may generate:

- title
- logline
- story metadata
- scene sequence
- concise English dialogue
- structured image briefs
- emotional beats
- motion selections
- transition selections

OpenAI must not decide:

- whether a story is accepted despite validation failure
- whether an unapproved reference may be used
- whether a duplicate story may proceed
- whether a video is published

The system prompt and user template are separate binding inputs.

### 6.4 Supabase Database

Supabase Database will become the operational source of truth for:

- stories
- scenes
- assets
- generation attempts
- render jobs
- render outputs
- approval decisions
- publish jobs
- platform posts
- workflow errors
- idempotency records

The relational schema is implemented in WP07.

### 6.5 Supabase Storage

Binding buckets:

- `assets-public`
- `audio-public`
- `renders-public`

Approved canonical asset keys:

- `assets-public/canonical/moki/moki_standard_reference_v2.png`
- `assets-public/canonical/luma/luma_standard_reference_v2.png`
- `assets-public/canonical/couple/couple_scale_reference_v2.png`

Recommended production paths:

```text
assets-public/scenes/{story_id}/{scene_number}/{asset_id}.png
renders-public/{story_id}/{render_id}.mp4
audio-public/background/{audio_asset_id}.mp3
```

File replacement under an immutable asset ID is forbidden.

### 6.6 JSON2Video

JSON2Video is responsible for:

- assembling 1080 × 1920 videos
- applying predefined camera motion
- adding speech bubbles and captions
- applying approved transitions
- adding the licensed background loop
- returning render status
- returning the rendered output

JSON2Video must not be expected to create missing character animation.

The binding template is implemented in WP08.

### 6.7 Zernio

Zernio is the publishing gateway.

During development, Zernio may be used only for:

- private tests
- unlisted tests
- explicitly approved manual publishing tests

Automatic public publishing remains blocked until the WP10 gate passes.

### 6.8 Manual Approval

The reviewer must be able to inspect:

- story JSON
- validation results
- scene images
- final video
- publishing metadata
- target platforms
- duplicate-check result

Allowed approval states:

- `pending_review`
- `approved_private_test`
- `changes_required`
- `rejected`

A future `approved_public` state must remain unavailable until a later decision activates public publishing.

## 7. Canonical Inputs

Every production story must use:

- style ID: `plain_chubby_comic_v2`
- Moki character ID: `cat_moki_01`
- Luma character ID: `fox_luma_01`
- Moki reference ID: `ref_moki_standard_v2`
- Luma reference ID: `ref_luma_standard_v2`
- couple reference ID: `ref_couple_scale_v2`
- character freeze: `active`

The system must reject:

- deprecated style IDs
- deprecated character IDs
- deprecated reference IDs
- references without passed storage verification
- canonical reference-order violations
- unapproved outfits

## 8. Story Request Assembly

Before generation, Make supplies:

- `reserved_story_id`
- `requested_archetype_id`
- `requested_primary_category`
- `requested_secondary_tags_json`
- `requested_duration_seconds`
- `requested_scene_count`
- `novelty_seed`
- `recent_story_summaries_json`
- optional creative constraint

The requested category, archetype, duration, scene count, and reserved story ID are binding.

## 9. Schema Delivery

The repository story schema references:

`scene.schema.json`

Before the OpenAI request, Make must resolve the relative reference and produce a self-contained schema bundle.

An unresolved external schema reference must not be sent to the generation endpoint.

Repository schemas remain separately versioned as the binding sources.

## 10. Validation Pipeline

Every candidate passes through:

1. JSON syntax validation
2. `schemas/story.schema.json`
3. `schemas/scene.schema.json`
4. semantic cross-field validation
5. canonical-reference validation
6. dialogue validation
7. visual-producibility validation
8. novelty validation

Semantic checks include:

- `scene_count` equals `scenes.length`
- scene IDs are `scene_1` through `scene_n`
- scene numbers are 1 through n
- final scene function is `resolution`
- scene durations sum exactly to total duration
- dialogue contains no more than 12 words per bubble
- bubble order is consecutive
- dialogue speakers appear in the scene character plan
- canonical references use the binding order
- prop count does not exceed three
- long-distance Boolean and tag agree
- archetype metadata matches the approved mapping
- no deprecated value is active
- the ending is positive

Failure at any required layer blocks acceptance.

## 11. Generation Retry Policy

Maximum automatic generation attempts:

`3`

Recommended sequence:

1. initial generation
2. one structured repair attempt
3. one complete regeneration attempt
4. route persistent failure to `validation_failed`

The original reserved story ID and idempotency key must be retained.

## 12. Identity and Idempotency

Every workflow execution requires:

- `request_id`
- `idempotency_key`
- `reserved_story_id`
- `generation_run_id`

Every renderer request requires:

- `render_job_id`
- `render_idempotency_key`

Every publishing request requires:

- `publish_job_id`
- `publish_idempotency_key`
- target platform

Duplicate keys must return the existing record rather than create a second job.

## 13. Story State Machine

Allowed development story states:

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

Future public states remain inactive until the public publishing gate passes.

## 14. Scene Asset Resolution

Resolution order:

1. search for an exact approved scene asset
2. search for a compatible approved derivative asset
3. use a permitted static fallback
4. generate a new asset only when allowed
5. reject the scene when no compliant asset can be produced

Asset matching must consider:

- characters
- outfits
- location
- pose
- emotional state
- props
- camera framing
- negative space
- motion capability
- canonical references

No selected asset may contain generated dialogue or speech bubbles.

## 15. Scene Image Validation

A scene image must be rejected when it contains:

- incorrect character identity
- incorrect species markers
- incorrect outfit
- incorrect tail
- missing limbs or feet
- duplicated limbs or tails
- child-sized Luma
- invalid relative scale
- complex unapproved shading
- embedded text
- a background too complex for the scene

A failed image must not be passed to rendering.

## 16. Render Assembly and Polling

The render builder receives only validated stories and validated assets.

Required render inputs:

- story ID
- scene order
- scene durations
- scene asset URLs
- dialogue overlay plan
- bubble anchors and order
- motion IDs
- transitions
- approved background audio
- output resolution
- safe-area template ID

The exact render payload must be stored before submission.

Renderer polling must:

- persist the external job ID immediately
- use bounded polling intervals
- stop after a configured maximum duration
- preserve provider errors
- check idempotency before creating another job

## 17. Automated Quality Gates

Before manual review, the system must confirm:

- video exists
- width is 1080
- height is 1920
- duration is 22–32 seconds
- scene count is 3–5
- dialogue overlays exist where required
- audio asset is approved
- output belongs to the correct story and render revision
- no duplicate render output is selected

Narrative and visual quality still require human review in phase 1.

## 18. Publishing Gate

Current public publishing status:

`blocked_pending_e2e_validation`

Public publishing allowed:

`false`

Permitted development modes:

- private
- unlisted
- manual review without publishing

Before public publishing can be activated, all conditions from Decision 033 must pass.

The final blocker is:

`wp10_private_end_to_end_test`

No workflow may route directly from rendering to public publishing.

## 19. Duplicate Protection

Duplicate protection is required at three levels.

### Story

Compare:

- title
- logline
- archetype
- role assignment
- dialogue punchline
- scene sequence
- resolution

### Render

One active render job per:

- story ID
- render revision
- template version

### Publish

One active or successful publish job per:

- render ID
- platform
- publish revision

A platform post ID must be persisted before publishing is considered complete.

## 20. Error Handling

Every error record must contain:

- error ID
- timestamp
- workflow stage
- request ID
- story ID when available
- scene ID when available
- provider
- provider job ID when available
- error code
- sanitized message
- retryable flag
- attempt number
- resolution status

Secrets and raw authentication headers must never be persisted.

## 21. Security and Versioning

Secrets must remain in protected provider or Make configuration.

Every production record must preserve:

- story schema version
- scene schema version
- prompt version
- story-engine config version
- channel-config version
- canonical reference IDs
- renderer template version
- Make scenario version

A later change must not silently alter an approved historical record.

## 22. Work-Package Boundaries

### WP06 – completed

- story-generation contract
- story and scene schemas
- story-engine configuration
- system prompt and user template
- representative examples
- architecture
- publishing safety decision
- contract validator and audit

### WP07

- Supabase relational schema
- constraints
- indexes
- policies
- test records

### WP08

- JSON2Video template
- safe areas
- speech bubbles
- transitions
- background music

### WP09

- Make automation
- provider integrations
- retries
- idempotency
- approval queue

### WP10

- private end-to-end test
- duplicate protection test
- private or unlisted publishing test
- activation audit

### WP11

- public launch gate
- platform activation
- monitored publishing

## 23. Completion State

WP06 architecture and story contract:

`completed`

Automation deployment:

`not_deployed`

Next work package:

`WP07 – Supabase Data Model`
