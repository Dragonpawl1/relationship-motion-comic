# Moki & Luma – Relationship Motion Comic

Automated short-form relationship-comic production system for TikTok, Instagram Reels, and YouTube Shorts.

## Current status

| Work package | Status |
|---|---|
| WP05 – Canonical character system | completed |
| WP06 – Story-generation contract | completed |
| WP07 – Supabase data model | completed_schema_not_applied |
| WP08 – JSON2Video rendering template | next |
| WP09 – Make automation | pending |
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

## Database deployment boundary

The WP07 schema is committed and documented but has not been applied to the live Supabase project.

Required application order before WP09 runtime deployment:

```text
1. sql/schema.sql
2. sql/seed_canonical_assets.sql
3. sql/verify_wp07.sql
```

The verification script runs inside a transaction and rolls its test records back.

## Automated repository validation

`.github/workflows/contract-validation.yml` validates:

- WP06 story fixtures
- WP07 repository consistency
- PostgreSQL schema application
- canonical asset seed
- transactional database verification
