# WP05 Consistency Audit – Moki & Luma v2

Status: blocked_pending_document_sync
Version: 2.0
Audit date: 2026-07-13
Project phase: phase_1
Active style ID: plain_chubby_comic_v2
Character freeze: active
Runtime production status: blocked_pending_final_audit

## 1. Purpose

This document records the final WP05 consistency audit for the Moki & Luma v2 character, style, canonical-reference, story, and runtime configuration system.

The audit determines whether automated production may be enabled.

Production may only be activated when:

- all active canonical references are approved and storage-verified
- all active character and style IDs are consistent
- the character freeze is active
- deprecated values are blocked
- story taxonomy values are valid
- all binding documents reflect the active runtime state
- no pre-approval or pre-freeze status remains in an active document

## 2. Audited Files

The following files were reviewed:

- `docs/decision-log.md`
- `docs/visual-style-lock.md`
- `docs/character-design-spec.md`
- `docs/character-brief.md`
- `docs/content-bible.md`
- `docs/story-taxonomy.md`
- `docs/canonical-reference-register.md`
- `docs/wp05-consistency-audit.md`
- `config/channel-config.json`
- `prompts/moki-canonical-reference.md`
- `prompts/luma-canonical-reference.md`
- `prompts/couple-scale-reference.md`

## 3. Active Canonical System

Active style ID:

`plain_chubby_comic_v2`

Active character IDs:

- Moki: `cat_moki_01`
- Luma: `fox_luma_01`

Active outfit IDs:

- Moki: `blue_hoodie_dark_trousers_v2`
- Luma: `pink_hoodie_dark_trousers_v2`

Active canonical reference IDs:

- `ref_moki_standard_v2`
- `ref_luma_standard_v2`
- `ref_couple_scale_v2`

Binding relative scale:

- Moki: `1.00`
- Luma: approximately `0.94`

Character freeze:

`active`

## 4. Canonical Reference Verification

### Moki

Reference ID:

`ref_moki_standard_v2`

Verified status:

- generation: `generated`
- formal review: `passed`
- user approval: `approved`
- storage: `uploaded`
- storage verification: `passed`
- current status: `approved_canonical`
- canonical eligibility: `eligible`
- production eligibility: `eligible`

### Luma

Reference ID:

`ref_luma_standard_v2`

Verified status:

- generation: `generated`
- formal review: `passed`
- user approval: `approved`
- storage: `uploaded`
- storage verification: `passed`
- current status: `approved_canonical`
- canonical eligibility: `eligible`
- production eligibility: `eligible`

### Couple Scale

Reference ID:

`ref_couple_scale_v2`

Verified status:

- generation: `generated`
- formal review: `passed`
- user approval: `approved`
- storage: `uploaded`
- storage verification: `passed`
- current status: `approved_canonical`
- canonical eligibility: `eligible`
- production eligibility: `eligible`

Approved couple-reference functions:

- `standing_scale_comparison`
- `standard_couple_two_shot`
- `seated_scale_comparison`

Canonical reference audit result:

`passed`

## 5. Prompt Alignment

### Moki Prompt

Verified values:

- status: `active_canonical`
- style ID: `plain_chubby_comic_v2`
- character ID: `cat_moki_01`
- reference ID: `ref_moki_standard_v2`
- storage status: `uploaded`
- storage verification: `passed`
- canonical status: `approved_canonical`
- production eligibility: `eligible`

Result:

`passed`

### Luma Prompt

Verified values:

- status: `active_canonical`
- style ID: `plain_chubby_comic_v2`
- character ID: `fox_luma_01`
- reference ID: `ref_luma_standard_v2`
- storage status: `uploaded`
- storage verification: `passed`
- canonical status: `approved_canonical`
- production eligibility: `eligible`

Result:

`passed`

### Couple Prompt

Verified values:

- status: `active_canonical`
- style ID: `plain_chubby_comic_v2`
- reference ID: `ref_couple_scale_v2`
- storage status: `uploaded`
- storage verification: `passed`
- canonical status: `approved_canonical`
- character freeze: `active`
- global workflow status: `blocked_pending_final_audit`
- final blocker: `wp05_consistency_audit`

Result:

`passed`

## 6. Story-System Alignment

Binding primary category distribution:

- `sweet_everyday`: 40 percent
- `cheeky_romantic`: 30 percent
- `light_misunderstanding`: 30 percent

Temporary long-distance classification:

`cross_category_secondary_tag`

Required long-distance tag:

`temporary_long_distance`

Approved fully specified archetypes:

- `waiting_by_the_door`
- `stealing_the_warm_sofa_spot`
- `shared_moon_long_distance`

The `shared_moon_long_distance` archetype uses the valid conflict level:

`none`

The invalid legacy value is absent from the active taxonomy:

`none_or_emotional_distance_only`

Story taxonomy audit result:

`passed`

## 7. Production Image and Motion Rules

Binding production format:

- width: 1080 pixels
- height: 1920 pixels
- aspect ratio: 9:16
- scene count: 3 to 5
- default duration: 26 seconds
- allowed duration: 22 to 32 seconds

Production images must contain no generated:

- dialogue
- speech bubbles
- captions
- panel numbers
- character names
- logos
- watermarks
- readable text

Supported motion remains limited to:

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

Production-rule audit result:

`passed`

## 8. Deprecated-Value Blocking

The following values are blocked from active generation:

- `bright_plain_comic_v1`
- `cat_luma_01`
- `ref_moki_standard_v1`
- `ref_luma_standard_v1`

They may remain only in:

- historical documentation
- migration records
- explicit deprecation sections
- rejection rules
- automated blocking rules

Deprecated-value blocking result:

`passed`

## 9. Runtime Configuration

Verified runtime values in `config/channel-config.json`:

- character freeze: `active`
- canonical asset selection: `enabled`
- character-freeze enforcement: `enabled`
- all three canonical references: `approved_canonical`
- all three storage verifications: `passed`
- all three production eligibilities: `eligible`

Current workflow states:

- story generation: `blocked_pending_final_audit`
- scene image generation: `blocked_pending_final_audit`
- video rendering: `blocked_pending_final_audit`
- social publishing: `blocked_pending_final_audit`

Runtime configuration result:

`passed_with_expected_audit_block`

## 10. Blocking Document Inconsistencies

The final audit identified three active-document status values that still describe an earlier implementation stage.

### Blocker 1 – Visual Style Lock

File:

`docs/visual-style-lock.md`

Current stale value:

`Style status: approved for canonical reference v2 generation`

Required active value:

`Style status: approved_canonical_active`

### Blocker 2 – Character Design Specification

File:

`docs/character-design-spec.md`

Current stale value:

`Character system status: pending canonical reference v2 approval`

Required active value:

`Character system status: approved_canonical_frozen`

The file also contains pre-generation wording such as:

- `Canonical reference ID to be created`

This wording must be updated to active canonical-reference wording.

### Blocker 3 – Content Bible

File:

`docs/content-bible.md`

Current stale value:

`Character freeze: not_active`

Required active value:

`Character freeze: active`

## 11. Audit Gate Decision

Canonical references:

`passed`

Character identities:

`passed`

Species consistency:

`passed`

Outfit consistency:

`passed`

Relative scale consistency:

`passed`

Prompt consistency:

`passed`

Story taxonomy consistency:

`passed`

Deprecated-value blocking:

`passed`

Storage verification:

`passed`

Character-freeze activation:

`passed`

Binding-document status synchronization:

`failed_with_three_known_blockers`

Final audit status:

`blocked_pending_document_sync`

## 12. Required Next Actions

Complete the following actions in order:

1. update `docs/visual-style-lock.md` to the active canonical style state
2. update `docs/character-design-spec.md` to the approved canonical frozen state
3. update `docs/content-bible.md` to `Character freeze: active`
4. rerun this consistency audit
5. set the final audit status to `passed`
6. enable story generation
7. enable scene image generation
8. enable video rendering
9. keep social publishing disabled until the first end-to-end test has passed

Automated production must remain blocked until all three document blockers are resolved and this audit is updated again.
