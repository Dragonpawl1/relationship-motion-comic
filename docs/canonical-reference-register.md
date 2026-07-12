# Canonical Reference Register – Moki & Luma

Status: active
Version: 2.0
Project phase: phase_1
Active style ID: plain_chubby_comic_v2
Character system: Moki & Luma v2
Character freeze: not_active

## 1. Purpose

This document is the binding register for all visual Moki & Luma references.

It records:

- reference IDs
- character IDs
- style IDs
- filenames
- storage paths
- approval status
- replacement relationships
- generation eligibility
- character-freeze requirements

This register must be checked before any character or scene image is generated.

Only references with the status `approved_canonical` may be used as active canonical generation anchors.

## 2. Status Definitions

### approved_directional

The image defines an approved visual direction but is not yet a complete canonical reference.

It may guide the creation of reference sheets.

It must not be used as the only production anchor.

### approved_canonical

The reference is formally approved and may be used as an active generation anchor.

### pending_generation

The required reference has been defined but has not yet been generated.

### pending_review

The reference has been generated but has not yet received final approval.

### deprecated_superseded

The reference was previously approved but has been replaced by a newer design.

It must not be used for new generation.

### rejected

The reference was reviewed and rejected.

It must not be used.

### archived

The reference is retained only for historical traceability.

It must not be used for production.

## 3. Active Character System

### Moki

Character name:

Moki

Active character ID:

`cat_moki_01`

Species:

chubby orange anthropomorphic cat

Standard outfit:

`blue_hoodie_dark_trousers_v2`

Required visual characteristics:

- orange cat
- compact chubby body
- small black eyes
- blue hoodie
- dark trousers
- orange cat tail
- plain rounded construction
- minimal shading

### Luma

Character name:

Luma

Active character ID:

`fox_luma_01`

Species:

chubby snow-white anthropomorphic fox

Standard outfit:

`pink_hoodie_dark_trousers_v2`

Required visual characteristics:

- snow-white fox
- compact chubby body
- small black eyes
- pointed fox ears
- large snow-white fox tail
- pink hoodie
- dark trousers
- plain rounded construction
- minimal shading

Deprecated Luma character ID:

`cat_luma_01`

The deprecated character ID must not be assigned to new assets.

## 4. Approved Visual Direction

Reference ID:

`ref_style_direction_plain_chubby_v2`

Reference type:

directional couple design reference

Status:

`approved_directional`

Style ID:

`plain_chubby_comic_v2`

Characters represented:

- `cat_moki_01`
- `fox_luma_01`

Approval meaning:

The user-selected image establishes the binding direction for:

- Moki as an orange chubby cat
- Luma as a snow-white chubby fox
- blue hoodie for Moki
- pink hoodie for Luma
- small black eyes
- thick rounded outlines
- simplified faces
- compact proportions
- minimal shading
- plain backgrounds

Limitations:

This image is not yet sufficient as the only canonical production reference because it does not provide fully controlled individual turnaround views.

Storage status:

`pending_archive_upload`

Canonical eligibility:

`directional_only`

The image may guide the creation of the v2 reference sheets but must not activate the character freeze.

## 5. Deprecated Moki Reference v1

Reference ID:

`ref_moki_standard_v1`

Character ID:

`cat_moki_01`

Reference type:

individual character reference sheet

Previous style ID:

`bright_plain_comic_v1`

Filename:

`moki_standard_reference_v1.png`

Supabase path:

`canonical/moki/moki_standard_reference_v1.png`

Previous status:

`approved_canonical`

Current status:

`deprecated_superseded`

Superseded by:

`ref_moki_standard_v2`

Deprecation reason:

- design was too detailed
- character appeared too mature
- eyes were too developed
- shading was too developed
- body construction was not sufficiently chubby
- design did not match the final plain visual direction

Generation eligibility:

`forbidden_for_new_generation`

Historical retention:

`retain_for_traceability`

## 6. Deprecated Luma Reference v1

Reference ID:

`ref_luma_standard_v1`

Deprecated character ID:

`cat_luma_01`

Reference type:

individual character reference sheet

Previous species:

anthropomorphic ivory cat

Previous style ID:

`bright_plain_comic_v1`

Filename:

`luma_standard_reference_v1.png`

Supabase path:

`canonical/luma/luma_standard_reference_v1.png`

Previous status:

`approved_canonical`

Current status:

`deprecated_superseded`

Superseded by:

`ref_luma_standard_v2`

Deprecation reason:

- Luma is no longer a cat
- Luma is now a snow-white fox
- design was too detailed
- character appeared too mature
- eyes were too developed
- shading was too developed
- body construction was not sufficiently chubby
- design did not match the final plain visual direction

Generation eligibility:

`forbidden_for_new_generation`

Historical retention:

`retain_for_traceability`

## 7. Required Moki Reference v2

Reference ID:

`ref_moki_standard_v2`

Character ID:

`cat_moki_01`

Species:

chubby orange anthropomorphic cat

Style ID:

`plain_chubby_comic_v2`

Outfit ID:

`blue_hoodie_dark_trousers_v2`

Reference type:

individual canonical character sheet

Required filename:

`moki_standard_reference_v2.png`

Required Supabase path:

`canonical/moki/moki_standard_reference_v2.png`

Required views:

1. front portrait
2. three-quarter portrait
3. side profile
4. full-body front view

Required background:

plain warm off-white

Required content:

- orange cat
- visibly chubby body
- small black eyes
- simple forehead markings
- blue hoodie
- dark trousers
- orange cat tail
- thick rounded outlines
- flat or near-flat colors
- minimal shading

Forbidden content:

- text
- labels
- character name
- speech bubbles
- logos
- watermarks
- detailed environment
- detailed anime eyes
- human hands
- realistic anatomy

Current status:

`pending_generation`

Approval status:

`not_reviewed`

Generation eligibility:

`not_yet_canonical`

## 8. Required Luma Reference v2

Reference ID:

`ref_luma_standard_v2`

Character ID:

`fox_luma_01`

Species:

chubby snow-white anthropomorphic fox

Style ID:

`plain_chubby_comic_v2`

Outfit ID:

`pink_hoodie_dark_trousers_v2`

Reference type:

individual canonical character sheet

Required filename:

`luma_standard_reference_v2.png`

Required Supabase path:

`canonical/luma/luma_standard_reference_v2.png`

Required views:

1. front portrait
2. three-quarter portrait
3. side profile
4. full-body front view

Required background:

plain warm off-white

Required content:

- snow-white fox
- visibly chubby body
- pointed fox ears
- small black eyes
- pale-pink nose
- optional minimal eyelash accents
- pink hoodie
- dark trousers
- one large snow-white fox tail
- thick rounded outlines
- flat or near-flat colors
- minimal shading

Forbidden content:

- cat ears
- thin cat tail
- orange or red primary fur
- dark ear tips
- dark tail tip
- text
- labels
- character name
- speech bubbles
- logos
- watermarks
- detailed environment
- detailed anime eyes
- human hands
- realistic anatomy

Current status:

`pending_generation`

Approval status:

`not_reviewed`

Generation eligibility:

`not_yet_canonical`

## 9. Required Couple-Scale Reference v2

Reference ID:

`ref_couple_scale_v2`

Characters:

- `cat_moki_01`
- `fox_luma_01`

Style ID:

`plain_chubby_comic_v2`

Reference type:

composite canonical couple-scale sheet

Required filename:

`couple_scale_reference_v2.png`

Required Supabase path:

`canonical/couple/couple_scale_reference_v2.png`

Required relative scale:

- Moki: 1.00
- Luma: approximately 0.94

Required visual groups:

### Group 1 – Standing Front Scale Comparison

- Moki on the left
- Luma on the right
- same ground baseline
- full bodies visible
- Moki subtly taller and broader
- both visibly chubby

### Group 2 – Standard Couple Three-Quarter Two-Shot

- Moki on the left
- Luma on the right
- simple affectionate interaction
- consistent face construction
- consistent relative scale
- no complex pose

### Group 3 – Seated Side-by-Side Scale Comparison

- Moki on the left
- Luma on the right
- both seated on a simple neutral bench or sofa
- relative head and body sizes remain consistent
- both tails remain correct and visible where composition permits

Required background:

plain warm off-white

Allowed environmental element:

one plain neutral seat for the seated view

Forbidden content:

- names
- measurement text
- arrows
- labels
- speech bubbles
- dialogue
- panel numbers
- logos
- watermarks
- decorative room
- detailed furniture
- complex lighting
- character redesign

Current status:

`pending_generation`

Approval status:

`not_reviewed`

Generation eligibility:

`blocked_until_individual_v2_approval`

Execution note:

This reference corresponds to the previously planned Step 18.

Step 18 has not yet been executed.

The couple-scale reference may only be generated after both of the following references are approved:

- `ref_moki_standard_v2`
- `ref_luma_standard_v2`

## 10. Couple Reference Coverage Rule

One approved composite couple-scale sheet may satisfy all three required couple-reference functions when it clearly contains:

- standing scale comparison
- seated scale comparison
- standard couple two-shot

The three functions must be reviewed independently.

Approval fields:

- standing scale comparison: `not_generated`
- seated scale comparison: `not_generated`
- standard couple two-shot: `not_generated`

The composite sheet must not receive `approved_canonical` status if any required function is inconsistent or unusable.

## 11. Optional Future Expression References

### Moki Expression Sheet

Reference ID:

`ref_moki_expressions_v2`

Status:

`not_generated`

Required before first public video:

`no`

Recommended before full automation:

`yes`

### Luma Expression Sheet

Reference ID:

`ref_luma_expressions_v2`

Status:

`not_generated`

Required before first public video:

`no`

Recommended before full automation:

`yes`

## 12. Optional Future Outfit References

The following references are not currently approved or generated:

- Moki sleepwear v2
- Luma sleepwear v2
- Moki bathroom outfit v2
- Luma bathroom outfit v2
- seasonal outfits
- formal outfits
- travel outfits

Until separately approved, production stories may use only:

- `blue_hoodie_dark_trousers_v2`
- `pink_hoodie_dark_trousers_v2`

## 13. Canonical Generation Rules

Before generating a new asset, the system must verify:

1. the active style ID is `plain_chubby_comic_v2`
2. Moki uses character ID `cat_moki_01`
3. Luma uses character ID `fox_luma_01`
4. no deprecated v1 reference is selected
5. only `approved_canonical` references are used as canonical visual anchors
6. production images contain no generated text
7. the selected outfits are approved
8. the selected scene does not require an unapproved reference

## 14. Deprecated-Reference Blocking Rule

The following references must never be selected by an automated production workflow:

- `ref_moki_standard_v1`
- `ref_luma_standard_v1`

The following style ID must never be selected for new production assets:

`bright_plain_comic_v1`

The following character ID must never be assigned to new Luma assets:

`cat_luma_01`

If any of these deprecated values appear in a production request, the request must be rejected before image generation.

## 15. Character Freeze Requirements

Character freeze may only become active after approval of:

- `ref_moki_standard_v2`
- `ref_luma_standard_v2`
- standing scale comparison within `ref_couple_scale_v2`
- seated scale comparison within `ref_couple_scale_v2`
- standard couple two-shot within `ref_couple_scale_v2`

Optional expression and alternative-outfit references are not required for the initial character freeze.

They may be added after the core freeze.

## 16. Current Migration Status

Decision log updated:

`completed`

Visual style lock updated:

`completed`

Character design specification updated:

`completed`

Character brief updated:

`completed`

Content bible updated:

`completed`

Story taxonomy updated:

`completed`

Canonical reference register updated:

`completed_with_this_commit`

Channel configuration updated:

`pending`

Moki generation prompt v2 updated:

`pending`

Luma generation prompt v2 updated:

`pending`

Couple-scale prompt v2 updated:

`pending`

Moki canonical reference v2 generated:

`no`

Luma canonical reference v2 generated:

`no`

Step 18 executed:

`no`

Character freeze:

`not_active`

## 17. Binding Reference Summary

Active directional reference:

`ref_style_direction_plain_chubby_v2`

Deprecated canonical references:

- `ref_moki_standard_v1`
- `ref_luma_standard_v1`

Required new individual references:

- `ref_moki_standard_v2`
- `ref_luma_standard_v2`

Required couple reference:

- `ref_couple_scale_v2`

Active style ID:

`plain_chubby_comic_v2`

Active character IDs:

- `cat_moki_01`
- `fox_luma_01`

Current character freeze:

`not_active`
