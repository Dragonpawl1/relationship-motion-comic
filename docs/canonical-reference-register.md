# Canonical Reference Register

Status: active
Version: 2.5
Project phase: phase_1
Last updated: 2026-07-13
Active style ID: plain_chubby_comic_v2
Character freeze: active
Runtime production status: active
WP05 consistency audit: passed

## 1. Purpose

This document is the binding registry for canonical visual references used by the Moki & Luma production system.

A reference is production-eligible only when it has passed generation, formal review, explicit user approval, canonical storage upload, storage verification, and registration as `approved_canonical`.

## 2. Active System

- Style ID: `plain_chubby_comic_v2`
- Moki character ID: `cat_moki_01`
- Luma character ID: `fox_luma_01`
- Moki outfit ID: `blue_hoodie_dark_trousers_v2`
- Luma outfit ID: `pink_hoodie_dark_trousers_v2`
- Moki relative scale: `1.00`
- Luma relative scale: approximately `0.94`

Character relationship:

- established adult couple
- affectionate
- emotionally safe
- equal
- no parent-child presentation
- no owner-pet presentation

## 3. Canonical Priority

1. `ref_moki_standard_v2`
2. `ref_luma_standard_v2`
3. `ref_couple_scale_v2`
4. approved scene-specific derivative references
5. written production prompts

Canonical images override conflicting written prompts.

## 4. Moki Canonical Reference

Reference ID:

`ref_moki_standard_v2`

Character ID:

`cat_moki_01`

Filename:

`moki_standard_reference_v2.png`

Storage bucket:

`assets-public`

Storage path:

`canonical/moki/moki_standard_reference_v2.png`

Full storage key:

`assets-public/canonical/moki/moki_standard_reference_v2.png`

Status:

- generation: `generated`
- formal review: `passed`
- user approval: `approved`
- storage: `uploaded`
- storage verification: `passed`
- current status: `approved_canonical`
- canonical eligibility: `eligible`
- production eligibility: `eligible`
- character-freeze status: `frozen_active`

Binding identity:

- orange anthropomorphic cat
- rounded triangular cat ears
- small black eyes
- light cream muzzle
- simple whiskers
- three darker-orange forehead stripes
- orange paws and feet
- one medium-short orange cat tail
- blue hoodie
- dark trousers

## 5. Luma Canonical Reference

Reference ID:

`ref_luma_standard_v2`

Character ID:

`fox_luma_01`

Filename:

`luma_standard_reference_v2.png`

Storage bucket:

`assets-public`

Storage path:

`canonical/luma/luma_standard_reference_v2.png`

Full storage key:

`assets-public/canonical/luma/luma_standard_reference_v2.png`

Status:

- generation: `generated`
- formal review: `passed`
- user approval: `approved`
- storage: `uploaded`
- storage verification: `passed`
- current status: `approved_canonical`
- canonical eligibility: `eligible`
- production eligibility: `eligible`
- character-freeze status: `frozen_active`

Binding identity:

- snow-white anthropomorphic fox
- pointed fox ears
- small black eyes
- soft pink cheek blush
- white paws and feet
- exactly one large fluffy snow-white fox tail
- pink hoodie
- dark trousers

## 6. Couple-Scale Canonical Reference

Reference ID:

`ref_couple_scale_v2`

Filename:

`couple_scale_reference_v2.png`

Storage bucket:

`assets-public`

Storage path:

`canonical/couple/couple_scale_reference_v2.png`

Full storage key:

`assets-public/canonical/couple/couple_scale_reference_v2.png`

Status:

- generation: `generated`
- formal review: `passed`
- user approval: `approved`
- storage: `uploaded`
- storage verification: `passed`
- current status: `approved_canonical`
- canonical eligibility: `eligible`
- production eligibility: `eligible`
- character-freeze status: `frozen_active`

Approved functions:

- `standing_scale_comparison`
- `standard_couple_two_shot`
- `seated_scale_comparison`

All three function statuses:

`approved`

## 7. Storage Rules

Canonical files must remain in:

- `canonical/moki/`
- `canonical/luma/`
- `canonical/couple/`

Do not:

- overwrite a canonical file with an unreviewed generation
- upload rejected intermediates
- reuse deprecated filenames
- add filename suffixes
- store production scene images in canonical folders
- replace a canonical without versioned change control

## 8. Deprecated Values

Blocked:

- `bright_plain_comic_v1`
- `cat_luma_01`
- `ref_moki_standard_v1`
- `ref_luma_standard_v1`

Deprecated values may remain only in historical, migration, deprecation, and rejection contexts.

## 9. Character Freeze

Status:

`active`

Activation date:

`2026-07-13`

Frozen style:

`plain_chubby_comic_v2`

Frozen character IDs:

- `cat_moki_01`
- `fox_luma_01`

Frozen reference IDs:

- `ref_moki_standard_v2`
- `ref_luma_standard_v2`
- `ref_couple_scale_v2`

Frozen outfit IDs:

- `blue_hoodie_dark_trousers_v2`
- `pink_hoodie_dark_trousers_v2`

Changes require a decision-log entry, versioned IDs, new references where required, formal review, explicit approval, storage registration, configuration migration, and a new audit.

## 10. Production Eligibility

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

Final activation blocker:

`none`

## 11. Audit Result

Canonical reference consistency:

`passed`

Storage verification:

`passed`

Prompt alignment:

`passed`

Story taxonomy alignment:

`passed`

Deprecated-value blocking:

`passed`

Character-freeze alignment:

`passed`

Runtime configuration alignment:

`passed`

Final WP05 audit:

`passed`

Overall production status:

`active`
