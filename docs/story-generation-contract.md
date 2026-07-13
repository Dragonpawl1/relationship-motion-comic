# WP06 Story Generation Contract – Moki & Luma

Status: active
Version: 1.0
Project phase: phase_1
Last updated: 2026-07-13
Language: English
Story engine status: ready_for_make_implementation
Character freeze: active
Canonical system: approved_canonical

## 1. Purpose

This document defines the binding structured-output contract for automated Moki & Luma story generation.

The contract is used by:

- OpenAI story generation
- Make orchestration
- JSON Schema validation
- Supabase persistence
- scene-asset planning
- JSON2Video rendering preparation
- human quality review
- duplicate detection
- publishing preparation

A story is accepted only when it passes:

1. JSON syntax validation
2. `schemas/story.schema.json`
3. `schemas/scene.schema.json`
4. semantic cross-field validation
5. canonical-reference validation
6. dialogue validation
7. visual-producibility validation
8. novelty validation

## 2. Binding Files

- `docs/content-bible.md`
- `docs/story-taxonomy.md`
- `docs/character-brief.md`
- `docs/character-design-spec.md`
- `docs/visual-style-lock.md`
- `docs/canonical-reference-register.md`
- `config/channel-config.json`
- `config/story-engine-config.json`
- `schemas/story.schema.json`
- `schemas/scene.schema.json`
- `prompts/story-generator-system.md`
- `prompts/story-generator-user-template.md`

Canonical images override conflicting written text.

## 3. Output Format

The generator must return exactly one JSON object.

It must not return:

- Markdown
- code fences
- explanations
- headings
- comments
- text before the JSON
- text after the JSON
- unknown keys
- null placeholders for required values

The top-level object must validate against:

`schemas/story.schema.json`

Every scene must validate against:

`schemas/scene.schema.json`

## 4. Story-Level Requirements

Every generated story must contain:

- `schema_version`
- `story_id`
- `status`
- `language`
- `title`
- `logline`
- `primary_category`
- `secondary_tags`
- `archetype_id`
- `conflict_level`
- `conflict_type`
- `resolution_type`
- `ending_tone`
- `duration_seconds`
- `scene_count`
- `positive_ending`
- `temporary_long_distance`
- `canonical_system`
- `production_constraints`
- `scenes`

Binding values:

- schema version: `1.0`
- status: `generated`
- language: `en`
- duration: 22–32 seconds
- default duration: 26 seconds
- scene count: 3–5
- default scene count: 4
- positive ending: required
- adult established-couple context: required

## 5. Primary Categories

Exactly one primary category is required:

- `sweet_everyday`
- `cheeky_romantic`
- `light_misunderstanding`

Long-term distribution:

- `sweet_everyday`: 40 percent
- `cheeky_romantic`: 30 percent
- `light_misunderstanding`: 30 percent

Distribution is controlled by the orchestrator over time, not by a single generated story.

## 6. Supported Phase 1 Archetypes

Automated WP06 generation is initially restricted to the three fully specified archetypes:

### waiting_by_the_door

- permitted primary categories: `sweet_everyday`, `light_misunderstanding`
- conflict level: `very_light`
- conflict type: `timing_mismatch`
- resolution type: `reunion`
- ending tone: `affectionate_reunion`

### stealing_the_warm_sofa_spot

- permitted primary categories: `cheeky_romantic`, `light_misunderstanding`
- conflict level: `very_light`
- conflict type: `shared_space_dispute`
- resolution type: `making_room`
- ending tone: `cozy_affection`

### shared_moon_long_distance

- primary category: `sweet_everyday`
- required secondary tag: `temporary_long_distance`
- conflict level: `none`
- conflict type: `temporary_distance`
- resolution type: `reassuring_message`
- ending tone: `romantic_reassurance`
- `temporary_long_distance`: `true`

## 7. Temporary Long Distance

Temporary long distance is a cross-category secondary classification, not a primary category.

Rules:

- target share: approximately 5–10 percent
- `temporary_long_distance: true` requires the tag `temporary_long_distance`
- the tag `temporary_long_distance` requires `temporary_long_distance: true`
- the situation must be temporary
- emotional trust must remain intact
- the story must anticipate reunion or communicate continuing closeness

Forbidden implications:

- abandonment
- permanent separation
- distrust
- surveillance
- infidelity
- relationship instability
- emotional punishment

## 8. Scene Structure

Each scene must contain:

- sequential `scene_id`
- sequential `scene_number`
- one approved scene function
- duration
- location
- time of day
- emotional beat
- structured character directions
- renderer dialogue
- structured image brief
- zero to three props
- supported motion
- transition
- all canonical reference IDs
- quality requirements

Approved scene functions:

- `setup`
- `development`
- `turn`
- `reaction`
- `resolution`

Rules:

- the final scene must use `resolution`
- a four-scene story normally uses `setup`, `development`, `turn`, `resolution`
- a five-scene story may add `reaction`
- a three-scene story normally uses `setup`, `turn`, `resolution`
- `scene_count` must equal the number of scene objects
- scene numbers and IDs must be consecutive
- the sum of scene durations must equal `duration_seconds`

## 9. Dialogue Rules

Dialogue is renderer metadata and must not be generated inside the image.

Rules:

- language: English
- zero to two bubbles per scene
- preferred words per bubble: 2–10
- hard maximum: 12 words
- bubble order must be unique and consecutive inside a scene
- dialogue must be concise and internationally understandable
- dialogue must sound like an established adult couple
- narration is not used in Phase 1
- serious hostility is forbidden

Dialogue may be:

- warm
- playful
- cheeky
- surprised
- mock-annoyed
- apologetic
- reassuring
- quiet

## 10. Canonical System

Every story and every scene must use:

- style ID: `plain_chubby_comic_v2`
- Moki character ID: `cat_moki_01`
- Luma character ID: `fox_luma_01`
- Moki reference ID: `ref_moki_standard_v2`
- Luma reference ID: `ref_luma_standard_v2`
- couple reference ID: `ref_couple_scale_v2`
- character freeze: `active`

The reference order is binding:

1. `ref_moki_standard_v2`
2. `ref_luma_standard_v2`
3. `ref_couple_scale_v2`

Deprecated values are rejected:

- `bright_plain_comic_v1`
- `cat_luma_01`
- `ref_moki_standard_v1`
- `ref_luma_standard_v1`

## 11. Character Rules

Moki remains:

- adult male-coded orange anthropomorphic cat
- compact and visibly chubby
- blue hoodie and dark trousers
- orange paws and feet
- three forehead stripes
- one medium-short orange cat tail
- relative scale `1.00`

Luma remains:

- adult female-coded snow-white anthropomorphic fox
- compact and visibly chubby
- pink hoodie and dark trousers
- white paws and feet
- pointed fox ears
- exactly one large fluffy white fox tail
- relative scale approximately `0.94`

Moki is only subtly taller and broader.

Luma must never appear child-sized.

## 12. Image-Brief Rules

Every scene includes one structured image brief.

Production format:

- 1080 × 1920 pixels
- 9:16
- one image per scene
- characters as primary focus
- minimal background
- maximum three important props
- planned negative space for renderer overlays

Generated images must contain no:

- speech bubbles
- dialogue
- captions
- subtitles
- panel numbers
- character names
- logos
- watermarks
- readable text

## 13. Motion Rules

Supported motion:

- `static_hold`
- `slow_zoom`
- `slow_pan`
- `slight_shake`
- `two_frame_reaction`
- `simple_blush_change`
- `simple_eye_close_change`
- `minimal_environmental_overlay`

Supported transitions:

- `cut`
- `crossfade`
- `fade`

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

## 14. Semantic Validation

JSON Schema validation is necessary but not sufficient.

The Make validation layer must additionally confirm:

- `scene_count` equals `scenes.length`
- scene IDs are exactly `scene_1` through `scene_n`
- scene numbers are exactly 1 through n
- the final scene function is `resolution`
- scene durations sum exactly to `duration_seconds`
- dialogue contains no more than 12 words per bubble
- dialogue bubble order is consecutive per scene
- each character appears no more than once per scene
- all canonical reference arrays use the binding order
- prop count does not exceed the declared maximum
- long-distance Boolean and tag are mutually consistent
- archetype metadata matches the approved archetype mapping
- the ending is positive and affectionate
- no deprecated value is present in active fields

## 15. Novelty Validation

The story engine must compare a candidate against recent accepted stories.

Reject or regenerate when:

- the title duplicates a recent title
- the logline is substantially equivalent to a recent logline
- the same archetype, role assignment, dialogue punchline, and resolution combination was recently used
- more than one dialogue line is copied from an example
- the story is only a superficial word replacement of a recent story

Examples define structure, not reusable scripts.

## 16. Validation Error Codes

Recommended error codes:

- `STORY_JSON_INVALID`
- `STORY_SCHEMA_INVALID`
- `SCENE_SCHEMA_INVALID`
- `SCENE_COUNT_MISMATCH`
- `SCENE_SEQUENCE_INVALID`
- `DURATION_TOTAL_MISMATCH`
- `RESOLUTION_SCENE_MISSING`
- `DIALOGUE_WORD_LIMIT_EXCEEDED`
- `DIALOGUE_ORDER_INVALID`
- `CANONICAL_REFERENCE_MISSING`
- `CANONICAL_REFERENCE_ORDER_INVALID`
- `DEPRECATED_VALUE_PRESENT`
- `LONG_DISTANCE_CLASSIFICATION_INVALID`
- `ARCHETYPE_MAPPING_INVALID`
- `UNSUPPORTED_MOTION_REQUIRED`
- `EMBEDDED_TEXT_REQUESTED`
- `POSITIVE_ENDING_MISSING`
- `UNSAFE_RELATIONSHIP_DYNAMIC`
- `STORY_DUPLICATE_DETECTED`

## 17. Retry Policy

A failed candidate must not be stored as approved.

Recommended flow:

1. generate candidate
2. validate
3. return validation errors to the repair prompt
4. permit one structured repair attempt
5. validate again
6. permit one complete regeneration attempt
7. route persistent failure to `validation_failed`

Maximum automatic generation attempts:

`3`

## 18. Acceptance State

A story becomes eligible for database persistence when:

- JSON syntax passes
- both schemas pass
- semantic validation passes
- novelty validation passes
- canonical validation passes

Initial accepted state:

`generated`

Database and workflow statuses are defined in WP07.

## 19. Schema Delivery

The repository story schema references the scene schema through:

`scene.schema.json`

Before an API request that requires a self-contained schema, the orchestration layer must resolve the relative reference and send a bundled schema.

An unresolved external reference must not be sent to the generation endpoint.

The standalone scene schema remains the binding source for scene validation.
