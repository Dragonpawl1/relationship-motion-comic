# WP05 Consistency Audit – Moki & Luma v2

Status: passed_after_known_fix
Version: 1.0
Audit date: 2026-07-12
Project phase: phase_1
Active style ID: plain_chubby_comic_v2
Character freeze: not_active

## 1. Purpose

This document records the consistency audit performed after the Moki & Luma v2 character and style migration.

The audit verifies alignment across:

- active style identity
- character identities
- species
- outfits
- canonical references
- story taxonomy
- channel configuration
- generation prompts
- deprecated-value blocking
- character-freeze status

## 2. Audited Files

The following files were included in the migration audit:

- docs/decision-log.md
- docs/visual-style-lock.md
- docs/character-design-spec.md
- docs/character-brief.md
- docs/content-bible.md
- docs/story-taxonomy.md
- docs/canonical-reference-register.md
- config/channel-config.json
- prompts/moki-canonical-reference.md
- prompts/luma-canonical-reference.md
- prompts/couple-scale-reference.md

## 3. Active Style

Binding active style ID:

`plain_chubby_comic_v2`

Binding characteristics:

- plain
- minimal
- chubby
- rounded
- thick clean outlines
- small black eyes
- flat or near-flat colors
- minimal shading
- minimal backgrounds
- scalable repeatable construction

Previous active style:

`bright_plain_comic_v1`

Current status of previous style:

`deprecated_superseded`

The previous style may only remain in historical, migration, blocking, or rejection contexts.

## 4. Active Character Identities

### Moki

Character ID:

`cat_moki_01`

Species:

chubby orange anthropomorphic cat

Standard outfit ID:

`blue_hoodie_dark_trousers_v2`

Required reference ID:

`ref_moki_standard_v2`

Relative scale:

`1.00`

### Luma

Character ID:

`fox_luma_01`

Species:

chubby snow-white anthropomorphic fox

Standard outfit ID:

`pink_hoodie_dark_trousers_v2`

Required reference ID:

`ref_luma_standard_v2`

Relative scale:

`0.94`

Deprecated Luma character ID:

`cat_luma_01`

The deprecated Luma character ID may only remain in historical, migration, blocking, or rejection contexts.

## 5. Character Relationship Scale

Binding relative scale:

- Moki: 1.00
- Luma: approximately 0.94

Binding interpretation:

- Moki is subtly taller
- Moki is subtly broader
- both characters are visibly chubby
- Luma remains clearly adult-sized
- Luma must not appear child-sized

The earlier scale value of 0.92 is not active.

## 6. Canonical Reference Status

### Deprecated References

- `ref_moki_standard_v1`: deprecated_superseded
- `ref_luma_standard_v1`: deprecated_superseded

These references are forbidden for new generation.

### Required New References

- `ref_moki_standard_v2`: pending_generation
- `ref_luma_standard_v2`: pending_generation
- `ref_couple_scale_v2`: blocked_until_individual_v2_approval

The couple-scale reference may only be generated after both individual v2 references receive:

`approved_canonical`

## 7. Story-System Alignment

Binding primary categories:

- `sweet_everyday`: 40 percent
- `cheeky_romantic`: 30 percent
- `light_misunderstanding`: 30 percent

Binding long-distance classification:

`temporary_long_distance`

Long-distance stories are a cross-category secondary tag and not a fourth primary category.

Recommended long-distance share:

approximately 5 to 10 percent

Binding approved full archetypes:

- `waiting_by_the_door`
- `stealing_the_warm_sofa_spot`
- `shared_moon_long_distance`

## 8. Known Correction

The following invalid conflict-level value was removed:

`none_or_emotional_distance_only`

The valid conflict-level value for `shared_moon_long_distance` is:

`none`

Binding approved conflict-level IDs:

- `none`
- `very_light`
- `light`

## 9. Production Rules

Production scene images must contain:

- no speech bubbles
- no dialogue
- no captions
- no panel numbers
- no character names
- no logos
- no watermarks
- no generated text

Speech bubbles and dialogue are added during video rendering.

Binding production format:

- width: 1080 pixels
- height: 1920 pixels
- aspect ratio: 9:16

## 10. Deprecated-Value Blocking

The following values must be blocked from active generation:

- `bright_plain_comic_v1`
- `cat_luma_01`
- `ref_moki_standard_v1`
- `ref_luma_standard_v1`

These values may remain only for:

- historical traceability
- migration documentation
- explicit deprecation
- rejection criteria
- automated blocking rules

## 11. Generation Prompt Alignment

Moki prompt:

- reference ID: `ref_moki_standard_v2`
- character ID: `cat_moki_01`
- style ID: `plain_chubby_comic_v2`
- status: `ready_for_generation`

Luma prompt:

- reference ID: `ref_luma_standard_v2`
- character ID: `fox_luma_01`
- style ID: `plain_chubby_comic_v2`
- status: `ready_for_generation`

Couple-scale prompt:

- reference ID: `ref_couple_scale_v2`
- style ID: `plain_chubby_comic_v2`
- status: `blocked_until_individual_v2_approval`

## 12. Pre-Generation Gate

Moki v2 generation:

`eligible`

Luma v2 generation:

`eligible`

Couple-scale v2 generation:

`blocked`

Step 18 execution:

`not_executed`

Character freeze:

`not_active`

## 13. Remaining Migration Items

The following items remain open:

- generate Moki canonical reference v2
- review and approve Moki canonical reference v2
- upload and register Moki canonical reference v2
- generate Luma canonical reference v2
- review and approve Luma canonical reference v2
- upload and register Luma canonical reference v2
- generate couple-scale reference v2
- review all three couple-reference functions
- activate the initial character freeze

## 14. Audit Result

Style consistency:

`passed`

Character identity consistency:

`passed`

Species consistency:

`passed`

Outfit consistency:

`passed`

Scale consistency:

`passed`

Story taxonomy consistency:

`passed_after_known_fix`

Prompt consistency:

`passed`

Deprecated-value blocking:

`passed`

Character-freeze readiness:

`not_yet_eligible`

Final audit status:

`passed_for_individual_v2_reference_generation`
