# Decision Log Addendum – WP08

Status: active
Version: 1.0
Implementation phase: WP08
Last updated: 2026-07-13

## Purpose

This addendum records the binding rendering decisions introduced in WP08.

The decisions have the same binding force as the main decision log and prior work-package addenda.

---

## Decision 042 – Deterministic Payload Builder

Decision status:

`approved`

Implementation phase:

`WP08`

Binding runtime source:

`renderers/json2video/build_render_payload.py`

Template ID:

`json2video_moki_luma_v1`

WP08 uses a deterministic payload builder rather than requiring a saved JSON2Video account template.

Reason:

- stories contain 3–5 scenes
- scene durations vary
- dialogue contains zero to two bubbles per scene
- approved scene assets vary per story
- alternate-state images are optional
- environmental overlays are optional
- background audio is optional
- webhook configuration differs by environment

The builder produces one API-ready JSON2Video v2 movie payload from one schema-valid render input.

The reference file:

`templates/json2video/movie-template-v1.json`

is documentation only and must not become a competing runtime implementation.

A saved provider template may be introduced later only through a documented migration that preserves the WP08 input and output contract.

---

## Decision 043 – Renderer-Created HTML Speech Bubbles

Decision status:

`approved`

Implementation phase:

`WP08`

Dialogue remains metadata and is rendered by JSON2Video as HTML elements.

Dialogue must never be embedded in generated scene images.

Binding bubble properties:

- rounded white fill
- thick character-specific outline
- downward speaker tail
- dark warm text
- heavy rounded font
- subtle shadow
- fixed safe-area anchors
- maximum 12 words

Moki accent:

`#4C86C6`

Luma accent:

`#E982A1`

Binding safe margins:

- left: 64 pixels
- top: 120 pixels
- right: 184 pixels
- bottom: 300 pixels

Reason:

Renderer-created text provides consistent typography, correct spelling, reusable scene images, and reliable mobile readability.

HTML dialogue is escaped before insertion.

Scripts are not inserted by the builder.

---

## Decision 044 – Motion Capability and Static Fallback

Decision status:

`approved`

Implementation phase:

`WP08`

Binding motion implementations:

- `static_hold`: one static image
- `slow_zoom`: native image zoom
- `slow_pan`: native image pan
- `slight_shake`: subtle image keyframes
- `two_frame_reaction`: approved alternate image or static fallback
- `simple_blush_change`: approved alternate image or static fallback
- `simple_eye_close_change`: approved alternate image or static fallback
- `minimal_environmental_overlay`: approved overlay or static fallback

A missing optional alternate state or overlay does not authorize generated character animation.

The scene must fall back to the approved primary image.

Reason:

Phase 1 prioritizes visual consistency and reliable rendering over complex animation.

---

## Decision 045 – Transition and Final-Fade Rules

Decision status:

`approved`

Implementation phase:

`WP08`

Binding transition mapping:

- `cut`: no transition object
- `crossfade`: fade xfade, 0.3 seconds
- `fade`: fade xfade, 0.45 seconds

The final scene receives no outgoing scene transition.

The final visual image receives a 0.45-second fade-out.

Reason:

This avoids an undefined transition after the final scene while retaining a clean video ending.

WP10 must measure actual provider-rendered duration because transition timing may influence the final output duration.

---

## Decision 046 – Non-Idempotent Provider Submission

Decision status:

`approved`

Implementation phase:

`WP08`

JSON2Video movie creation is treated as non-idempotent.

Before submission, Make must:

1. claim a WP07 render idempotency key
2. search for an existing render job
3. reuse or poll an existing provider project
4. submit only when no provider project exists
5. persist the returned provider project ID immediately

Provider caching remains enabled, but caching does not replace database idempotency.

Reason:

A network timeout after successful submission could otherwise create a second paid render.

---

## Decision 047 – Webhook Preference and Polling Fallback

Decision status:

`approved`

Implementation phase:

`WP08`

Preferred completion strategy:

`JSON2Video Dashboard connection ID`

Development alternative:

`direct HTTPS webhook endpoint`

Fallback polling:

- interval: 5 seconds
- maximum: 600 seconds
- terminal states: done, error, timeout

A Dashboard connection ID and direct endpoint are mutually exclusive.

Reason:

The connection-ID strategy keeps endpoint configuration outside the movie payload, while polling remains available for development and recovery.

---

## Decision 048 – Optional Approved Background Audio

Decision status:

`approved`

Implementation phase:

`WP08`

Background audio is disabled by default.

It may be enabled only when:

- the asset is approved
- the bucket is `audio-public`
- the URL uses HTTPS
- volume is no greater than 0.25

Default volume:

`0.12`

Phase 1 voiceover:

`disabled`

Reason:

The visual and dialogue system must remain valid without music, and only licensed or otherwise approved audio may enter production.

---

## Decision 049 – WP08 Completion Boundary

Decision status:

`approved`

Implementation phase:

`WP08`

WP08 repository implementation includes:

- render-engine configuration
- render-input JSON Schema
- deterministic JSON2Video payload builder
- reference movie template
- representative render-input fixture
- safe-area system
- HTML speech-bubble renderer
- dialogue timing
- motion and fallback mapping
- transition mapping
- optional audio mapping
- webhook and polling contract
- static and deterministic validator
- architecture documentation
- audit

WP08 repository status:

`completed`

JSON2Video account connection:

`not_deployed`

Live provider render:

`pending_WP10`

Make integration:

`pending_WP09`

Public publishing:

`blocked_pending_e2e_validation`

Next work package:

`WP09 – Make Automation`
