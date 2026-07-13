# Moki & Luma – Relationship Motion Comic

Automated short-form relationship-comic production system for TikTok, Instagram Reels, and YouTube Shorts.

## Current status

| Work package | Status |
|---|---|
| WP05 – Canonical character system | completed |
| WP06 – Story-generation contract | completed |
| WP07 – Supabase data model | completed_schema_not_applied |
| WP08 – JSON2Video rendering contract | completed_template_not_deployed |
| WP09 – Make automation | next |
| WP10 – Private end-to-end test | pending |
| WP11 – Public launch gate | pending |

Public publishing remains blocked until the WP10 private end-to-end gate has passed.

## Active canonical system

- style: `plain_chubby_comic_v2`
- Moki: `cat_moki_01`
- Luma: `fox_luma_01`
- Moki reference: `ref_moki_standard_v2`
- Luma reference: `ref_luma_standard_v2`
- couple reference: `ref_couple_scale_v2`
- character freeze: `active`

## Core architecture

```text
Make
→ OpenAI structured story generation
→ Supabase Database and Storage
→ scene-asset resolution or generation
→ deterministic JSON2Video payload construction
→ JSON2Video rendering
→ manual review
→ private or unlisted Zernio test
→ later public-launch gate
```

## Canonical WP06 files

- `docs/story-generation-contract.md`
- `config/story-engine-config.json`
- `schemas/story.schema.json`
- `schemas/scene.schema.json`
- `prompts/story-generator-system.md`
- `prompts/story-generator-user-template.md`

## Canonical WP07 files

- `sql/schema.sql`
- `sql/seed_canonical_assets.sql`
- `sql/verify_wp07.sql`
- `config/database-config.json`
- `docs/wp07-supabase-data-model.md`
- `docs/architecture-wp07-addendum.md`
- `docs/decision-log-wp07-addendum.md`
- `docs/wp07-data-model-audit.md`
- `tests/wp07/validate_data_model.py`

## Canonical WP08 files

- `config/render-engine-config.json`
- `schemas/render-input.schema.json`
- `renderers/json2video/build_render_payload.py`
- `templates/json2video/movie-template-v1.json`
- `examples/render-input-waiting-by-the-door.json`
- `tests/wp08/validate_render_contract.py`
- `docs/wp08-json2video-rendering-contract.md`
- `docs/architecture-wp08-addendum.md`
- `docs/decision-log-wp08-addendum.md`
- `docs/wp08-rendering-audit.md`

## Database deployment boundary

The WP07 schema is committed and documented but has not been applied to the live Supabase project.

Required application order before WP09 runtime deployment:

```text
1. sql/schema.sql
2. sql/seed_canonical_assets.sql
3. sql/verify_wp07.sql
```

The verification script runs inside a transaction and rolls its test records back.

## Renderer deployment boundary

The WP08 JSON2Video contract and deterministic payload builder are committed but not connected to a live JSON2Video account.

The builder creates:

- custom 1080 × 1920 movies
- renderer-added HTML speech bubbles
- safe-area-aware dialogue placement
- static, zoom, pan, shake, and approved two-frame effects
- cut, crossfade, and fade mappings
- optional approved background audio
- webhook correlation metadata

A live render is reserved for the WP10 private end-to-end test after WP09 connects Make, Supabase, OpenAI, JSON2Video, and the approval workflow.

## Automated repository validation

`.github/workflows/contract-validation.yml` validates:

- WP06 story fixtures
- WP07 repository consistency
- PostgreSQL schema application
- canonical asset seed
- transactional database verification
- WP08 render-input schema
- deterministic JSON2Video payload construction
- speech-bubble safe areas
- motion and transition mappings
