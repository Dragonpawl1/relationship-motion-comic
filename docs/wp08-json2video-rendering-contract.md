# WP08 JSON2Video Rendering Contract – Moki & Luma

Status: completed_template_not_deployed
Version: 1.0
Project phase: phase_1
Last updated: 2026-07-13
Provider: JSON2Video API v2
Template ID: json2video_moki_luma_v1
Live provider validation: pending_WP10
Public publishing: blocked_pending_e2e_validation

## 1. Purpose

This document defines the binding renderer contract that converts one validated WP06 story and approved WP07 scene assets into one JSON2Video v2 movie payload.

WP08 governs:

- 1080 × 1920 movie construction
- deterministic scene ordering
- scene-image placement
- speech-bubble rendering
- dialogue timing
- safe areas
- simple camera motion
- alternate-state image changes
- transitions
- optional approved background audio
- webhook correlation
- render idempotency requirements
- output quality gates

## 2. Canonical Files

- renderer configuration: `config/render-engine-config.json`
- render-input schema: `schemas/render-input.schema.json`
- deterministic builder: `renderers/json2video/build_render_payload.py`
- movie reference template: `templates/json2video/movie-template-v1.json`
- representative input: `examples/render-input-waiting-by-the-door.json`
- validator: `tests/wp08/validate_render_contract.py`
- architecture addendum: `docs/architecture-wp08-addendum.md`
- decision record: `docs/decision-log-wp08-addendum.md`
- audit: `docs/wp08-rendering-audit.md`

The deterministic builder is the runtime source of truth.

The JSON reference template documents the expected provider payload shape but does not replace the builder.

## 3. Provider Contract

Binding provider endpoint:

`POST https://api.json2video.com/v2/movies`

Binding status endpoint:

`GET https://api.json2video.com/v2/movies?project={project_id}`

Authentication:

- `x-api-key` header
- secret stored in Make or protected provider configuration
- secret never committed to GitHub

The create endpoint returns a JSON2Video project ID before rendering finishes.

The project ID must be persisted immediately in the WP07 `render_jobs.external_job_id` field.

## 4. Payload Construction Strategy

WP08 uses:

`deterministic_payload_builder`

Reason:

- stories contain 3–5 scenes
- durations are numeric and dynamic
- every scene may contain zero, one, or two bubbles
- scene assets differ per story
- motion fallbacks depend on available approved assets
- a static saved provider template would require fragile conditional scene logic

A saved JSON2Video template may be added later for visual editing convenience, but it is not required for the Phase 1 runtime.

## 5. Render Input Contract

The builder accepts exactly one object matching:

`schemas/render-input.schema.json`

Required inputs include:

- render job ID
- render idempotency key
- render revision
- template version
- current story database state
- complete validated WP06 story payload
- one approved primary image per scene
- optional approved alternate image per scene
- optional approved environmental overlay per scene
- optional approved background audio
- optional webhook strategy
- render options

Every primary scene image URL must:

- use HTTPS
- be publicly retrievable by JSON2Video
- belong to an approved `assets-public` asset record
- map to exactly one story scene

## 6. Movie Format

Binding movie properties:

```text
resolution: custom
width: 1080
height: 1920
aspect ratio: 9:16
quality: high
cache: true by default
```

The builder places the following correlation values in `client-data`:

- story ID
- render job ID
- render idempotency key
- render revision
- template version
- story schema version
- expected duration
- scene count
- expected Supabase output bucket
- expected Supabase output path

Expected output path:

```text
renders-public/{story_id}/{render_job_id}.mp4
```

## 7. Scene Construction

The builder preserves:

- story scene order
- scene IDs
- scene durations
- dialogue order
- motion selection
- transition selection

Every scene contains:

1. one approved primary scene image
2. optional alternate-state image
3. optional transparent environmental overlay
4. zero to two renderer-created speech bubbles

Binding scene background:

`#F7F1E8`

The image is the lowest visual layer.

Speech bubbles use z-index 20.

## 8. Safe-Area System

Canvas:

```text
x: 0
y: 0
width: 1080
height: 1920
```

Reserved content margins:

```text
left: 64 px
top: 120 px
right: 184 px
bottom: 300 px
```

The right margin protects the common social-platform action column.

The bottom margin protects platform captions, account metadata, and controls.

Approved bubble anchors:

| Anchor | X | Y | Width |
|---|---:|---:|---:|
| upper_left | 64 | 140 | 430 |
| upper_center | 180 | 130 | 720 |
| upper_right | 466 | 140 | 430 |
| middle_left | 64 | 610 | 430 |
| middle_right | 466 | 610 | 430 |

The source image must preserve negative space matching the selected bubble anchor.

## 9. Speech-Bubble System

Dialogue is rendered as an HTML element and is never embedded in the generated scene image.

Binding visual rules:

- rounded white bubble
- thick character-specific outline
- downward speaker tail
- dark warm text
- heavy rounded font
- subtle shadow
- no narrator box
- no character-name label

Moki accent:

`#4C86C6`

Luma accent:

`#E982A1`

Bubble fill:

`#FFFDF9`

Text color:

`#2B2624`

Typography:

- preferred family: Nunito
- fallback: Arial Rounded or Arial
- normal size: 50 px
- long-text fallback: 46 px or 42 px
- maximum: 12 words

HTML dialogue is escaped before insertion.

Scripts are not inserted into speech-bubble HTML.

## 10. Dialogue Timing

### One Bubble

- start: 0.4 seconds
- fade in: 0.15 seconds
- remains visible until shortly before scene end
- fade out: 0.15 seconds

### Two Bubbles

- first starts at 0.35 seconds
- second starts at approximately 50 percent of scene duration
- first ends before the second begins
- dialogue order follows `bubble_order`

Minimum bubble display duration:

`1.2 seconds`

## 11. Image Motion Mapping

### static_hold

One image for the full scene without motion.

### slow_zoom

Native JSON2Video image zoom:

- zoom in: `2`
- zoom out: `-2`

### slow_pan

Native image pan:

- left or right
- pan distance: `0.035`
- pan crop enabled

### slight_shake

Subtle x/y keyframes with a maximum displacement of approximately 3 pixels inside an oversized image canvas.

The effect must remain restrained.

### two_frame_reaction

Uses an approved alternate image when available.

Without an alternate image:

`static fallback`

### simple_blush_change

Uses an approved alternate state when available.

Without an alternate image:

`static fallback`

### simple_eye_close_change

Uses an approved alternate state when available.

Without an alternate image:

`static fallback`

### minimal_environmental_overlay

Uses an approved transparent PNG or equivalent overlay when available.

Overlay opacity must be encoded in the asset.

Without an overlay:

`static fallback`

No fallback may invent character animation.

## 12. Transition Mapping

### cut

No JSON2Video transition object is emitted.

### crossfade

```json
{
  "type": "xfade",
  "style": "fade",
  "duration": 0.3
}
```

### fade

```json
{
  "type": "xfade",
  "style": "fade",
  "duration": 0.45
}
```

The final scene receives no scene transition.

Its last visual image receives a 0.45-second fade-out.

Provider transition timing must be measured in WP10 because the rendered duration may differ slightly from the arithmetic sum of scene durations.

The accepted final output remains 22–32 seconds.

## 13. Background Audio

Background audio is disabled by default.

It may be enabled only when:

- the asset record is approved
- the bucket is `audio-public`
- the source URL uses HTTPS
- the volume does not exceed 0.25

Default volume:

`0.12`

Binding audio behavior:

```text
duration: -2
loop: -1
fade in: 0.5 seconds
fade out: 0.7 seconds
```

Phase 1 does not use voiceover.

## 14. Webhook and Polling

Preferred completion strategy:

`JSON2Video Dashboard connection ID`

This keeps the Make webhook endpoint outside the movie JSON.

Development may use a direct HTTPS webhook endpoint.

The two strategies are mutually exclusive.

Fallback polling:

- interval: 5 seconds
- maximum duration: 600 seconds
- terminal provider states: `done`, `error`, `timeout`

Provider status mapping:

| JSON2Video | WP07 render job |
|---|---|
| queued | submitted |
| running | rendering |
| done | succeeded |
| error | failed |
| timeout | timed_out |

## 15. Idempotency

JSON2Video movie creation is treated as non-idempotent.

Before submission, Make must:

1. claim the render idempotency key in Supabase
2. check for an existing `render_jobs` record
3. return or poll the existing provider project when present
4. submit only when no project exists
5. persist the returned provider project ID immediately

Retries must not blindly submit another movie.

JSON2Video caching is enabled but does not replace database idempotency.

## 16. Builder Validation

Before building a movie, the renderer validates:

- story schema version
- generated story-payload status
- English language
- positive ending
- 3–5 scenes
- 22–32 seconds
- exact scene sequence
- exact duration total
- final resolution scene
- canonical style and character IDs
- canonical reference order
- active character freeze
- image-text prohibition
- approved asset state
- approved bucket
- HTTPS URLs
- dialogue order
- speaker presence
- maximum 12 dialogue words
- supported motion
- supported transitions

Failure blocks render submission.

## 17. Recommended Error Codes

- `RENDER_INPUT_SCHEMA_INVALID`
- `STORY_RECORD_STATUS_INVALID`
- `SCENE_ASSET_COUNT_MISMATCH`
- `SCENE_ASSET_MAPPING_INCOMPLETE`
- `ASSET_NOT_APPROVED`
- `ASSET_BUCKET_INVALID`
- `PRIMARY_IMAGE_URL_INVALID`
- `ALTERNATE_IMAGE_URL_INVALID`
- `ENVIRONMENT_OVERLAY_URL_INVALID`
- `BACKGROUND_AUDIO_NOT_APPROVED`
- `BACKGROUND_AUDIO_URL_INVALID`
- `DIALOGUE_WORD_LIMIT_EXCEEDED`
- `DIALOGUE_SPEAKER_NOT_ON_SCREEN`
- `DIALOGUE_ANCHOR_INVALID`
- `UNSUPPORTED_MOTION`
- `TRANSITION_INVALID`
- `RENDER_IDEMPOTENCY_CONFLICT`
- `JSON2VIDEO_SUBMISSION_FAILED`
- `JSON2VIDEO_RENDER_FAILED`
- `JSON2VIDEO_RENDER_TIMED_OUT`
- `RENDER_OUTPUT_DIMENSIONS_INVALID`
- `RENDER_OUTPUT_DURATION_INVALID`

## 18. Automated Validation

Repository validator:

`tests/wp08/validate_render_contract.py`

It verifies:

- render-input JSON Schema
- deterministic movie construction
- scene and duration preservation
- bubble count and safe areas
- motion mapping
- alternate-state switching
- transition mapping
- final fade-out
- client-data correlation
- audio and webhook omission when disabled
- expected rejection paths

The GitHub workflow also generates one API-shaped movie payload and parses it as JSON.

No provider credits are consumed by repository validation.

## 19. Quality Gate Before Manual Review

A completed render must satisfy:

- provider status is `done`
- output URL exists
- width is 1080
- height is 1920
- duration is 22–32 seconds
- scene count is 3–5
- bubbles are readable
- bubbles do not cover faces
- dialogue order is correct
- image identity remains canonical
- alternate-state changes are visually clean
- background audio is approved and unobtrusive
- output belongs to the correct render job and revision

Narrative and visual acceptance remains manual in Phase 1.

## 20. Deployment Boundary

WP08 repository implementation:

`completed`

JSON2Video account template upload:

`not_required`

Make integration:

`pending_WP09`

Live JSON2Video render:

`pending_WP10`

Public publishing:

`blocked_pending_e2e_validation`

Next work package:

`WP09 – Make Automation`
