# System Architecture – Moki & Luma

Status: configured_not_deployed
Version: 1.0
Implementation phase: WP06
Last updated: 2026-07-13
Canonical system status: active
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

The architecture converts a validated story request into structured scenes, visual assets, a rendered vertical video, a reviewable output, and eventually a platform post.

The canonical character system is ready. The automation described here remains a design contract until WP07–WP10 are implemented and tested.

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
- the story JSON contract
- the positive-ending requirement
- the development publishing gate
- duplicate-post protection

## 3. Current Readiness State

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

### Configured in WP06

- end-to-end architecture
- story JSON schema
- story-system prompt
- story-contract fixtures
- story-contract audit
- development publishing gate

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

## 4. High-Level Flow

The binding phase 1 flow is:

```text
Make Scheduler or Manual Trigger
→ Create request_id and idempotency_key
→ Select target content category
→ Load recent-story distribution and duplicate context
→ OpenAI story generation
→ JSON parsing
→ JSON Schema validation
→ Cross-field business-rule validation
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

Public publishing is not part of the active development path until WP10 has passed.

## 5. Component Responsibilities

### 5.1 GitHub

GitHub is the source of truth for:

- binding documentation
- JSON schemas
- prompts
- renderer templates
- SQL migrations
- workflow specifications
- test fixtures
- audit records

Runtime secrets must not be committed to GitHub.

### 5.2 Make

Make is the phase 1 workflow orchestrator.

Make is responsible for:

- scheduling
- manual test triggers
- request ID creation
- idempotency-key creation
- category selection
- loading recent production context
- calling OpenAI
- validating structured output
- writing to Supabase
- calling asset-generation services
- calling JSON2Video
- polling asynchronous jobs
- creating approval records
- calling Zernio after approval
- retry handling
- error routing
- status updates

Make must not invent story, asset, render, or publishing status values outside the documented state machines.

### 5.3 OpenAI API

OpenAI is responsible only for structured creative generation within the binding story contract.

OpenAI may generate:

- story concept
- title
- scene sequence
- concise English dialogue
- renderer-independent scene prompts
- negative prompts
- caption
- hashtags

OpenAI must not decide:

- whether a story is published
- whether an invalid story is accepted
- whether an unapproved reference may be used
- whether a failed validation may be skipped
- whether a duplicate story may proceed

All OpenAI output must be validated before persistence or downstream execution.

### 5.4 Supabase Database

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

### 5.5 Supabase Storage

Binding buckets:

- `assets-public`
- `audio-public`
- `renders-public`

Approved canonical asset keys:

- `assets-public/canonical/moki/moki_standard_reference_v2.png`
- `assets-public/canonical/luma/luma_standard_reference_v2.png`
- `assets-public/canonical/couple/couple_scale_reference_v2.png`

Future production asset paths must be deterministic and derived from immutable IDs.

Recommended path structure:

```text
assets-public/scenes/{story_id}/{scene_index}/{asset_id}.png
renders-public/{story_id}/{render_id}.mp4
audio-public/background/{audio_asset_id}.mp3
```

File replacement under an existing immutable asset ID is forbidden.

### 5.6 JSON2Video

JSON2Video is responsible for:

- assembling 1080 × 1920 videos
- applying predefined camera motion
- adding speech bubbles and captions
- applying approved transitions
- adding the licensed background loop
- returning render status
- returning the rendered output

JSON2Video must not be expected to create missing character animation.

The renderer may use only:

- existing scene images
- approved overlays
- prepared frame sequences
- predefined text layouts
- predefined camera movement
- predefined transitions

The binding template is implemented in WP08.

### 5.7 Zernio

Zernio is the publishing gateway.

During development, Zernio may be used only for:

- private tests
- unlisted tests
- approved manual publishing tests

Public automatic publishing remains blocked until the WP10 gate passes.

### 5.8 Manual Approval

The manual approval gate is mandatory before any development video is published.

The reviewer must be able to inspect:

- story JSON
- scene images
- final video
- caption
- hashtags
- target platforms
- duplicate-check result
- validation results

Allowed approval states:

- `pending_review`
- `approved_private_test`
- `approved_public`
- `changes_required`
- `rejected`

`approved_public` must remain unavailable until the public publishing gate is activated by a later decision.

## 6. Canonical Inputs

Every production story must use:

- style ID: `plain_chubby_comic_v2`
- Moki character ID: `cat_moki_01`
- Luma character ID: `fox_luma_01`
- Moki reference ID: `ref_moki_standard_v2`
- Luma reference ID: `ref_luma_standard_v2`
- couple reference ID: `ref_couple_scale_v2`
- Moki outfit ID: `blue_hoodie_dark_trousers_v2`
- Luma outfit ID: `pink_hoodie_dark_trousers_v2`

The system must reject:

- deprecated style IDs
- deprecated character IDs
- deprecated reference IDs
- references without passed storage verification
- unapproved outfits
- canonical priority-order violations

## 7. Trigger Types

Approved trigger types:

### Manual Development Trigger

Used for:

- schema tests
- prompt tests
- asset tests
- render tests
- publishing tests

### Scheduled Production Trigger

May be activated only after WP10.

### Retry Trigger

May resume a failed workflow only from a documented recoverable state.

A retry must use the original:

- request ID
- story ID
- idempotency key
- target platforms
- canonical IDs

## 8. Identity and Idempotency

Every workflow execution requires:

- `request_id`
- `idempotency_key`
- `story_id`
- `generation_run_id`

Every renderer request requires:

- `render_job_id`
- `render_idempotency_key`

Every publishing request requires:

- `publish_job_id`
- `publish_idempotency_key`
- target platform

Recommended key patterns:

```text
request:{request_id}
story:{story_id}:generation:{generation_run_number}
render:{story_id}:{render_revision}
publish:{render_id}:{platform}:{publish_revision}
```

Before creating a new downstream job, Make must check whether the idempotency key already exists.

Duplicate keys must return the existing record rather than create a second job.

## 9. Category Selection

The category selector operates before OpenAI generation.

Target rolling distribution across ten approved stories:

- `sweet_everyday`: 4
- `cheeky_romantic`: 3
- `light_misunderstanding`: 3

Temporary long-distance content:

- is not a primary category
- uses secondary tag `temporary_long_distance`
- targets approximately 5–10 percent of approved stories

The selected category and required tags are passed into the story prompt as fixed inputs.

OpenAI must not override them.

## 10. Story Validation Pipeline

Every story passes through two validation layers.

### Layer 1 – JSON Schema Validation

Validation target:

`config/story-schema.json`

This checks:

- required fields
- types
- enums
- string patterns
- array limits
- numeric limits
- additional-property rejection
- canonical IDs
- motion IDs
- transition IDs
- location IDs

### Layer 2 – Cross-Field Business Validation

The following rules require procedural validation:

- `scene_count` equals the number of scenes
- scene indexes are sequential and start at 1
- the sum of scene durations equals `duration_seconds`
- the final scene function is `resolution`
- the ending is positive
- secondary tag requirements are met
- long-distance stories use compatible locations
- all dialogue speakers are present in the scene
- outfit IDs match present characters
- canonical reference IDs match present characters
- no scene requests embedded text
- maximum important props per scene is 3
- no exact or near-duplicate recent story exists

Failure at either layer blocks persistence as an approved story.

## 11. Story State Machine

Allowed story states:

```text
draft_request
generating
validation_failed
validated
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

Future public states, inactive until WP10 passes:

```text
approved_public
public_publish_pending
public_published
```

Required transitions:

```text
draft_request → generating
generating → validation_failed | validated
validated → persisted
persisted → asset_resolution_pending
asset_resolution_pending → assets_ready | validation_failed
assets_ready → render_pending
render_pending → rendering
rendering → rendered | render_failed
rendered → pending_review | quality_check_failed
pending_review → approved_private_test | changes_required | rejected
approved_private_test → private_test_published
```

Invalid state jumps must be rejected.

## 12. Scene Asset Resolution

Each scene declares an asset strategy:

- `existing_only`
- `prefer_existing`
- `generate_if_missing`

Resolution order:

1. search for an exact approved scene asset
2. search for a compatible approved derivative asset
3. use a permitted static fallback
4. generate a new asset only when the scene permits generation
5. reject the scene when no compliant asset can be produced

Asset matching must consider:

- characters
- outfits
- location
- pose
- emotional state
- required props
- camera framing
- negative-space requirement
- motion capability
- canonical reference IDs

No selected asset may contain generated dialogue or speech bubbles.

## 13. Scene Image Generation

A new scene image may be generated only when:

- the story passed validation
- the scene passed validation
- canonical references are available
- storage verification passed
- character freeze is active
- the image prompt contains no embedded-text request
- the scene is compatible with complete anatomy
- the asset strategy permits generation

The image-generation result must be reviewed for:

- Moki identity
- Luma identity
- species distinction
- body scale
- correct outfits
- correct tails
- complete limbs and feet
- minimal background
- negative space
- absence of text

A failed image is not passed to rendering.

## 14. Render Payload Assembly

The render builder receives only validated data.

Required payload inputs:

- story ID
- scene order
- scene durations
- scene asset URLs
- dialogue
- speech-bubble speaker mapping
- motion IDs
- transitions
- background audio ID
- output resolution
- safe-area template ID

The render payload must be stored before submission so the request can be reproduced.

## 15. Render Polling

Renderer jobs are asynchronous.

Polling rules:

- persist external render job ID immediately
- use bounded polling intervals
- stop after the configured maximum duration
- treat terminal failure as `render_failed`
- do not create a second render job before checking the idempotency key
- preserve the provider response for diagnostics

Recommended phase 1 polling schedule:

- first check after 10 seconds
- then every 20 seconds
- maximum total wait: 20 minutes

The exact production values are configured during WP08 and WP09.

## 16. Automated Quality Gates

Before manual review, the system must confirm:

- video exists
- video is readable
- width is 1080
- height is 1920
- duration is between 22 and 32 seconds
- scene count is between 3 and 5
- audio asset is approved
- caption is present
- hashtags are present
- render output is associated with the correct story
- no duplicate render output is selected

Visual and narrative quality still require human review during phase 1.

## 17. Publishing Gate

Current public publishing status:

`blocked_pending_e2e_validation`

Current public publishing permission:

`false`

Permitted development modes:

- private
- unlisted
- manual review without publishing

Before public publishing can be activated, all conditions from Decision 033 must pass.

The final development blocker is:

`wp10_private_end_to_end_test`

No Make path may route directly from render completion to public publishing.

## 18. Duplicate Protection

Duplicate protection is required at three levels.

### Story Duplicate Protection

Compare against recent approved stories using:

- normalized title
- archetype ID
- primary category
- scene-function sequence
- dialogue similarity
- concept summary similarity

### Render Duplicate Protection

One active render job per:

- story ID
- render revision
- template version

### Publish Duplicate Protection

One active or successful publish job per:

- render ID
- platform
- publish revision

A platform post ID must be persisted before the publish job is considered complete.

## 19. Retry Policy

Retries are permitted only for recoverable failures.

### Recoverable

- timeout
- temporary provider error
- rate limit
- network failure
- asynchronous provider delay
- transient storage error

### Non-Recoverable Without Revision

- invalid JSON
- schema violation
- canonical reference violation
- unsafe content
- unsupported motion
- missing positive ending
- duplicate story
- rejected image anatomy
- public publishing gate blocked

Default retry policy:

- maximum automatic attempts: 3
- exponential delay
- preserve original idempotency key
- record every attempt
- route final failure to manual review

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
- sanitized error message
- retryable flag
- attempt number
- resolution status

Secrets and raw authentication headers must never be stored in error records.

## 21. Observability

Required phase 1 metrics:

- stories requested
- schema-validation pass rate
- business-validation pass rate
- asset reuse rate
- asset-generation pass rate
- render success rate
- average render duration
- approval rate
- retry rate
- workflow failure rate
- duplicate-prevention count
- cost per approved video
- private publishing success rate

Public engagement metrics are introduced only after launch.

## 22. Security and Secrets

Secrets must be stored in:

- Make connection vaults
- Supabase secret management where applicable
- provider-specific protected configuration

Secrets must not be stored in:

- GitHub files
- story JSON
- scene prompts
- renderer payload logs
- error messages
- public Supabase buckets

Service access must follow least privilege.

## 23. Versioning

Every production record must preserve:

- story schema version
- story prompt version
- channel-config version
- canonical reference IDs
- renderer template version
- automation scenario version

A later change must not silently alter an already-approved story or render.

## 24. Work-Package Boundaries

### WP06

- architecture
- publishing gate
- story JSON contract
- story prompt
- fixtures
- contract audit

### WP07

- Supabase SQL schema
- constraints
- indexes
- policies
- test records

### WP08

- JSON2Video template
- safe areas
- speech bubbles
- transitions
- music integration

### WP09

- Make automation
- provider integrations
- retries
- idempotency
- approval queue

### WP10

- private end-to-end test
- duplicate protection test
- publishing test
- activation audit

### WP11

- public launch gate
- platform activation
- monitored publishing

## 25. WP06 Completion Criteria

WP06 is complete only when:

- this architecture is committed
- `config/story-schema.json` is configured
- `prompts/story-system.md` is configured
- the development publishing gate is active
- three representative fixtures validate
- `docs/wp06-story-contract-audit.md` records a passed result
- public publishing remains blocked
