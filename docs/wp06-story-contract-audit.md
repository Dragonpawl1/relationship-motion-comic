# WP06 Story Contract Audit

Status: passed
Version: 2.0
Audit date: 2026-07-13
Implementation phase: WP06
Canonical contract state: one_active_contract
Automation deployment status: not_deployed
Public publishing status: blocked_pending_e2e_validation

## 1. Purpose

This document records the final WP06 audit of the recovered and reconciled story-generation system.

WP06 establishes the binding architecture and structured story contract required for later Supabase, JSON2Video, Make, and publishing implementation.

WP06 completion does not mean that the production automation is deployed.

## 2. Audit Context

A complete WP06 story-generation implementation was already present in the repository from earlier work whose chat context was no longer available.

That implementation was recovered through repository inspection.

During reconstruction, temporary parallel schema, prompt, and fixture paths were created. Maintaining two active contracts would create configuration drift.

Decision 034 establishes one canonical WP06 contract and removes the temporary parallel files.

## 3. Canonical Audited Files

- `docs/architecture.md`
- `docs/story-generation-contract.md`
- `docs/decision-log-wp06-addendum.md`
- `docs/content-bible.md`
- `config/channel-config.json`
- `config/story-engine-config.json`
- `schemas/story.schema.json`
- `schemas/scene.schema.json`
- `prompts/story-generator-system.md`
- `prompts/story-generator-user-template.md`
- `examples/story-example-waiting-by-the-door.json`
- `examples/story-example-sofa-spot.json`
- `examples/story-example-shared-moon.json`
- `tests/wp06/validate_story_contract.py`
- `docs/wp06-story-contract-audit.md`

## 4. Removed Parallel Paths

The following temporary parallel files were removed:

- `config/story-schema.json`
- `prompts/story-system.md`
- `tests/wp06/waiting-by-the-door.json`
- `tests/wp06/stealing-the-warm-sofa-spot.json`
- `tests/wp06/shared-moon-long-distance.json`

Result:

`passed`

There is one active story contract, one active story schema, one active scene schema, one active system prompt, and one active user template.

## 5. Architecture Audit

Verified:

- component responsibilities are defined
- the complete target workflow is defined
- JSON and semantic validation occur before persistence
- canonical-reference validation is required
- schema bundling is defined
- idempotency is required
- bounded retries are defined
- error persistence is defined
- duplicate protection is required
- manual review is required
- private or unlisted testing precedes public publishing
- work-package boundaries are defined

Result:

`passed`

## 6. Development Publishing Gate Audit

Binding decision:

`Decision 033 – Development Publishing Gate`

Verified active states:

- canonical asset selection: `enabled`
- character-freeze enforcement: `enabled`
- story-generation contract: `completed`
- story-generation runtime: `configured_pending_wp09`
- scene-image generation: `configured_pending_wp09`
- video rendering: `configured_pending_wp08_wp09`
- social publishing: `blocked_pending_e2e_validation`
- automated production deployment: `not_deployed`
- public publishing allowed: `false`

Final public-publishing blocker:

`wp10_private_end_to_end_test`

Result:

`passed`

## 7. Story Schema Audit

Schema:

`schemas/story.schema.json`

Schema dialect:

`JSON Schema 2020-12`

Verified controls:

- root object required
- unknown properties rejected
- story status fixed to `generated`
- language fixed to `en`
- primary categories restricted
- secondary tags restricted
- archetypes restricted
- conflict values restricted
- resolution values restricted
- duration restricted to 22–32 seconds
- scene count restricted to 3–5
- positive ending fixed to `true`
- canonical style fixed
- canonical character order fixed
- canonical reference order fixed
- character freeze fixed to `active`
- production format fixed to 1080 × 1920 and 9:16
- embedded text fixed to forbidden
- complete anatomy fixed to required
- scene array references the scene schema
- archetype-specific conditional rules are present
- long-distance tag and Boolean conditions are present

Result:

`passed`

## 8. Scene Schema Audit

Schema:

`schemas/scene.schema.json`

Verified controls:

- unknown properties rejected
- scene IDs restricted to `scene_1` through `scene_5`
- scene numbers restricted to 1–5
- scene functions restricted
- scene duration restricted
- location IDs restricted
- character IDs restricted
- character directions structured
- dialogue limited to two bubbles
- dialogue speakers restricted to canonical IDs
- image brief structured
- generated image text fixed to forbidden
- props limited to three
- motion types restricted
- transitions restricted
- canonical reference order fixed
- complete anatomy fixed to required
- correct tail fixed to required
- correct outfit fixed to required
- relative scale fixed to required

Result:

`passed`

## 9. Semantic Validation Audit

The repeatable validator is:

`tests/wp06/validate_story_contract.py`

It resolves the story schema's relative scene-schema reference for standalone validation and checks cross-field rules that JSON Schema does not fully express.

Configured checks:

- scene count equals scene-array length
- scene numbers begin at 1 and remain consecutive
- scene IDs are `scene_1` through `scene_n`
- scene durations sum exactly to total duration
- final scene function is `resolution`
- canonical reference order is exact
- archetype metadata matches the approved mapping
- long-distance Boolean and tag agree
- deprecated values are absent
- character entries are unique per scene
- dialogue bubble order is consecutive
- dialogue does not exceed 12 words per bubble
- dialogue speakers are present in the scene
- prop count does not exceed three
- generated text remains forbidden
- complete anatomy remains required

Validator implementation review:

`passed`

Continuous-integration execution status:

`not_configured`

This means the validator is committed and ready to run, but this audit does not claim that a GitHub Actions job executed it.

## 10. Representative Example Audit

### Waiting by the Door

File:

`examples/story-example-waiting-by-the-door.json`

Verified by repository review:

- approved archetype mapping
- valid category
- four consecutive scenes
- duration total: 26 seconds
- final resolution scene
- positive ending
- canonical IDs and order
- supported motion and transitions
- renderer dialogue separated from image briefs
- generated image text forbidden

Result:

`passed`

### Warm Sofa Spot

File:

`examples/story-example-sofa-spot.json`

Verified by repository review:

- approved archetype mapping
- valid category
- four consecutive scenes
- duration total: 26 seconds
- final resolution scene
- positive ending
- canonical IDs and order
- supported motion and transitions
- renderer dialogue separated from image briefs
- generated image text forbidden

Result:

`passed`

### Shared Moon Long Distance

File:

`examples/story-example-shared-moon.json`

Verified by repository review:

- primary category `sweet_everyday`
- required secondary tag `temporary_long_distance`
- conflict level `none`
- approved long-distance metadata
- four consecutive scenes
- duration total: 26 seconds
- final resolution scene
- romantic reassurance ending
- canonical IDs and order
- generated image text forbidden

Result:

`passed`

## 11. Prompt Audit

### System Prompt

File:

`prompts/story-generator-system.md`

Verified:

- JSON-only output required
- canonical identities fixed
- canonical reference order fixed
- deprecated values forbidden
- adult established-couple context required
- 3–5 scenes required
- 22–32 seconds required
- positive resolution required
- dialogue limits defined
- renderer dialogue separated from image generation
- complete anatomy required
- supported motion and transitions enforced

Result:

`passed`

### User Template

File:

`prompts/story-generator-user-template.md`

Verified runtime variables:

- reserved story ID
- requested archetype
- requested category
- requested secondary tags
- requested duration
- requested scene count
- novelty seed
- recent-story exclusion context
- optional creative constraint

Result:

`passed`

## 12. Engine Configuration Audit

File:

`config/story-engine-config.json`

Verified:

- canonical file paths are explicit
- schema bundling is required before API submission
- maximum generation attempts are limited to three
- validation requirements are explicit
- novelty checks are explicit
- retry behavior is defined
- supported motion and transitions align with the scene schema
- representative example paths are explicit
- public publishing remains blocked
- WP07–WP11 boundaries are explicit
- deprecated parallel paths are recorded

Result:

`passed`

## 13. Canonical Consistency Audit

Active values:

- style: `plain_chubby_comic_v2`
- Moki: `cat_moki_01`
- Luma: `fox_luma_01`
- Moki reference: `ref_moki_standard_v2`
- Luma reference: `ref_luma_standard_v2`
- couple reference: `ref_couple_scale_v2`
- character freeze: `active`

Deprecated active values remain blocked.

Result:

`passed`

## 14. Deployment Boundary Audit

WP06 provides the architecture and story-generation contract.

Not yet implemented:

- Supabase relational data model
- JSON2Video production template
- Make production scenario
- automatic asset resolution
- scene-image generation workflow
- render polling
- approval queue
- Zernio private publishing test
- duplicate-post persistence
- public publishing

The active configuration does not describe these systems as deployed.

Result:

`passed`

## 15. Final Decision

Architecture contract:

`passed`

Canonical story contract:

`passed`

Story schema:

`passed`

Scene schema:

`passed`

Semantic validator implementation:

`passed`

Representative example review:

`passed`

Prompt alignment:

`passed`

Publishing safety gate:

`passed`

Contract reconciliation:

`passed`

WP06 status:

`completed`

Automation deployment status:

`not_deployed`

Public publishing status:

`blocked_pending_e2e_validation`

Remaining WP06 blockers:

`none`

Next work package:

`WP07 – Supabase Data Model`
