# Content Bible – Moki & Luma

Status: active
Version: 2.1
Project phase: phase_1
Last updated: 2026-07-13
Language: English
Style ID: plain_chubby_comic_v2
Character system: Moki & Luma v2
Character freeze: active
Runtime production status: active

## 1. Purpose

This document defines the binding content rules for Moki & Luma stories and short-form videos.

It governs story concepts, categories, scene structure, dialogue, emotional tone, relationship behavior, production-image requirements, motion limits, and publishing consistency.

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

## 4. Primary Categories

Every story receives exactly one primary category.

Target distribution:

- `sweet_everyday`: 40 percent
- `cheeky_romantic`: 30 percent
- `light_misunderstanding`: 30 percent

These are long-term publishing targets rather than strict daily quotas.

## 5. Temporary Long Distance

Temporary long-distance content is not a fourth primary category.

It uses the secondary tag:

`temporary_long_distance`

Target share:

approximately 5–10 percent.

Long-distance stories must communicate trust, affection, emotional closeness, and anticipation of reunion. They must not communicate abandonment, distrust, surveillance, infidelity, or permanent separation.

## 6. Approved Core Archetypes

Fully specified archetypes:

- `waiting_by_the_door`
- `stealing_the_warm_sofa_spot`
- `shared_moon_long_distance`

For `shared_moon_long_distance`, the binding conflict level is:

`none`

The invalid legacy value `none_or_emotional_distance_only` must not be used.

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

Typical four-scene sequence:

1. setup
2. development
3. turn
4. resolution

## 8. Conflict

Approved conflict levels:

- `none`
- `very_light`
- `light`

Allowed conflict is limited to small timing issues, harmless misunderstandings, missed hints, shared-space disputes, forgotten minor items, or temporary distance.

Forbidden:

- betrayal
- infidelity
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

## 10. Dialogue

Dialogue language:

English

Preferred words per bubble:

2–10

Preferred hard maximum:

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

## 11. Production Images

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

## 12. Visual Continuity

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

## 13. Backgrounds and Props

Background complexity:

`plain_minimal`

Maximum important props per scene:

3

Approved environment types include:

- apartment entrance
- simple hallway
- simple sofa
- simple bedroom
- simple bed
- simple kitchen
- simple bathroom
- simple car interior
- simple café
- park bench
- train platform
- simple hotel room
- nighttime window
- moonlit sky
- matching temporary remote rooms

## 14. Motion

Supported:

- static hold
- slow zoom
- slow pan
- slight shake
- fade
- crossfade
- two-frame reaction
- simple blush change
- simple eye-close change
- minimal environmental overlay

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

## 17. Workflow Status

Canonical asset selection:

`enabled`

Character-freeze enforcement:

`enabled`

Story generation:

`enabled`

Scene image generation:

`enabled`

Video rendering:

`enabled`

Social publishing:

`enabled`

WP05 consistency audit:

`passed`

Final activation blocker:

`none`
