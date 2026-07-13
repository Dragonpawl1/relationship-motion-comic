# Canonical Reference Register

Status: active
Version: 2.3
Project phase: phase_1
Last updated: 2026-07-13
Active style ID: plain_chubby_comic_v2
Character freeze: eligible_for_activation
Runtime production status: blocked_until_channel_config_sync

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
- character-freeze requirements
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

Runtime production availability:

`pending_channel_config_sync`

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

Runtime production availability:

`pending_channel_config_sync`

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

Runtime production availability:

`pending_channel_config_sync`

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

1. a new generation
2. formal review
3. explicit user approval
4. versioned file naming
5. storage verification
6. register update
7. configuration update

## 13. Production Eligibility

All three references satisfy the visual and storage requirements for production use.

Reference eligibility:

- `ref_moki_standard_v2`: `eligible`
- `ref_luma_standard_v2`: `eligible`
- `ref_couple_scale_v2`: `eligible`

Current runtime workflow status:

`blocked_until_channel_config_sync`

Reason:

`channel_config_contains_pre_activation_reference_statuses`

The production workflow must remain blocked until `config/channel-config.json` contains:

- all three references as `approved_canonical`
- all three storage statuses as `uploaded`
- all three storage verifications as `passed`
- all three canonical eligibilities as `eligible`
- character freeze as `active`

## 14. Character Freeze Requirements

The initial character freeze requires:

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

Completed requirements:

- Moki canonical approval: `completed`
- Luma canonical approval: `completed`
- Couple canonical approval: `completed`
- Moki storage verification: `completed`
- Luma storage verification: `completed`
- Couple storage verification: `completed`
- Couple function approvals: `completed`
- Deprecated reference blocking: `completed`
- Active style confirmation: `completed`
- Active character-ID confirmation: `completed`
- Active outfit-ID confirmation: `completed`

Remaining requirement:

`runtime_configuration_sync`

Current character-freeze status:

`eligible_for_activation`

Character freeze activation:

`pending_channel_config_sync`

## 15. Character Freeze Consequences

After activation, the following elements become frozen:

### Moki

- character ID
- species
- head shape
- face construction
- eye construction
- ear shape
- muzzle
- forehead stripes
- fur colors
- body proportions
- paw colors
- tail construction
- standard outfit
- outline system
- shading level

### Luma

- character ID
- species
- head shape
- face construction
- eye construction
- ear shape
- muzzle
- fur colors
- body proportions
- paw colors
- tail construction
- standard outfit
- outline system
- shading level

### Couple System

- relative scale
- adult couple presentation
- basic affectionate relationship
- standard body-width relationship
- standing scale relationship
- seated scale relationship
- species distinction
- tail distinction

Future changes to frozen elements require:

- a documented change request
- a new decision-log entry
- new versioned reference IDs
- new reference files
- formal review
- explicit user approval
- storage registration
- configuration migration

## 16. Rejected Couple Generations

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

## 17. Approval History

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

## 18. Current Migration Status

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

Moki canonical prompt v2:

`active_canonical`

Luma canonical prompt v2:

`active_canonical`

Couple-scale canonical prompt v2:

`active_canonical`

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

Channel configuration:

`pending_final_canonical_sync`

WP05 consistency audit:

`pending_final_update`

Character freeze:

`eligible_for_activation`

Runtime production status:

`blocked_until_channel_config_sync`

## 19. Binding Reference Summary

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

Current character freeze:

`eligible_for_activation`

Remaining blocker:

`channel_config_sync`

## 20. Required Next Actions

Complete the remaining actions in this order:

1. synchronize `config/channel-config.json`
2. set all three canonical references to `approved_canonical`
3. register all three storage verifications as `passed`
4. activate the character freeze in runtime configuration
5. update this register from `eligible_for_activation` to `active`
6. synchronize the couple prompt's global workflow status
7. complete the final WP05 consistency audit
8. enable canonical production workflows
