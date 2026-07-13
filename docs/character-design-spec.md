# Character Design Specification – Moki & Luma

Status: active_canonical
Version: 2.1
Project phase: phase_1
Last updated: 2026-07-13
Style ID: plain_chubby_comic_v2
Character system status: approved_canonical_frozen
Character freeze: active
Runtime production status: active

## 1. Purpose

This document defines the binding construction rules for Moki and Luma.

It governs species, proportions, faces, colors, clothing, anatomy, relative scale, expressions, poses, tails, canonical-reference use, rejection rules, and change control.

## 2. Canonical References

### Moki

- Reference ID: `ref_moki_standard_v2`
- Filename: `moki_standard_reference_v2.png`
- Storage key: `assets-public/canonical/moki/moki_standard_reference_v2.png`
- Status: `approved_canonical`
- Storage verification: `passed`

### Luma

- Reference ID: `ref_luma_standard_v2`
- Filename: `luma_standard_reference_v2.png`
- Storage key: `assets-public/canonical/luma/luma_standard_reference_v2.png`
- Status: `approved_canonical`
- Storage verification: `passed`

### Couple Scale

- Reference ID: `ref_couple_scale_v2`
- Filename: `couple_scale_reference_v2.png`
- Storage key: `assets-public/canonical/couple/couple_scale_reference_v2.png`
- Status: `approved_canonical`
- Storage verification: `passed`

Canonical images override conflicting written prompt language.

## 3. Shared Construction

Both characters use:

- large rounded heads
- short or visually hidden necks
- compact wide torsos
- visibly chubby stomach areas
- short rounded arms
- short rounded legs
- simple rounded paws
- compact rounded feet
- upright anthropomorphic posture
- thick clean outlines
- flat or near-flat colors
- minimal shading
- small black eyes

Target head height:

approximately 42–47 percent of total body height.

Forbidden:

- realistic human proportions
- long limbs
- narrow waists
- muscular bodies
- detailed joints
- human hands
- individual human fingers
- realistic animal anatomy
- thin or athletic redesigns

## 4. Relative Scale

- Moki: `1.00`
- Luma: approximately `0.94`

Moki remains subtly taller and broader.

Luma remains equally chubby, clearly adult-sized, and never child-sized.

The scale relationship must remain compatible in standing, seated, affectionate, walking, and split-screen scenes.

## 5. Moki

Character ID:

`cat_moki_01`

Species:

adult male-coded anthropomorphic orange cat

Narrative role:

warm, calm, affectionate, slightly absent-minded boyfriend character

Binding design:

- warm vivid-orange fur
- large rounded head
- broad rounded cheeks
- rounded triangular cat ears
- small black eyes
- light cream muzzle
- small simple nose
- small friendly mouth
- simple whiskers
- three darker-orange forehead stripes
- orange or peach cheek blush
- compact chubby body
- short rounded limbs
- orange paws and feet
- exactly one medium-short orange cat tail
- plain medium-blue hoodie
- two short light drawstrings
- plain dark trousers

Moki must not receive:

- pointed fox ears
- long fox muzzle
- large fluffy fox tail
- white paws
- missing forehead stripes
- bear-like ears
- dog-like features
- multiple tails
- realistic cat anatomy

## 6. Luma

Character ID:

`fox_luma_01`

Species:

adult female-coded anthropomorphic snow-white fox

Narrative role:

playful, affectionate, expressive, confident, cheeky girlfriend character

Binding design:

- snow-white fur
- large rounded head
- soft outward fox-cheek silhouette
- subtle fox-like muzzle
- pointed fox ears
- pale-pink inner ears
- small black eyes
- small dark nose
- small friendly mouth
- soft pink cheek blush
- compact chubby body
- short rounded limbs
- white paws and feet
- exactly one large fluffy snow-white fox tail
- plain coral-pink or soft-pink hoodie
- two short light drawstrings
- plain dark trousers

Luma must not receive:

- rounded cat ears
- prominent cat whiskers
- thin cat-like tail
- orange, red, grey, or brown primary fur
- dark ear tips
- dark tail tip
- dog-like features
- rabbit-like features
- multiple tails
- realistic fox anatomy

## 7. Complete-Anatomy Rule

Every full-body depiction must contain:

- complete head and ears
- complete torso
- two arms
- two legs
- two feet
- exactly one correct tail

Reject:

- cropped required body parts
- missing arms, legs, or feet
- additional arms, legs, or feet
- missing tails
- additional tails
- swapped tail types
- human hands or fingers
- unreadable merged anatomy

## 8. Face and Expression System

Allowed expression changes:

- neutral
- affectionate
- playful
- cheeky
- surprised
- confused
- embarrassed
- sleepy
- mock-annoyed
- apologetic
- eyes gently closed
- subtle blush increase

Expression changes may use:

- eye direction
- eyebrow position
- mouth curve
- small open mouth
- cheek blush
- head tilt
- paw position
- tail position

Expressions must not redesign the face.

## 9. Pose Rules

Allowed:

- standing
- sitting
- leaning
- holding paws
- gentle side hug
- cuddling
- simple walking implication
- looking through a window
- holding a simple approved prop
- sleeping or resting

Avoid:

- complex action poses
- realistic running
- detailed finger contact
- extreme foreshortening
- anatomy-hidden pileups
- carrying poses that make Luma appear child-sized

## 10. Clothing Rules

Active outfit IDs:

- Moki: `blue_hoodie_dark_trousers_v2`
- Luma: `pink_hoodie_dark_trousers_v2`

Do not add without separate approval:

- logos
- text
- numbers
- patterns
- branded shoes
- jewelry
- hats
- bags
- complex accessories
- alternate default clothing

## 11. Style Rules

Required:

- thick smooth dark-warm-brown or dark-charcoal outlines
- rounded shapes
- flat or near-flat colors
- almost no shading
- minimal fur detail
- minimal fabric detail
- mobile-readable silhouette

Forbidden:

- realistic lighting
- complex cel shading
- strong gradients
- detailed fur rendering
- painterly texture
- three-dimensional rendering
- detailed anime eyes

## 12. Couple Interaction

Moki and Luma are an established adult romantic couple.

Their interaction must remain:

- affectionate
- consensual
- emotionally safe
- mutually engaged
- equal
- playful
- supportive

Forbidden relationship presentation:

- parent-child
- owner-pet
- hostile
- abusive
- threatening
- humiliating
- coercive
- physically subordinate through exaggerated scale

## 13. Canonical Priority

1. `ref_moki_standard_v2`
2. `ref_luma_standard_v2`
3. `ref_couple_scale_v2`
4. approved derivative reference
5. written scene prompt

Scene prompts may alter pose, expression, gaze, camera framing, environment, props, and approved interaction. They may not alter frozen identity.

## 14. Deprecated Values

Blocked values:

- `bright_plain_comic_v1`
- `cat_luma_01`
- `ref_moki_standard_v1`
- `ref_luma_standard_v1`

## 15. Character Freeze and Change Control

Character freeze:

`active`

Frozen elements include character IDs, species, faces, colors, proportions, ears, paws, tails, outfit IDs, reference IDs, relative scale, outlines, and shading.

Changes require a documented decision, new versioned references where necessary, formal review, explicit approval, storage registration, configuration migration, and a new audit.

## 16. Final Status

Moki canonical status:

`approved_canonical`

Luma canonical status:

`approved_canonical`

Couple-scale canonical status:

`approved_canonical`

Character system status:

`approved_canonical_frozen`

Production eligibility:

`active`
