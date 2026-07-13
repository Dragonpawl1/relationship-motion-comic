# Content Bible – Moki & Luma

Status: active
Version: 2.2
Project phase: phase_1
Last updated: 2026-07-13
Language: English
Style ID: plain_chubby_comic_v2
Character system: Moki & Luma v2
Character freeze: active
Canonical system status: active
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

Written prompts must not reinterpret the canonical character designs.

Binding identities:

- style: `plain_chubby_comic_v2`
- Moki: `cat_moki_01`
- Luma: `fox_luma_01`
- Moki outfit: `blue_hoodie_dark_trousers_v2`
- Luma outfit: `pink_hoodie_dark_trousers_v2`

## 4. Primary Categories

Every story receives exactly one primary category.

Target distribution:

- `sweet_everyday`: 40 percent
- `cheeky_romantic`: 30 percent
- `light_misunderstanding`: 30 percent

These are long-term publishing targets rather than strict daily quotas.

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

## 6. Approved Core Archetypes

Fully specified archetypes:

- `waiting_by_the_door`
- `stealing_the_warm_sofa_spot`
- `shared_moon_long_distance`

For `shared_moon_long_distance`, the binding conflict level is:

`none`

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

Every story must include a resolution.

The final scene must use:

`resolution`

Typical four-scene sequence:

1. setup
2. development
3. turn or reaction
4. resolution

Scene indexes must begin at 1 and remain sequential.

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

Approved ending-tone IDs:

- `affectionate_reunion`
- `cozy_affection`
- `romantic_reassurance`
- `shared_laughter`
- `playful_affection`
- `affectionate_resolution`
- `simple_apology`
- `honest_clarification`
- `romantic_reveal`
- `mutual_blushing`
- `falling_asleep_together`

## 10. Dialogue

Dialogue language:

English

Preferred words per bubble:

2–10

Hard preferred maximum:

12

Preferred bubbles per scene:

0–2

Preferred total bubbles for a four-scene story:

4–7

Dialogue should be:

- concise
- natural
- emotionally readable
- internationally understandable
- suitable for mobile viewing
- consistent with an established adult couple

A dialogue speaker must be present in the same scene.

## 11. Locations and Props

Approved location IDs:

- `apartment_entrance`
- `simple_hallway`
- `living_room_sofa`
- `bedroom`
- `bed`
- `kitchen`
- `bathroom`
- `car_interior`
- `cafe`
- `park_bench`
- `train_platform`
- `hotel_room`
- `nighttime_window`
- `moonlit_sky`
- `remote_room_moki`
- `remote_room_luma`

Background complexity:

`plain_minimal`

Maximum important props per scene:

3

Environments must remain secondary to the characters.

## 12. Production Images

Master format:

- width: 1080 pixels
- height: 1920 pixels
- aspect ratio: 9:16
- one image per scene

Characters are the primary focus.

Images must reserve negative space for renderer-added speech bubbles and captions.

Generated images must not contain:

- speech bubbles
- dialogue
- captions
- panel numbers
- character names
- logos
- watermarks
- readable text

Concept comics may be used for review only and must not be used as final video assets.

Each scene declares one asset strategy:

- `existing_only`
- `prefer_existing`
- `generate_if_missing`

Default strategy:

`prefer_existing`

## 13. Visual Continuity

Moki must preserve:

- orange cat identity
- canonical face
- forehead stripes
- cream muzzle
- orange paws
- medium-short orange cat tail
- blue hoodie
- dark trousers

Luma must preserve:

- snow-white fox identity
- canonical face
- pointed fox ears
- white paws
- one large snow-white fox tail
- pink hoodie
- dark trousers

Relative scale:

- Moki: `1.00`
- Luma: approximately `0.94`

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
- `fade`
- `crossfade`
- `two_frame_reaction`
- `simple_blush_change`
- `simple_eye_close_change`
- `minimal_environmental_overlay`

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

Allowed transition IDs:

- `hard_cut`
- `short_fade`
- `short_crossfade`
- `quick_zoom_transition`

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
- JSON Schema validation fails
- cross-field business validation fails
- a duplicate story is detected
- an outfit does not match the present character
- a dialogue speaker is absent from the scene

## 17. Structured Story Contract

Binding schema:

`config/story-schema.json`

Schema version:

`1.0`

Binding story prompt:

`prompts/story-system.md`

Prompt version:

`1.0`

Binding architecture:

`docs/architecture.md`

Every generated story must pass:

1. JSON parsing
2. JSON Schema validation
3. cross-field business validation
4. duplicate check
5. canonical reference check

The schema rejects unknown properties and restricts:

- categories
- secondary tags
- conflict levels
- ending tones
- character IDs
- outfit IDs
- reference IDs
- location IDs
- motion IDs
- transition IDs
- asset strategies

Cross-field validation must confirm:

- scene count equals scene-array length
- scene indexes are sequential
- scene durations sum to total duration
- final scene is a resolution
- dialogue speakers are present
- outfits match characters
- references match characters
- couple scenes use the couple-scale reference
- embedded text is forbidden
- complete anatomy is required

WP06 story-contract audit:

`passed`

## 18. Story Contract Fixtures

Validated representative fixtures:

- `tests/wp06/waiting-by-the-door.json`
- `tests/wp06/stealing-the-warm-sofa-spot.json`
- `tests/wp06/shared-moon-long-distance.json`

Repeatable validator:

`tests/wp06/validate_story_contract.py`

Validation result:

`passed`

These files test the contract. They do not constitute final rendered or published content.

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

No workflow may route directly from render completion to public publishing during development.

## 20. Workflow Status

Canonical asset selection:

`enabled`

Character-freeze enforcement:

`enabled`

Story generation contract:

`configured`

Story generation deployment:

`configured_pending_wp09`

Scene-image generation deployment:

`configured_pending_wp09`

Video-rendering deployment:

`configured_pending_wp08_wp09`

Automated production deployment:

`not_deployed`

Social publishing:

`blocked_pending_e2e_validation`

WP05 consistency audit:

`passed`

WP06 story-contract audit:

`passed`

Next work package:

`WP07 – Supabase Data Model`
