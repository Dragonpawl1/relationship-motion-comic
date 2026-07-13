# Canonical Reference Register

Status: active
Version: 2.4
Project phase: phase_1
Last updated: 2026-07-13
Active style ID: plain_chubby_comic_v2
Character freeze: active
Runtime production status: blocked_pending_final_audit

## 1. Purpose

This document is the binding register for all canonical visual references used by the Moki & Luma project.

It defines:

- active reference IDs
- deprecated reference IDs
- character identities
- generation status
- approval status
- storage status
- storage verification
- canonical eligibility
- production eligibility
- required filenames
- required Supabase paths
- character-freeze status
- workflow activation status
- current migration status

A generated image is not automatically canonical.

A reference becomes canonical only after:

1. generation
2. formal visual review
3. explicit user approval
4. correct file naming
5. upload to the required canonical storage path
6. verification of the uploaded file
7. registration of the verified storage path
8. status change to `approved_canonical`

All three required v2 references have completed these steps.

The initial v2 character freeze has been activated.

Automated content production remains blocked until completion of the final WP05 consistency audit.

## 2. Status Definitions

### pending_generation

The required reference has not yet been generated.

Production use is prohibited.

### generated

The reference has been generated but has not yet passed formal review.

Production use is prohibited.

### pending_review

The generated reference requires formal visual review.

Production use is prohibited.

### rejected

The reference failed review.

A rejected reference must not be:

- uploaded as canonical
- registered as canonical
- used as a visual anchor
- used in production
- used to create derivative references

### approved_pending_upload

The reference passed review and received explicit user approval, but canonical storage registration is incomplete.

Production use is prohibited.

### approved_pending_storage_verification

The approved file has been uploaded, but the stored object has not yet been verified.

Production use is prohibited.

### approved_canonical

The reference has:

- been generated
- passed formal review
- received explicit user approval
- been saved under the required filename
- been uploaded to the required storage path
- passed storage verification
- been registered in this document

This status is eligible for automated production.

### deprecated

The reference, character ID, style ID, or outfit ID is no longer active.

Deprecated items must be blocked in all new workflows.

## 3. Binding Canonical Rules

Every canonical character reference must preserve:

- active character identity
- active species
- active style ID
- active outfit ID
- approved body proportions
- approved relative scale
- approved colors
- approved face construction
- approved ear construction
- approved tail construction
- approved limb construction
- approved outline system
- approved shading level

Canonical references must contain:

- no generated text
- no character names
- no view labels
- no arrows
- no measurements
- no speech bubbles
- no dialogue
- no captions
- no panel numbers
- no logos
- no watermarks
- no signatures

Canonical and derivative production images must not contain:

- missing limbs
- additional limbs
- missing feet
- additional feet
- missing tails
- additional tails
- human hands
- individual human fingers
- unintended species changes
- unintended clothing changes
- unintended color changes
- unintended scale changes
- character redesigns

## 4. Active Visual System

Active style ID:

`plain_chubby_comic_v2`

Active Moki character ID:

`cat_moki_01`

Active Luma character ID:

`fox_luma_01`

Active Moki outfit ID:

`blue_hoodie_dark_trousers_v2`

Active Luma outfit ID:

`pink_hoodie_dark_trousers_v2`

Active Moki reference ID:

`ref_moki_standard_v2`

Active Luma reference ID:

`ref_luma_standard_v2`

Active couple reference ID:

`ref_couple_scale_v2`

Binding relative scale:

- Moki: `1.00`
- Luma: approximately `0.94`

Binding relationship:

- established adult couple
- mutually affectionate
- emotionally equal
- visually equal
- no parent-child presentation
- no owner-pet presentation
- no child-sized character

## 5. Canonical Priority Order

The binding visual priority order is:

1. `ref_moki_standard_v2` for Moki identity
2. `ref_luma_standard_v2` for Luma identity
3. `ref_couple_scale_v2` for relative scale and couple interaction
4. approved scene-specific derivative references
5. written production prompts

Written prompts must not override canonical images.

The individual character references define:

- face construction
- head construction
- species markers
- fur colors
- clothing
- body proportions
- limb proportions
- paw colors
- tail construction
- outline thickness
- shading level

The couple reference defines:

- relative height
- relative body width
- standing scale
- seated scale
- standard couple spacing
- affectionate interaction
- adult couple presentation

## 6. Directional Style Reference

Reference ID:

`ref_style_direction_plain_chubby_v2`

Reference type:

directional visual reference

Current status:

`approved_directional`

Canonical eligibility:

`directional_only`

Purpose:

- defining the intended simplicity
- defining rounded chubby proportions
- defining minimal facial detail
- defining thick clean outlines
- defining flat or near-flat colors
- defining minimal shading
- defining the basic affectionate couple tone

The directional reference must not override:

- `ref_moki_standard_v2`
- `ref_luma_standard_v2`
- `ref_couple_scale_v2`

## 7. Deprecated References and IDs

### Deprecated Style

Style ID:

`bright_plain_comic_v1`

Status:

`deprecated`

Replacement:

`plain_chubby_comic_v2`

### Deprecated Moki Reference

Reference ID:

`ref_moki_standard_v1`

Status:

`deprecated`

Replacement:

`ref_moki_standard_v2`

### Deprecated Luma Reference

Reference ID:

`ref_luma_standard_v1`

Status:

`deprecated`

Replacement:

`ref_luma_standard_v2`

### Deprecated Luma Character ID

Character ID:

`cat_luma_01`

Status:

`deprecated`

Replacement:

`fox_luma_01`

All deprecated values must be rejected by automated production workflows.

## 8. Moki Canonical Reference v2

Reference ID:

`ref_moki_standard_v2`

Character ID:

`cat_moki_01`

Character name:

Moki

Species:

adult male-coded anthropomorphic orange cat

Style ID:

`plain_chubby_comic_v2`

Outfit ID:

`blue_hoodie_dark_trousers_v2`

Relative scale:

`1.00`

Reference type:

individual canonical full-body turnaround sheet

Filename:

`moki_standard_reference_v2.png`

Supabase bucket:

`assets-public`

Storage path:

`canonical/moki/moki_standard_reference_v2.png`

Full storage key:

`assets-public/canonical/moki/moki_standard_reference_v2.png`

### Canonical Layout

The reference contains exactly four complete full-body views:

1. full-body front view
2. full-body three-quarter view
3. full-body side view
4. full-body back view

Position order:

- front: upper left
- three-quarter: upper right
- side: lower left
- back: lower right

### Canonical Moki Identity

Moki is:

- a warm vivid-orange anthropomorphic cat
- visibly chubby
- compact
- rounded
- slightly taller and broader than Luma
- rendered with thick clean outlines
- rendered with flat or near-flat colors
- rendered with minimal shading

Binding characteristics:

- large rounded head
- rounded triangular cat ears
- small black eyes
- light cream muzzle
- small simple nose
- small friendly mouth
- simple whiskers
- three darker-orange forehead stripes
- orange or peach cheek blush
- short rounded arms
- short rounded legs
- orange paws and feet
- exactly one medium-short orange cat tail
- plain blue hoodie
- two short light drawstrings
- plain dark trousers

Moki must not receive:

- pointed fox ears
- a long fox muzzle
- a large fluffy fox tail
- white paws
- missing forehead stripes
- bear-like ears
- dog-like features
- additional tails

### Review and Registration

Generation status:

`generated`

Formal review status:

`passed`

User approval status:

`approved`

Approval date:

`2026-07-12`

Storage status:

`uploaded`

Storage verification:

`passed`

Storage verification date:

`2026-07-13`

Uploaded file identity:

`verified_against_user_approved_reference`

Current status:

`approved_canonical`

Canonical eligibility:

`eligible`

Reference production eligibility:

`eligible`

Character-freeze status:

`frozen_active`

Runtime production availability:

`blocked_pending_final_audit`

## 9. Luma Canonical Reference v2

Reference ID:

`ref_luma_standard_v2`

Character ID:

`fox_luma_01`

Character name:

Luma

Species:

adult female-coded anthropomorphic snow-white fox

Style ID:

`plain_chubby_comic_v2`

Outfit ID:

`pink_hoodie_dark_trousers_v2`

Relative scale:

approximately `0.94`

Reference type:

individual canonical full-body turnaround sheet

Filename:

`luma_standard_reference_v2.png`

Supabase bucket:

`assets-public`

Storage path:

`canonical/luma/luma_standard_reference_v2.png`

Full storage key:

`assets-public/canonical/luma/luma_standard_reference_v2.png`

### Canonical Layout

The reference contains exactly four complete full-body views:

1. full-body front view
2. full-body three-quarter view
3. full-body side view
4. full-body back view

Position order:

- front: upper left
- three-quarter: upper right
- side: lower left
- back: lower right

### Canonical Luma Identity

Luma is:

- a snow-white anthropomorphic fox
- visibly chubby
- compact
- rounded
- slightly shorter and narrower than Moki
- clearly adult-sized beside Moki
- rendered with thick clean outlines
- rendered with flat or near-flat colors
- rendered with minimal shading

Binding characteristics:

- large rounded head
- pointed fox ears
- pale-pink inner ears
- small black eyes
- small black or very dark nose
- small friendly mouth
- soft pink cheek blush
- subtle outward fox-cheek silhouette
- subtle fox-like muzzle
- short rounded arms
- short rounded legs
- white paws and feet
- exactly one large fluffy snow-white fox tail
- plain coral-pink or soft-pink hoodie
- two short light drawstrings
- plain dark trousers

Luma must not receive:

- rounded cat ears
- prominent cat whiskers
- a thin cat-like tail
- orange primary fur
- red primary fur
- grey primary fur
- brown primary fur
- dark ear tips
- a dark tail tip
- dog-like features
- rabbit-like features
- additional tails

### Review and Registration

Generation status:

`generated`

Formal review status:

`passed`

User approval status:

`approved`

Approval date:

`2026-07-12`

Storage status:

`uploaded`

Storage verification:

`passed`

Storage verification date:

`2026-07-13`

Uploaded file identity:

`verified_against_user_approved_reference`

Current status:

`approved_canonical`

Canonical eligibility:

`eligible`

Reference production eligibility:

`eligible`

Character-freeze status:

`frozen_active`

Runtime production availability:

`blocked_pending_final_audit`

## 10. Couple-Scale Canonical Reference v2

Reference ID:

`ref_couple_scale_v2`

Character IDs:

- `cat_moki_01`
- `fox_luma_01`

Style ID:

`plain_chubby_comic_v2`

Referenced individual canonical anchors:

- `ref_moki_standard_v2`
- `ref_luma_standard_v2`

Reference type:

composite canonical couple-scale sheet

Filename:

`couple_scale_reference_v2.png`

Supabase bucket:

`assets-public`

Storage path:

`canonical/couple/couple_scale_reference_v2.png`

Full storage key:

`assets-public/canonical/couple/couple_scale_reference_v2.png`

### Canonical Relative Scale

- Moki: `1.00`
- Luma: approximately `0.94`

Moki appears:

- subtly taller
- subtly broader
- equally chubby
- equally adult

Luma appears:

- subtly shorter
- subtly narrower
- equally chubby
- clearly adult-sized
- emotionally equal

### Canonical Layout

The approved reference contains exactly three visual groups:

1. standing front scale comparison
2. affectionate standing couple two-shot
3. seated side-by-side scale comparison

Position order:

- standing comparison: upper section
- affectionate couple view: middle section
- seated comparison: lower section

Default character order:

- Moki primarily on the left
- Luma primarily on the right

### Standing Scale Comparison

Function status:

`approved`

Verified conditions:

- Moki positioned on the left
- Luma positioned on the right
- both characters completely visible
- both characters standing on the same baseline
- relative scale accepted
- Moki subtly taller and broader
- Luma clearly adult-sized
- correct species markers
- correct clothing
- correct tails
- complete anatomy

### Affectionate Couple Two-Shot

Function status:

`approved`

Verified conditions:

- Moki positioned primarily on the left
- Luma positioned primarily on the right
- both characters completely visible
- simple affectionate interaction
- mutually engaged body language
- correct canonical faces
- correct canonical body proportions
- correct clothing
- correct tails
- complete anatomy

### Seated Scale Comparison

Function status:

`approved`

Verified conditions:

- Moki positioned on the left
- Luma positioned on the right
- both seated on the same neutral sofa
- same seat height
- accepted seated scale relationship
- legs visible
- feet visible
- correct clothing
- correct tails
- complete anatomy
- no invalidating perspective distortion

### Review and Registration

Generation status:

`generated`

Formal review status:

`passed`

User approval status:

`approved`

Approval date:

`2026-07-12`

Standing scale comparison:

`approved`

Affectionate couple two-shot:

`approved`

Seated scale comparison:

`approved`

Storage status:

`uploaded`

Storage verification:

`passed`

Storage verification date:

`2026-07-13`

Uploaded file identity:

`verified_against_user_approved_reference`

Current status:

`approved_canonical`

Canonical eligibility:

`eligible`

Reference production eligibility:

`eligible`

Character-freeze status:

`frozen_active`

Runtime production availability:

`blocked_pending_final_audit`

Step 18 execution status:

`executed`

Step 18 approval status:

`approved`

## 11. Canonical Storage Registry

| Reference ID | Filename | Storage path | Verification | Status |
|---|---|---|---|---|
| `ref_moki_standard_v2` | `moki_standard_reference_v2.png` | `canonical/moki/moki_standard_reference_v2.png` | `passed` | `approved_canonical` |
| `ref_luma_standard_v2` | `luma_standard_reference_v2.png` | `canonical/luma/luma_standard_reference_v2.png` | `passed` | `approved_canonical` |
| `ref_couple_scale_v2` | `couple_scale_reference_v2.png` | `canonical/couple/couple_scale_reference_v2.png` | `passed` | `approved_canonical` |

Supabase bucket for all three files:

`assets-public`

## 12. Canonical Storage Rules

Canonical reference files must remain under:

- `canonical/moki/`
- `canonical/luma/`
- `canonical/couple/`

Do not:

- overwrite a canonical file with an unreviewed generation
- upload rejected intermediate generations
- replace the approved file without a new review
- reuse deprecated reference filenames
- use automatically generated random filenames
- alter the file extension
- add filename suffixes such as `(1)`
- store production scene images inside canonical folders

Any replacement of an approved canonical file requires:

1. a documented change request
2. a new decision-log entry
3. new versioned reference IDs
4. new reference files
5. formal review
6. explicit user approval
7. storage verification
8. register update
9. runtime configuration migration

## 13. Reference Production Eligibility

All three references satisfy the visual and storage requirements for production use.

Reference eligibility:

- `ref_moki_standard_v2`: `eligible`
- `ref_luma_standard_v2`: `eligible`
- `ref_couple_scale_v2`: `eligible`

Canonical reference selection:

`enabled`

Character-freeze enforcement:

`enabled`

Current runtime workflow status:

`blocked_pending_final_audit`

Remaining blocker:

`wp05_consistency_audit`

The reference files themselves are production-eligible.

Story generation, scene generation, rendering, and publishing remain blocked until the final audit confirms consistency across all active files.

## 14. Character Freeze Status

Character freeze status:

`active`

Activation date:

`2026-07-13`

Frozen style ID:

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

Change control required:

`yes`

## 15. Character Freeze Requirements

The initial character freeze required:

- Moki reference status `approved_canonical`
- Luma reference status `approved_canonical`
- Couple reference status `approved_canonical`
- standing scale comparison `approved`
- affectionate couple two-shot `approved`
- seated scale comparison `approved`
- all three files uploaded
- all three storage paths verified
- all deprecated references blocked
- active style ID confirmed
- active character IDs confirmed
- active outfit IDs confirmed
- runtime configuration synchronized

Requirement results:

- Moki canonical approval: `satisfied`
- Luma canonical approval: `satisfied`
- Couple canonical approval: `satisfied`
- Moki storage verification: `satisfied`
- Luma storage verification: `satisfied`
- Couple storage verification: `satisfied`
- standing scale comparison: `satisfied`
- affectionate couple two-shot: `satisfied`
- seated scale comparison: `satisfied`
- deprecated reference blocking: `satisfied`
- active style confirmation: `satisfied`
- active character-ID confirmation: `satisfied`
- active outfit-ID confirmation: `satisfied`
- runtime configuration synchronization: `satisfied`

Character-freeze activation result:

`passed`

Current character-freeze status:

`active`

## 16. Frozen Moki Elements

The following Moki elements are frozen:

- character ID `cat_moki_01`
- orange-cat species
- head shape
- face construction
- small black eye system
- rounded triangular cat ears
- light cream muzzle
- simple whiskers
- three darker-orange forehead stripes
- orange or peach cheek blush
- warm vivid-orange fur
- compact chubby proportions
- short rounded limbs
- orange paws and feet
- medium-short orange cat tail
- blue hoodie
- dark trousers
- outline system
- shading level
- relative scale `1.00`

These elements must not be reinterpreted by written scene prompts.

## 17. Frozen Luma Elements

The following Luma elements are frozen:

- character ID `fox_luma_01`
- snow-white fox species
- head shape
- face construction
- small black eye system
- pointed fox ears
- pale-pink inner ears
- small dark nose
- subtle fox muzzle
- soft pink cheek blush
- snow-white fur
- compact chubby proportions
- short rounded limbs
- white paws and feet
- one large fluffy snow-white fox tail
- pink hoodie
- dark trousers
- outline system
- shading level
- relative scale approximately `0.94`

These elements must not be reinterpreted by written scene prompts.

## 18. Frozen Couple-System Elements

The following couple-system elements are frozen:

- Moki slightly taller than Luma
- Moki slightly broader than Luma
- Luma equally chubby
- Luma clearly adult-sized
- established adult relationship
- mutual affection
- emotional equality
- no parent-child presentation
- no owner-pet presentation
- canonical species distinction
- canonical tail distinction
- standing scale relationship
- seated scale relationship
- approved affectionate interaction range

Production scenes may alter:

- pose
- gaze
- expression
- camera framing
- character order
- environment
- approved physical interaction

Production scenes must not alter frozen character identity or relative scale.

## 19. Frozen-Element Change Control

Any future change to a frozen element requires:

1. documented change request
2. new decision-log entry
3. explicit identification of the frozen element
4. impact analysis
5. new versioned style, character, outfit, or reference ID where required
6. new reference generation
7. formal visual review
8. explicit user approval
9. new storage registration
10. configuration migration
11. new consistency audit
12. controlled reactivation of production workflows

A production prompt alone cannot authorize a frozen-element change.

## 20. Rejected Couple Generations

Multiple intermediate couple-scale generations were rejected before the final reference was approved.

Primary rejection reasons included:

- deviation from Moki's canonical face
- deviation from Luma's canonical face
- incorrect Moki paw color
- incorrect Moki tail construction
- missing Moki forehead stripes
- incorrect relative scale
- excessive shading
- excessive fabric detail
- additional decorative elements
- failure to use the individual canonical references closely enough

Rejected generations must not be:

- uploaded
- registered
- referenced
- used as visual anchors
- used in future production
- used for derivative assets

Only the final approved and verified couple reference is canonical.

## 21. Approval History

### Moki v2

Reference ID:

`ref_moki_standard_v2`

Generation result:

`accepted`

Formal review result:

`passed`

User approval:

`approved`

Approval date:

`2026-07-12`

Storage verification:

`passed`

Current status:

`approved_canonical`

Character-freeze status:

`frozen_active`

### Luma v2

Reference ID:

`ref_luma_standard_v2`

Generation result:

`accepted`

Formal review result:

`passed`

User approval:

`approved`

Approval date:

`2026-07-12`

Storage verification:

`passed`

Current status:

`approved_canonical`

Character-freeze status:

`frozen_active`

### Couple Scale v2

Reference ID:

`ref_couple_scale_v2`

Initial generation results:

`rejected`

Final generation result:

`accepted`

Formal review result:

`passed`

User approval:

`approved`

Approval date:

`2026-07-12`

Storage verification:

`passed`

Current status:

`approved_canonical`

Character-freeze status:

`frozen_active`

## 22. Runtime Workflow Status

Canonical asset selection:

`enabled`

Character-freeze enforcement:

`enabled`

Story generation:

`blocked_pending_final_audit`

Scene image generation:

`blocked_pending_final_audit`

Video rendering:

`blocked_pending_final_audit`

Social publishing:

`blocked_pending_final_audit`

Final activation blocker:

`wp05_consistency_audit`

Production must not be enabled before the audit result is:

`passed`

## 23. Current Migration Status

Decision log:

`completed`

Visual style lock:

`completed`

Character design specification:

`completed`

Character brief:

`completed`

Content bible:

`completed`

Story taxonomy:

`completed`

Canonical reference register:

`completed_with_this_commit`

Channel configuration:

`canonical_runtime_active`

Moki canonical prompt v2:

`active_canonical`

Luma canonical prompt v2:

`active_canonical`

Couple-scale canonical prompt v2:

`active_canonical_pending_global_workflow_status_sync`

Moki reference v2:

`approved_canonical`

Luma reference v2:

`approved_canonical`

Couple-scale reference v2:

`approved_canonical`

Moki storage verification:

`passed`

Luma storage verification:

`passed`

Couple storage verification:

`passed`

Step 18:

`approved`

Character freeze:

`active`

WP05 consistency audit:

`pending_final_update`

Automated production:

`blocked_pending_final_audit`

## 24. Binding Reference Summary

Active canonical references:

- `ref_moki_standard_v2`
- `ref_luma_standard_v2`
- `ref_couple_scale_v2`

All active canonical references have:

- generation status `generated`
- review status `passed`
- user approval status `approved`
- storage status `uploaded`
- storage verification `passed`
- current status `approved_canonical`
- canonical eligibility `eligible`
- reference production eligibility `eligible`
- character-freeze status `frozen_active`

Active style ID:

`plain_chubby_comic_v2`

Active Moki character ID:

`cat_moki_01`

Active Luma character ID:

`fox_luma_01`

Active Moki outfit ID:

`blue_hoodie_dark_trousers_v2`

Active Luma outfit ID:

`pink_hoodie_dark_trousers_v2`

Character freeze:

`active`

Runtime production:

`blocked_pending_final_audit`

Remaining blocker:

`wp05_consistency_audit`

## 25. Required Next Actions

Complete the remaining actions in this order:

1. synchronize `prompts/couple-scale-reference.md` with the active character freeze
2. correct any remaining obsolete pre-freeze status values
3. verify `docs/story-taxonomy.md` uses `none` for the shared-moon conflict level
4. replace `docs/wp05-consistency-audit.md` with the final audit version
5. record the audit result
6. enable production workflows only after the audit result is `passed`
