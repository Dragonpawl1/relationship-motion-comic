# System Architecture Addendum – WP08 JSON2Video Rendering

Status: configured_not_deployed
Version: 1.0
Implementation phase: WP08
Last updated: 2026-07-13
WP06 story contract status: completed
WP07 database contract status: completed_schema_not_applied
WP08 repository implementation status: completed
JSON2Video deployment status: not_connected
Public publishing status: blocked_pending_e2e_validation

## 1. Purpose

This addendum extends `docs/architecture.md` with the binding JSON2Video rendering architecture.

WP08 converts one validated story and its approved scene assets into a deterministic JSON2Video API v2 movie request.

## 2. Canonical Files

- renderer configuration: `config/render-engine-config.json`
- render-input schema: `schemas/render-input.schema.json`
- payload builder: `renderers/json2video/build_render_payload.py`
- reference movie shape: `templates/json2video/movie-template-v1.json`
- representative input: `examples/render-input-waiting-by-the-door.json`
- validator: `tests/wp08/validate_render_contract.py`
- rendering contract: `docs/wp08-json2video-rendering-contract.md`
- decisions: `docs/decision-log-wp08-addendum.md`
- audit: `docs/wp08-rendering-audit.md`

The Python payload builder is the runtime source of truth.

## 3. Rendering Flow

```text
WP07 story status reaches assets_ready
→ Make claims render idempotency key
→ Make creates or reuses render_jobs record
→ Make loads complete story JSON
→ Make loads one selected approved scene image per scene
→ Make optionally loads approved alternate images and overlays
→ Make optionally loads approved background audio
→ render-input object is validated
→ deterministic builder creates JSON2Video movie payload
→ exact payload is stored in render_jobs.request_payload
→ POST /v2/movies
→ returned provider project ID is persisted immediately
→ webhook or bounded polling tracks completion
→ completed MP4 is downloaded or transferred to Supabase Storage
→ render asset and render_outputs record are created
→ automated quality checks run
→ story enters pending_review
```

## 4. Separation of Responsibilities

### Make

Responsible for:

- database reads and writes
- idempotency claims
- URL resolution
- render-input construction
- invoking the builder
- JSON2Video API submission
- provider project-ID persistence
- webhook handling or polling
- output transfer to Supabase
- status updates
- error routing

### Payload Builder

Responsible for:

- semantic input checks
- deterministic scene ordering
- scene-image elements
- bubble HTML and timing
- safe-area placement
- motion mapping
- fallback behavior
- transition mapping
- optional background audio
- webhook export shape
- client-data correlation

### JSON2Video

Responsible for:

- assembling the 1080 × 1920 MP4
- applying supported image motion
- rendering HTML speech bubbles
- applying transitions and fades
- mixing approved background audio
- returning render status and output URL

### Supabase

Responsible for:

- render idempotency
- render job state
- exact request payload
- provider project ID
- output asset identity
- QA metadata
- selection state
- approval relationship

## 5. Render Input Boundary

The renderer accepts only data matching:

`schemas/render-input.schema.json`

The input combines:

- complete WP06 story object
- current WP07 story state
- approved scene-asset URLs
- render identity and revision
- optional audio
- optional webhook configuration

The input does not contain provider secrets.

## 6. Deterministic Builder Boundary

The builder must produce the same logical movie payload for the same validated input.

Permitted differences are limited to JSON formatting when compact output is requested.

The builder must not:

- create story dialogue
- alter story order
- change scene durations
- select unapproved assets
- invent animation
- add public publishing metadata
- call JSON2Video directly
- persist secrets

## 7. Layer Model

Scene layers are ordered as follows:

```text
z-index 0: primary scene image
z-index 1: optional approved alternate-state image
z-index 5: optional approved transparent environmental overlay
z-index 20: renderer-created speech bubbles
```

No image layer contains generated text.

## 8. Safe-Area Architecture

The rendered canvas is 1080 × 1920.

Reserved margins:

- left: 64 pixels
- top: 120 pixels
- right: 184 pixels
- bottom: 300 pixels

The larger right and bottom margins protect platform UI regions.

Approved dialogue anchors are stored in `config/render-engine-config.json` and reproduced by the builder.

Scene-image generation must reserve negative space matching the requested anchor.

## 9. Motion Architecture

Native image effects are used where reliable:

- static image
- slow zoom
- slow left or right pan

Subtle keyframes are used only for:

- slight shake

Alternate approved images are used for:

- two-frame reaction
- blush change
- eye-close change

When no approved alternate is available, the scene remains static.

This fallback is intentional and must not be treated as a failure.

## 10. Transition Architecture

- cut: no provider transition object
- crossfade: 0.3-second fade xfade
- fade: 0.45-second fade xfade
- final scene: no outgoing transition; final visual fades out

WP10 must measure actual rendered timing because provider transition behavior may slightly affect the final duration.

## 11. Speech-Bubble Architecture

Speech bubbles are HTML elements generated by the builder.

Advantages:

- deterministic character-specific borders
- deterministic rounded shape
- deterministic tail position
- escaped dialogue
- responsive font reduction
- fixed safe-area anchors
- no dependency on text inside images

The preferred font is Nunito. Browser-safe fallbacks are included.

## 12. Audio Architecture

Phase 1 background audio is optional and disabled by default.

Audio may be included only from an approved `audio-public` asset.

Voiceover is unavailable in Phase 1.

## 13. Provider Job State

JSON2Video provider statuses map to WP07 as follows:

```text
queued  → submitted
running → rendering
done    → succeeded
error   → failed
timeout → timed_out
```

The provider project ID must be written immediately after movie creation.

## 14. Webhook and Polling Architecture

Preferred:

`JSON2Video Dashboard connection ID`

Development alternative:

`direct HTTPS Make webhook endpoint`

Fallback:

- poll every 5 seconds
- maximum 600 seconds
- stop at done, error, or timeout

A webhook and a direct endpoint must not be sent simultaneously.

## 15. Idempotency Architecture

Movie creation is treated as non-idempotent.

Before a POST request:

1. claim the WP07 render idempotency key
2. search for an existing active render job
3. continue polling the existing provider project when found
4. create a new provider project only when none exists
5. store the returned project ID before any subsequent network operation

Provider caching reduces repeated rendering cost but does not replace this process.

## 16. Output Persistence

The completed movie is stored under:

```text
renders-public/{story_id}/{render_job_id}.mp4
```

The database stores:

- output asset ID
- render job relationship
- story relationship
- output revision
- dimensions
- duration
- QA summary
- selected state

## 17. Automated Quality Gate

Before manual review, confirm:

- provider status done
- MP4 exists
- width 1080
- height 1920
- duration 22–32 seconds
- story and render IDs match client-data
- scene count 3–5
- dialogue bubbles present where required
- no bubble covers a face
- approved audio only
- no duplicate selected output

## 18. Error Routing

Errors are persisted in WP07 `workflow_errors` using stages:

- render_payload
- render_submission
- render_polling
- render_quality_check

Provider authentication headers and API keys must never be stored.

## 19. Security Boundary

Secrets remain in Make or provider configuration:

- JSON2Video API key
- Supabase service-role key
- Make webhook secrets

Movie `client-data` may contain correlation identifiers but no credentials or personal data.

## 20. Current Boundary

WP08 repository contract:

`completed`

JSON2Video connection:

`not_deployed`

Live render:

`not_run`

Make automation:

`pending_WP09`

Private end-to-end render validation:

`pending_WP10`

Public publishing:

`blocked_pending_e2e_validation`

Next work package:

`WP09 – Make Automation`
