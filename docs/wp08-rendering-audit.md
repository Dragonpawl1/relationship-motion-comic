# WP08 JSON2Video Rendering Audit

Status: passed_repository_review
Version: 1.0
Audit date: 2026-07-13
Implementation phase: WP08
Repository implementation status: completed
JSON2Video deployment status: not_connected
Live render status: not_run
Public publishing status: blocked_pending_e2e_validation

## 1. Purpose

This document records the repository-level audit of the WP08 JSON2Video rendering contract.

WP08 establishes the deterministic renderer required by the later Make automation and private end-to-end test.

This audit does not claim that a live JSON2Video render has already been submitted.

## 2. Audited Files

- `config/render-engine-config.json`
- `schemas/render-input.schema.json`
- `renderers/json2video/build_render_payload.py`
- `templates/json2video/movie-template-v1.json`
- `examples/render-input-waiting-by-the-door.json`
- `tests/wp08/validate_render_contract.py`
- `.github/workflows/contract-validation.yml`
- `docs/wp08-json2video-rendering-contract.md`
- `docs/architecture-wp08-addendum.md`
- `docs/decision-log-wp08-addendum.md`
- `docs/wp08-rendering-audit.md`

## 3. Provider Contract Audit

Verified configuration:

- provider: JSON2Video
- API version: v2
- create endpoint: `/v2/movies`
- status endpoint: `/v2/movies?project={project_id}`
- custom movie resolution
- high-quality rendering
- client-data correlation
- webhook support
- polling fallback

Secrets are absent from committed files.

Result:

`passed`

## 4. Render-Input Schema Audit

The schema requires:

- render job ID
- render idempotency key
- render revision
- template version
- accepted story database state
- complete WP06 story object
- approved scene-asset mappings
- background-audio configuration
- webhook configuration
- render options

Scene assets require:

- one mapping per scene
- approved status
- `assets-public` bucket
- HTTPS primary image
- optional HTTPS alternate image
- optional HTTPS environmental overlay

Result:

`passed`

## 5. Canonical Story Audit

The builder verifies:

- story schema version 1.0
- generated source-story status
- English language
- positive ending
- duration 22–32 seconds
- scene count 3–5
- exact scene order
- exact scene-duration total
- final resolution scene
- canonical style ID
- canonical character IDs
- canonical reference order
- active character freeze
- embedded-image-text prohibition

Result:

`passed`

## 6. Movie-Format Audit

Binding output:

- custom resolution
- width 1080
- height 1920
- 9:16 format
- high quality
- cache enabled by default
- MP4 output expected

The payload preserves:

- story ID
- render job ID
- render idempotency key
- render revision
- template version
- expected duration
- scene count
- expected Supabase output path

Result:

`passed`

## 7. Scene Assembly Audit

Verified:

- one provider scene per story scene
- preserved scene IDs
- preserved scene order
- preserved durations
- approved source image per scene
- deterministic element ordering
- optional alternate state
- optional environmental overlay
- zero to two dialogue elements

Result:

`passed`

## 8. Speech-Bubble Audit

Verified bubble rules:

- HTML renderer
- escaped dialogue
- no generated text in source image
- maximum 12 words
- correct dialogue order
- speaker must be visible
- character-specific accent
- fixed safe-area anchors
- responsive height
- responsive font reduction
- fade-in and fade-out
- no script insertion

Moki accent:

`#4C86C6`

Luma accent:

`#E982A1`

Result:

`passed`

## 9. Safe-Area Audit

Verified canvas:

`1080 × 1920`

Verified reserved margins:

- left 64 pixels
- top 120 pixels
- right 184 pixels
- bottom 300 pixels

All configured bubble anchors remain inside the defined safe region.

Result:

`passed`

## 10. Motion Audit

Verified implementations:

- static hold
- slow zoom
- slow pan
- slight shake
- alternate-image reaction
- alternate-image blush change
- alternate-image eye-close change
- environmental overlay

Verified fallback:

- missing alternate state → approved static primary image
- missing environmental overlay → approved static primary image

No complex character animation is invented.

Result:

`passed`

## 11. Transition Audit

Verified:

- cut omits transition object
- crossfade maps to 0.3-second fade xfade
- fade maps to 0.45-second fade xfade
- final scene omits outgoing transition
- final image receives 0.45-second fade-out

Actual provider timing remains subject to WP10 measurement.

Result:

`passed`

## 12. Audio Audit

Verified:

- disabled by default
- approved asset required when enabled
- `audio-public` bucket required
- HTTPS source required
- maximum volume 0.25
- default volume 0.12
- parent-duration matching
- looping
- fade-in and fade-out
- voiceover disabled

Result:

`passed`

## 13. Webhook and Polling Audit

Verified strategies:

- no webhook
- Dashboard connection ID
- direct HTTPS development endpoint

Connection ID and direct endpoint are mutually exclusive through the input schema.

Fallback polling configuration:

- five-second interval
- 600-second maximum
- done, error, and timeout terminal states

Result:

`passed`

## 14. Idempotency Audit

Verified contract:

- provider POST treated as non-idempotent
- WP07 render-key claim required before submission
- existing render job reused
- provider project ID persisted immediately
- retry checks existing project before new submission
- provider cache enabled but not used as an idempotency substitute

Result:

`passed`

## 15. Representative Fixture Audit

Fixture:

`examples/render-input-waiting-by-the-door.json`

Coverage:

- four scenes
- 26 seconds
- single bubble
- two-bubble dialogue
- static hold
- slow zoom
- alternate-image blush change
- cut
- crossfade
- final fade-out
- audio disabled
- webhook disabled

Result:

`passed`

## 16. Automated Validator Audit

Validator:

`tests/wp08/validate_render_contract.py`

The validator checks:

- JSON Schema compliance
- deterministic builder output
- scene count and duration
- client-data correlation
- safe-area placement
- dialogue count
- image count
- motion mapping
- transition mapping
- final fade-out
- disabled audio and webhook omission
- unapproved-asset rejection
- insecure-URL rejection
- dialogue-word-limit rejection
- incomplete asset-mapping rejection

GitHub workflow:

`.github/workflows/contract-validation.yml`

The workflow runs the validator and creates one API-shaped fixture payload without submitting it to JSON2Video.

Repository configuration result:

`passed`

Observed completed workflow result at audit time:

`not_observed`

## 17. Deployment Boundary Audit

WP08 repository implementation:

`completed`

JSON2Video credentials configured:

`not_verified`

JSON2Video provider connection:

`not_deployed`

Live render submission:

`not_run`

Make integration:

`pending_WP09`

Private end-to-end test:

`pending_WP10`

The repository does not describe these systems as deployed.

Result:

`passed`

## 18. Final Decision

Render-input contract:

`passed`

Deterministic payload builder:

`passed`

Safe-area system:

`passed`

Speech-bubble system:

`passed`

Motion and fallback mapping:

`passed`

Transition mapping:

`passed`

Audio contract:

`passed`

Webhook and polling contract:

`passed`

Render idempotency contract:

`passed`

Repository consistency:

`passed`

WP08 repository status:

`completed`

Live provider status:

`not_deployed`

Remaining WP08 repository blockers:

`none`

Operational prerequisite before WP10:

`connect_JSON2Video_through_WP09_and_run_private_render`

Next work package:

`WP09 – Make Automation`
