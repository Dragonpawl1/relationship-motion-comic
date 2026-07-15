# Moki & Luma – Relationship Motion Comic

Automated short-form relationship-comic production system for TikTok, Instagram Reels, and YouTube Shorts.

## Current status

| Work package | Status |
|---|---|
| WP05 – Canonical character system | completed |
| WP06 – Story-generation contract | completed |
| WP07 – Supabase data model | completed_schema_not_applied |
| WP08 – JSON2Video rendering contract | completed_template_not_deployed |
| WP09 – Make automation and runtime bindings | completed_repository_contract_not_deployed |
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
Secure Make ingestion webhook
→ Supabase workflow idempotency claim
→ OpenAI structured story generation
→ atomic Supabase story-bundle persistence
→ approved scene-asset resolution or candidate generation for review
→ deterministic JSON2Video payload construction
→ JSON2Video submission with immediate project-ID persistence
→ callback or polling finalization
→ atomic Supabase render-output and review handoff
→ manual review
→ private or unlisted Zernio test in WP10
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

## Canonical WP09 files

- `config/make-automation-config.json`
- `config/runtime-bindings-config.json`
- `schemas/workflow-trigger.schema.json`
- `schemas/render-status-callback.schema.json`
- `automation/make/wp09-scenario-spec.json`
- `automation/make/request-templates.json`
- `examples/workflow-trigger-example.json`
- `examples/render-status-callback-example.json`
- `sql/wp09_runtime_bindings.sql`
- `sql/verify_wp09_runtime_bindings.sql`
- `tests/wp09/validate_make_contract.py`
- `tests/wp09/validate_runtime_bindings.py`
- `docs/wp09-make-automation.md`
- `docs/wp09-runtime-bindings.md`
- `docs/architecture-wp09-addendum.md`
- `docs/decision-log-wp09-addendum.md`
- `docs/wp09-automation-audit.md`
- `docs/wp09-runtime-bindings-audit.md`

## Database deployment boundary

The WP07 schema and WP09 runtime bindings are committed and automatically validated, but they have not been applied to the live Supabase project.

Required application order before Make runtime activation:

```text
1. sql/schema.sql
2. sql/seed_canonical_assets.sql
3. sql/wp09_runtime_bindings.sql
4. sql/verify_wp07.sql
5. sql/verify_wp09_runtime_bindings.sql
```

Both verification scripts run inside transactions and roll their fixture records back.

The WP09 migration adds two service-role-only atomic operations:

- `persist_generated_story_bundle`
- `finalize_render_output_bundle`

These prevent partial multi-table persistence during story generation and render finalization.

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

## Make deployment boundary

WP09 defines three disabled Make scenarios:

- secure ingestion webhook;
- scheduled sequential pipeline worker; and
- secure JSON2Video callback fast path.

The repository specification defines module order, mappings, idempotency, retries, asset-review gates, render submission, polling, atomic database operations, and manual-review handoff. It does not claim an account-independent importable Make blueprint because webhook IDs, data structures, and provider connections must be bound in the target Make organization.

Before WP10:

1. apply and verify the Supabase database sequence;
2. create the three Make scenarios from the binding specification;
3. bind the two atomic Supabase RPC calls;
4. bind encrypted Supabase, OpenAI, JSON2Video, and webhook connections;
5. confirm sequential processing;
6. keep all scenarios disabled until a dry run is reviewed; and
7. run one private end-to-end fixture.

No live Make execution, OpenAI generation, image generation, JSON2Video render, or publishing action is claimed by WP09.

## Automated repository validation

`.github/workflows/contract-validation.yml` validates:

- WP06 story fixtures
- WP07 repository consistency
- PostgreSQL schema application
- canonical asset seed
- WP07 transactional database verification
- WP08 render-input schema
- deterministic JSON2Video payload construction
- speech-bubble safe areas
- motion and transition mappings
- WP09 trigger and callback schemas
- Make scenario order and idempotency claims
- generated-asset review gates
- render project persistence and reuse
- WP09 atomic runtime-binding structure
- transactional story-bundle persistence
- transactional render finalization and review handoff
- duplicate callback finalization
- absence of publishing modules
