# Story Generator User Template – Moki & Luma

Generate one schema-valid Moki & Luma story using the variables below.

## Required variables

reserved_story_id:
{{reserved_story_id}}

requested_archetype_id:
{{requested_archetype_id}}

requested_primary_category:
{{requested_primary_category}}

requested_secondary_tags:
{{requested_secondary_tags_json}}

requested_duration_seconds:
{{requested_duration_seconds}}

requested_scene_count:
{{requested_scene_count}}

novelty_seed:
{{novelty_seed}}

## Recent-story exclusion context

Do not substantially repeat these recent accepted stories:

{{recent_story_summaries_json}}

## Optional creative constraint

{{optional_creative_constraint}}

## Output requirement

Return exactly one JSON object.

Use `reserved_story_id` without alteration.

The object must validate against:

- `schemas/story.schema.json`
- `schemas/scene.schema.json`

The scene durations must sum exactly to `requested_duration_seconds`.

The number of scenes must equal `requested_scene_count`.

Do not include any prose outside the JSON object.
