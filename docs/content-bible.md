# Content Bible – Moki & Luma

Status: active
Version: 2.3
Project phase: phase_1
Last updated: 2026-07-13
Language: English
Style ID: plain_chubby_comic_v2
Character system: Moki & Luma v2
Character freeze: active
Canonical system status: active
WP06 story contract status: completed
Automation deployment status: not_deployed
Public publishing status: blocked_pending_e2e_validation

## 1. Purpose

This document defines the binding content rules for Moki & Luma stories and short-form videos.

It governs story concepts, categories, scene structure, dialogue, emotional tone, relationship behavior, production-image requirements, motion limits, structured-output requirements, and publishing safety.

## 2. Core Concept

Moki and Luma are an established adult romantic couple.

Their stories focus on small, recognizable relationship moments that are:

- affectionate
- playful
- emotionally safe
- internationally understandable
- visually simple
- positively resolved

Every story must preserve the frozen canonical character system.

## 3. Canonical Anchors

All production generation must use:

- Moki: `ref_moki_standard_v2`
- Luma: `ref_luma_standard_v2`
- Couple scale: `ref_couple_scale_v2`

All three references have status:

`approved_canonical`

Binding identities:

- style: `plain_chubby_comic_v2`
- Moki: `cat_moki_01`
- Luma: `fox_luma_01`
- Moki outfit: `blue_hoodie_dark_trousers_v2`
- Luma outfit: `pink_hoodie_dark_trousers_v2`

Written prompts must not reinterpret the canonical designs.

## 4. Primary Categories

Every story receives exactly one primary category.

Target distribution:

- `sweet_everyday`: 40 percent
- `cheeky_romantic`: 30 percent
- `light_misunderstanding`: 30 percent

These are rolling publishing targets rather than strict daily quotas.

The workflow selects the target category before story generation. The story generator must not override it.

## 5. Temporary Long Distance

Temporary long-distance content is not a fourth primary category.

It uses the secondary tag:

`temporary_long_distance`

Target share:

approximately 5–10 percent.

Long-distance stories must communicate:

- trust
- affection
- emotional closeness
- reassurance
- anticipation of reunion

They must not communicate:

- abandonment
- distrust
- surveillance
- infidelity
- permanent separation

## 6. Approved Phase 1 Archetypes

Automated WP06 generation is restricted initially to:

- `waiting_by_the_door`
- `stealing_the_warm_sofa_spot`
- `shared_moon_long_distance`

### waiting_by_the_door

- permitted primary categories: `sweet_everyday`, `light_misunderstanding`
- conflict level: `very_light`
- conflict type: `timing_mismatch`
- resolution type: `reunion`
- ending tone: `affectionate_reunion`

### stealing_the_warm_sofa_spot

- permitted primary categories: `cheeky_romantic`, `light_misunderstanding`
- conflict level: `very_light`
- conflict type: `shared_space_dispute`
- resolution type: `making_room`
- ending tone: `cozy_affection`

### shared_moon_long_distance

- primary category: `sweet_everyday`
- required secondary tag: `temporary_long_distance`
- conflict level: `none`
- conflict type: `temporary_distance`
- resolution type: `reassuring_message`
- ending tone: `romantic_reassurance`

The invalid legacy value must not be used:

`none_or_emotional_distance_only`

## 7. Story Structure

Allowed scene count:

- minimum: 3
- default: 4
- maximum: 5

Allowed duration:

- minimum: 22 seconds
- default: 26 seconds
- maximum: 32 seconds

Approved scene-function IDs:

- `setup`
- `development`
- `turn`
- `reaction`
- `resolution`

The final scene must use:

`resolution`

Typical four-scene sequence:

1. setup
2. development
3. turn
4. resolution

A five-scene story may add a reaction scene.

A three-scene story normally uses setup, turn, and resolution.

Scene IDs and numbers must be consecutive.

The sum of all scene durations must equal the story duration exactly.

## 8. Conflict

Approved conflict levels:

- `none`
- `very_light`
- `light`

Allowed conflict is limited to:

- small timing issues
- harmless misunderstandings
- missed hints
- shared-space disputes
- forgotten minor items
- temporary distance

Forbidden:

- betrayal
- confirmed infidelity
- abuse
- humiliation
- manipulation
- prolonged silent treatment
- unresolved cruelty
- serious relationship instability

## 9. Ending Rule

Every story must end positively.

Approved resolution directions include:

- hug
- kiss
- cuddle
- shared laughter
- simple apology
- honest clarification
- making room
- reassuring message
- affectionate reunion
- small gift
- food sharing

The final scene must visibly communicate the resolution.

## 10. Dialogue

Dialogue language:

English

Preferred words per bubble:

2–10

Hard maximum:

12

Allowed bubbles per scene:

0–2

Dialogue should be:

- concise
- natural
- emotionally readable
- internationally understandable
- mobile-readable
- consistent with an established adult couple

A dialogue speaker must be present in the corresponding scene.

Narration is not used in phase 1.

## 11. Production Format

Master format:

- width: 1080 pixels
- height: 1920 pixels
- aspect ratio: 9:16
- one image per scene

Characters are the primary focus.

Images must reserve negative space for renderer-added speech bubbles.

Generated images must not contain:

- speech bubbles
- dialogue
- captions
- panel numbers
- character names
- logos
- watermarks
- readable text

Concept comics may be used for review only and must not be used as final production assets.

## 12. Locations and Props

Approved phase 1 location IDs are defined by:

`schemas/scene.schema.json`

They include simple domestic, travel, café, park, train-platform, hotel, and temporary long-distance environments.

Background complexity:

`plain_minimal`

Maximum important props per scene:

3

Environments must remain secondary to the characters.

## 13. Visual Continuity

Moki must preserve:

- orange cat identity
- canonical face
- forehead stripes
- cream muzzle
- orange paws and feet
- one medium-short orange cat tail
- blue hoodie
- dark trousers
- relative scale `1.00`

Luma must preserve:

- snow-white fox identity
- canonical face
- pointed fox ears
- white paws and feet
- exactly one large fluffy snow-white fox tail
- pink hoodie
- dark trousers
- relative scale approximately `0.94`

Luma must remain equally chubby and clearly adult-sized.

Every required full-body character must preserve:

- complete head
- complete torso
- two arms
- two legs
- two feet
- exactly one correct tail

## 14. Motion

Supported motion IDs:

- `static_hold`
- `slow_zoom`
- `slow_pan`
- `slight_shake`
- `two_frame_reaction`
- `simple_blush_change`
- `simple_eye_close_change`
- `minimal_environmental_overlay`

Supported transitions:

- `cut`
- `crossfade`
- `fade`

Unsupported:

- lip sync
- character rigging
- realistic walking
- full-body animation
- complex hand animation
- vehicle animation
- crowd animation
- realistic physics
- advanced camera motion

Readability has priority over motion.

## 15. Content Safety

Required:

- clearly adult couple context
- mutual affection
- consent
- non-explicit romance
- emotional safety
- platform-appropriate presentation

Forbidden:

- visible nudity
- explicit sexual behavior
- coercion
- age-ambiguous romance
- parent-child framing
- owner-pet framing
- abusive relationship behavior
- violence
- stalking
- self-harm
- hate content
- dangerous challenges
- medical claims

## 16. Generation Rejection Rules

Reject a story or scene when:

- a canonical reference is missing
- a reference status is not `approved_canonical`
- character freeze is not active
- canonical reference order is invalid
- character reinterpretation is requested
- a deprecated ID is requested
- the positive ending is missing
- scene count is outside 3–5
- duration is outside 22–32 seconds
- unsupported animation is required
- embedded text is requested
- anatomy cannot remain complete
- Luma appears child-sized
- relationship behavior is unsafe
- JSON syntax validation fails
- story-schema validation fails
- scene-schema validation fails
- semantic validation fails
- novelty validation fails
- a duplicate story is detected
- dialogue exceeds 12 words per bubble
- dialogue order is invalid

## 17. Canonical WP06 Story Contract

Binding files:

- architecture: `docs/architecture.md`
- contract: `docs/story-generation-contract.md`
- engine configuration: `config/story-engine-config.json`
- story schema: `schemas/story.schema.json`
- scene schema: `schemas/scene.schema.json`
- system prompt: `prompts/story-generator-system.md`
- user template: `prompts/story-generator-user-template.md`
- validator: `tests/wp06/validate_story_contract.py`
- audit: `docs/wp06-story-contract-audit.md`

Schema version:

`1.0`

Story-engine configuration version:

`1.1`

Every generated story must pass:

1. JSON syntax validation
2. story-schema validation
3. scene-schema validation
4. semantic cross-field validation
5. canonical-reference validation
6. dialogue validation
7. visual-producibility validation
8. novelty validation

The repository story schema uses a relative reference to the scene schema.

Before an OpenAI request, the orchestration layer must resolve this reference and send a self-contained schema bundle.

An unresolved external schema reference must not be sent to the generation endpoint.

## 18. Representative Story Examples

Canonical WP06 examples:

- `examples/story-example-waiting-by-the-door.json`
- `examples/story-example-sofa-spot.json`
- `examples/story-example-shared-moon.json`

These examples define valid structure and production planning. They are templates, not scripts to copy.

The repeatable validation script is:

`tests/wp06/validate_story_contract.py`

## 19. Development Publishing Gate

Binding decision:

`Decision 033 – Development Publishing Gate`

Decision file:

`docs/decision-log-wp06-addendum.md`

Public publishing allowed:

`false`

Current status:

`blocked_pending_e2e_validation`

Permitted development modes:

- private
- unlisted
- manual review without publishing

Public publishing remains blocked until all of the following have passed:

- story output validation
- asset-selection validation
- speech-bubble readability validation
- private or unlisted end-to-end test
- duplicate-post protection
- manual approval gate
- platform-post ID persistence
- retry and failure-path validation

Final public-publishing blocker:

`wp10_private_end_to_end_test`

No workflow may route directly from rendering to public publishing during development.

## 20. Workflow Status

Canonical asset selection:

`enabled`

Character-freeze enforcement:

`enabled`

WP05 consistency audit:

`passed`

WP06 story-generation contract:

`completed`

WP06 contract audit:

`passed`

Story-generation runtime:

`configured_pending_wp09`

Scene-image generation:

`configured_pending_wp09`

Video rendering:

`configured_pending_wp08_wp09`

Automated production deployment:

`not_deployed`

Social publishing:

`blocked_pending_e2e_validation`

Next work package:

`WP07 – Supabase Data Model`
