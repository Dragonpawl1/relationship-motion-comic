# Canonical Reference Register

Status: active
Version: 2.2
Project phase: phase_1
Last updated: 2026-07-12
Active style ID: plain_chubby_comic_v2
Character freeze: not_active

## 1. Purpose

This document is the binding register for all canonical visual references used by the Moki & Luma project.

It defines:

- active reference IDs
- deprecated reference IDs
- character identities
- generation status
- approval status
- storage status
- canonical eligibility
- required filenames
- required Supabase paths
- production eligibility
- character-freeze requirements

A generated image is not automatically canonical.

A reference becomes canonical only after:

1. generation
2. formal visual review
3. explicit user approval
4. correct file naming
5. successful upload to canonical storage
6. registration of the final storage path
7. status change to `approved_canonical`

Automated production may only use references with the status:

`approved_canonical`

## 2. Status Definitions

### pending_generation

The required reference has not yet been generated.

It must not be used for:

- production
- character generation
- scene generation
- animation
- composite references

### generated

The reference has been generated but has not yet been formally reviewed.

It must not be treated as approved.

### pending_review

The reference has been generated and requires formal review.

Review must cover:

- character identity
- anatomy
- proportions
- clothing
- species markers
- style consistency
- layout
- continuity
- prohibited elements

### rejected

The generated reference does not meet the binding requirements.

A rejected reference must not be:

- uploaded as canonical
- registered as canonical
- used as a visual anchor
- used in production
- used to create derivative references

### approved_pending_upload

The generated reference has passed formal review and has been explicitly approved by the user.

The approved file has not yet been uploaded and registered in canonical storage.

It must not be used by automated production workflows until:

- the final approved file has been saved under the required filename
- the file has been uploaded to the required Supabase path
- the storage path has been verified
- this register has been updated
- the status has been changed to `approved_canonical`

### approved_canonical

The reference has:

- been generated
- passed formal review
- been explicitly approved
- been uploaded under the required filename
- been registered at the required canonical storage path

Only this status is valid for automated production.

### deprecated

The reference, character ID, style ID, or outfit ID is no longer active.

Deprecated items must not be used for new generation or production.

## 3. Binding Canonical Rules

Every canonical reference must preserve:

- active character identity
- active species
- active style ID
- active outfit ID
- approved proportions
- approved colors
- approved face construction
- approved ear construction
- approved tail construction
- approved body construction
- approved outline system
- approved shading level

Canonical references must contain:

- no generated text
- no character names
- no labels
- no arrows
- no measurements
- no speech bubbles
- no dialogue
- no captions
- no panel numbers
- no logos
- no watermarks
- no signatures

Canonical references must not contain:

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

Binding relative scale:

- Moki: `1.00`
- Luma: approximately `0.94`

Binding character relationship:

- established adult couple
- mutually affectionate
- equal emotional positioning
- no parent-child visual dynamic
- no child-sized character

## 5. Directional Style Reference

Reference ID:

`ref_style_direction_plain_chubby_v2`

Reference type:

directional visual reference

Current status:

`approved_directional`

Canonical eligibility:

`directional_only`

Purpose:

- defining the target degree of simplicity
- defining rounded chubby proportions
- defining plain facial construction
- defining thick clean outlines
- defining minimal shading
- defining basic couple tone

The directional reference is not a production-ready canonical character reference.

It must not override:

- `ref_moki_standard_v2`
- `ref_luma_standard_v2`
- `ref_couple_scale_v2`

## 6. Deprecated References and IDs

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

Deprecated items must be blocked in all automated workflows.

## 7. Moki Canonical Reference v2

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

Required filename:

`moki_standard_reference_v2.png`

Required Supabase bucket:

`assets-public`

Required Supabase path:

`canonical/moki/moki_standard_reference_v2.png`

Required full storage key:

`assets-public/canonical/moki/moki_standard_reference_v2.png`

### Binding Layout

The approved reference contains exactly four complete full-body views:

1. full-body front view
2. full-body three-quarter view
3. full-body side view
4. full-body back view

Binding position order:

- front view: upper left
- three-quarter view: upper right
- side view: lower left
- back view: lower right

### Approved Visual Characteristics

Moki is:

- a warm vivid-orange cat
- visibly chubby
- compact
- rounded
- slightly broader than Luma
- designed with thick clean outlines
- rendered with flat or near-flat colors
- rendered with minimal shading

Required Moki characteristics:

- large rounded head
- rounded triangular cat ears
- small black eyes
- light cream muzzle
- small simple nose
- small open friendly mouth
- simple whiskers
- three simple darker-orange forehead stripes
- orange cheek blush
- short rounded arms
- short rounded legs
- orange paws and feet
- one medium-short orange cat tail
- plain blue hoodie
- two short white or cream drawstrings
- plain dark trousers

### Approved Anatomy Conditions

The approved turnaround contains:

- complete heads
- complete ears
- complete torsos
- both arms
- both legs
- both feet
- exactly one correct tail per view
- no cropped body parts
- no additional limbs
- no additional feet
- no additional tails
- no human hands
- no human fingers

### Approval and Storage Status

Generation status:

`generated`

Formal review status:

`passed`

User approval status:

`approved`

Approval date:

`2026-07-12`

Storage status:

`not_uploaded`

Current status:

`approved_pending_upload`

Canonical eligibility:

`blocked_until_storage_registration`

Production eligibility:

`blocked`

Required next action:

Upload the approved file as:

`assets-public/canonical/moki/moki_standard_reference_v2.png`

After successful upload and verification, update:

- storage status to `uploaded`
- current status to `approved_canonical`
- canonical eligibility to `eligible`
- production eligibility to `eligible`

## 8. Luma Canonical Reference v2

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

Required filename:

`luma_standard_reference_v2.png`

Required Supabase bucket:

`assets-public`

Required Supabase path:

`canonical/luma/luma_standard_reference_v2.png`

Required full storage key:

`assets-public/canonical/luma/luma_standard_reference_v2.png`

### Binding Layout

The approved reference contains exactly four complete full-body views:

1. full-body front view
2. full-body three-quarter view
3. full-body side view
4. full-body back view

Binding position order:

- front view: upper left
- three-quarter view: upper right
- side view: lower left
- back view: lower right

### Approved Visual Characteristics

Luma is:

- a snow-white fox
- visibly chubby
- compact
- rounded
- slightly shorter and narrower than Moki
- clearly adult-sized beside Moki
- designed with thick clean outlines
- rendered with flat or near-flat colors
- rendered with minimal shading

Required Luma characteristics:

- large rounded head
- pointed fox ears
- pale-pink inner ears
- small black eyes
- small black or very dark nose
- small open friendly mouth
- pink cheek blush
- subtle outward fox-cheek silhouette
- short rounded arms
- short rounded legs
- white paws and feet
- exactly one large fluffy snow-white fox tail
- plain coral-pink or soft-pink hoodie
- two short white or cream drawstrings
- plain dark trousers

Luma must contain:

- no orange primary fur
- no red primary fur
- no grey primary fur
- no brown primary fur
- no dark ear tips
- no dark tail tip
- no thin cat-like tail
- no rounded cat ears
- no prominent cat whiskers

### Approved Anatomy Conditions

The approved turnaround contains:

- complete heads
- complete ears
- complete torsos
- both arms
- both legs
- both feet
- exactly one large fox tail per view
- no cropped body parts
- no additional limbs
- no additional feet
- no additional tails
- no human hands
- no human fingers

### Approval and Storage Status

Generation status:

`generated`

Formal review status:

`passed`

User approval status:

`approved`

Approval date:

`2026-07-12`

Storage status:

`not_uploaded`

Current status:

`approved_pending_upload`

Canonical eligibility:

`blocked_until_storage_registration`

Production eligibility:

`blocked`

Required next action:

Upload the approved file as:

`assets-public/canonical/luma/luma_standard_reference_v2.png`

After successful upload and verification, update:

- storage status to `uploaded`
- current status to `approved_canonical`
- canonical eligibility to `eligible`
- production eligibility to `eligible`

## 9. Couple-Scale Canonical Reference v2

Reference ID:

`ref_couple_scale_v2`

Character IDs:

- `cat_moki_01`
- `fox_luma_01`

Style ID:

`plain_chubby_comic_v2`

Referenced individual visual anchors:

- `ref_moki_standard_v2`
- `ref_luma_standard_v2`

Reference type:

composite canonical couple-scale sheet

Required filename:

`couple_scale_reference_v2.png`

Required Supabase bucket:

`assets-public`

Required Supabase path:

`canonical/couple/couple_scale_reference_v2.png`

Required full storage key:

`assets-public/canonical/couple/couple_scale_reference_v2.png`

### Binding Relative Scale

- Moki: `1.00`
- Luma: approximately `0.94`

Moki appears:

- subtly taller
- subtly broader
- equally chubby

Luma appears:

- subtly shorter
- subtly narrower
- equally chubby
- clearly adult-sized

### Binding Layout

The approved couple reference contains exactly three visual groups:

1. standing front scale comparison
2. affectionate standing couple two-shot
3. seated side-by-side scale comparison

Required position order:

- standing comparison: upper section
- affectionate couple two-shot: middle section
- seated comparison: lower section

Required character order:

- Moki primarily on the left
- Luma primarily on the right

### Standing Scale Comparison

Function status:

`approved`

Approval conditions passed:

- Moki positioned on the left
- Luma positioned on the right
- both characters shown completely
- both characters standing on the same baseline
- relative scale accepted
- Moki slightly taller and broader
- Luma clearly adult-sized
- correct species markers
- correct clothing
- correct tails
- no missing limbs
- no additional limbs

### Affectionate Couple Two-Shot

Function status:

`approved`

Approval conditions passed:

- Moki positioned primarily on the left
- Luma positioned primarily on the right
- both characters shown completely
- simple affectionate interaction
- Luma touches or embraces Moki
- Moki and Luma lean naturally toward each other
- no complex body overlap
- no anatomical errors
- correct character identities
- correct clothing
- correct tails
- no missing limbs
- no additional limbs

### Seated Scale Comparison

Function status:

`approved`

Approval conditions passed:

- Moki positioned on the left
- Luma positioned on the right
- both seated on one plain neutral sofa
- same seat height
- relative scale accepted
- legs visible
- feet visible
- correct clothing
- correct tails
- no missing limbs
- no additional limbs
- no perspective distortion that invalidates scale

### Approved Visual Conditions

The approved couple reference preserves:

- Moki's canonical head shape
- Moki's canonical face
- Moki's forehead stripes
- Moki's cream muzzle
- Moki's orange paws
- Moki's short orange cat tail
- Moki's blue hoodie
- Luma's canonical head shape
- Luma's canonical fox ears
- Luma's snow-white fur
- Luma's pink cheek blush
- Luma's white paws
- Luma's large snow-white fox tail
- Luma's pink hoodie
- both characters' dark trousers
- thick clean outlines
- flat or near-flat colors
- minimal shading
- plain warm off-white background

### Approval and Storage Status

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

Standard couple two-shot:

`approved`

Seated scale comparison:

`approved`

Storage status:

`not_uploaded`

Current status:

`approved_pending_upload`

Canonical eligibility:

`blocked_until_storage_registration`

Production eligibility:

`blocked`

Step 18 execution status:

`executed`

Step 18 approval status:

`approved`

Required next action:

Upload the approved file as:

`assets-public/canonical/couple/couple_scale_reference_v2.png`

After successful upload and verification, update:

- storage status to `uploaded`
- current status to `approved_canonical`
- canonical eligibility to `eligible`
- production eligibility to `eligible`

## 10. Couple Reference Coverage Rule

The required couple-reference functions are:

- standing scale comparison
- standard affectionate couple two-shot
- seated scale comparison

Current function statuses:

- standing scale comparison: `approved`
- standard affectionate couple two-shot: `approved`
- seated scale comparison: `approved`

Functional review result:

`passed`

Storage registration result:

`pending`

Overall canonical status:

`approved_pending_upload`

## 11. Canonical Storage Rules

All final canonical reference images must be stored in the Supabase bucket:

`assets-public`

Required storage structure:

- `canonical/moki/`
- `canonical/luma/`
- `canonical/couple/`

Required final files:

- `canonical/moki/moki_standard_reference_v2.png`
- `canonical/luma/luma_standard_reference_v2.png`
- `canonical/couple/couple_scale_reference_v2.png`

File replacement rules:

- do not overwrite an approved canonical file with an unreviewed generation
- do not reuse deprecated filenames
- do not upload rejected intermediate generations
- do not upload concept images as canonical references
- do not use automatic random filenames for canonical files
- verify the public or signed URL after upload
- record the verified storage path before activating canonical status

## 12. Automated Production Eligibility

Automated production workflows may use a reference only when:

```text
current_status = approved_canonical
```

The following statuses are blocked:

- `pending_generation`
- `generated`
- `pending_review`
- `rejected`
- `approved_pending_upload`
- `deprecated`

Current production eligibility:

- `ref_moki_standard_v2`: blocked
- `ref_luma_standard_v2`: blocked
- `ref_couple_scale_v2`: blocked

Reason:

`canonical_storage_registration_pending`

## 13. Character Freeze Requirements

The initial character freeze may be activated only when all of the following conditions are true:

- `ref_moki_standard_v2` has status `approved_canonical`
- `ref_luma_standard_v2` has status `approved_canonical`
- `ref_couple_scale_v2` has status `approved_canonical`
- standing scale comparison has status `approved`
- standard affectionate couple two-shot has status `approved`
- seated scale comparison has status `approved`
- all three storage paths have been verified
- deprecated references are blocked
- active character IDs are confirmed
- active style ID is confirmed
- active outfit IDs are confirmed

Current character freeze:

`not_active`

Remaining freeze blocker:

`canonical_storage_registration_pending`

## 14. Rejected Couple Generations

Multiple intermediate couple-scale generations were rejected before the approved output was produced.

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
- failure to follow the individual canonical references closely enough

Rejected intermediate generations must not be:

- uploaded
- stored as canonical
- referenced by production
- used as future visual anchors

Only the final user-approved couple sheet is eligible for canonical upload.

## 15. Approval History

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

Current status:

`approved_pending_upload`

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

Current status:

`approved_pending_upload`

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

Current status:

`approved_pending_upload`

## 16. Current Migration Status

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

`completed_pending_final_storage_sync`

Moki canonical prompt v2:

`completed`

Luma canonical prompt v2:

`completed`

Couple-scale prompt v2:

`completed_pending_final_status_sync`

Moki reference v2 generated:

`yes`

Moki reference v2 approved:

`yes`

Moki reference v2 uploaded:

`no`

Luma reference v2 generated:

`yes`

Luma reference v2 approved:

`yes`

Luma reference v2 uploaded:

`no`

Couple-scale reference v2 generated:

`yes`

Couple-scale reference v2 reviewed:

`yes`

Couple-scale reference v2 approved:

`yes`

Couple-scale reference v2 uploaded:

`no`

Step 18 executed:

`yes`

Step 18 approval:

`approved`

Character freeze:

`not_active`

## 17. Binding Reference Summary

### Active Approved References Pending Upload

- `ref_moki_standard_v2`
- `ref_luma_standard_v2`
- `ref_couple_scale_v2`

### Current Statuses

`ref_moki_standard_v2`

- generation: `generated`
- review: `passed`
- approval: `approved`
- storage: `not_uploaded`
- current status: `approved_pending_upload`

`ref_luma_standard_v2`

- generation: `generated`
- review: `passed`
- approval: `approved`
- storage: `not_uploaded`
- current status: `approved_pending_upload`

`ref_couple_scale_v2`

- generation: `generated`
- review: `passed`
- approval: `approved`
- storage: `not_uploaded`
- current status: `approved_pending_upload`

### Active IDs

Style ID:

`plain_chubby_comic_v2`

Moki character ID:

`cat_moki_01`

Luma character ID:

`fox_luma_01`

Moki outfit ID:

`blue_hoodie_dark_trousers_v2`

Luma outfit ID:

`pink_hoodie_dark_trousers_v2`

### Character Freeze

Current status:

`not_active`

Remaining blocker:

`canonical_storage_registration_pending`

## 18. Required Next Actions

Complete the following actions in order:

1. save the approved Moki reference as `moki_standard_reference_v2.png`
2. save the approved Luma reference as `luma_standard_reference_v2.png`
3. save the approved couple reference as `couple_scale_reference_v2.png`
4. upload all three files to the required Supabase paths
5. verify all three storage paths
6. update this register to `approved_canonical`
7. synchronize `config/channel-config.json`
8. synchronize `prompts/couple-scale-reference.md`
9. activate the initial character freeze
10. enable production workflows to use the canonical references
