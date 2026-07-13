# WP06 Story Contract Audit

Status: passed
Version: 1.0
Audit date: 2026-07-13
Implementation phase: WP06
Automation deployment status: not_deployed
Public publishing status: blocked_pending_e2e_validation

## 1. Purpose

This document records the formal WP06 audit of the system architecture, story JSON contract, structured story prompt, development publishing gate, and representative test fixtures.

WP06 establishes the contract required for later Supabase, renderer, Make, and publishing implementation. It does not claim that those integrations are already deployed.

## 2. Audited Files

- `docs/architecture.md`
- `docs/decision-log-wp06-addendum.md`
- `config/story-schema.json`
- `prompts/story-system.md`
- `tests/wp06/validate_story_contract.py`
- `tests/wp06/waiting-by-the-door.json`
- `tests/wp06/stealing-the-warm-sofa-spot.json`
- `tests/wp06/shared-moon-long-distance.json`

## 3. Architecture Audit

Verified:

- component responsibilities are defined
- the end-to-end workflow is defined
- validation occurs before persistence and rendering
- canonical reference enforcement is required
- idempotency is required
- duplicate protection is required
- bounded retry behavior is defined
- error persistence is defined
- manual approval is required
- private or unlisted testing precedes public publishing
- work-package boundaries are defined

Result:

`passed`

## 4. Development Publishing Gate Audit

Binding decision:

`Decision 033 – Development Publishing Gate`

Verified target states:

- canonical asset selection: `enabled`
- character-freeze enforcement: `enabled`
- story generation: `configured_pending_wp09`
- scene-image generation: `configured_pending_wp09`
- video rendering: `configured_pending_wp08_wp09`
- social publishing: `blocked_pending_e2e_validation`
- automated production deployment: `not_deployed`
- public publishing allowed: `false`

Final public-publishing blocker:

`wp10_private_end_to_end_test`

Result:

`passed`

## 5. JSON Schema Audit

Schema:

`config/story-schema.json`

Schema version:

`1.0`

JSON Schema dialect:

`2020-12`

Verified structural controls:

- root object required
- unknown top-level properties rejected
- all required story fields defined
- primary category restricted to approved IDs
- temporary long-distance tag restricted to approved ID
- conflict level restricted to approved IDs
- duration restricted to 22–32 seconds
- scene count restricted to 3–5
- ending tone restricted to positive approved IDs
- canonical IDs fixed with constant values
- quality guards fixed to `true`
- scenes restricted to approved fields
- location IDs restricted
- character IDs restricted
- outfit IDs restricted
- motion IDs restricted
- transition IDs restricted
- asset strategies restricted
- generated image text fixed to forbidden
- complete anatomy fixed to required
- important props limited to three

Schema-definition validation result:

`passed`

## 6. Cross-Field Business-Rule Audit

The repeatable validator checks rules that JSON Schema cannot fully express by itself.

Verified checks:

- `scene_count` equals scene-array length
- scene indexes begin at 1 and are sequential
- scene durations sum exactly to total duration
- final scene function is `resolution`
- shared-moon stories use `temporary_long_distance`
- shared-moon conflict level is `none`
- dialogue speakers are present in their scenes
- dialogue does not exceed 12 words
- outfit IDs match present characters
- canonical reference IDs match present characters
- couple scenes include `ref_couple_scale_v2`
- important props do not exceed three
- embedded text remains forbidden
- complete anatomy remains required

Result:

`passed`

## 7. Fixture Audit

### Fixture 1 – Waiting by the Door

File:

`tests/wp06/waiting-by-the-door.json`

Verified:

- primary category: `sweet_everyday`
- archetype: `waiting_by_the_door`
- conflict level: `very_light`
- scene count: 4
- duration: 26 seconds
- final scene: `resolution`
- ending tone: `affectionate_reunion`
- schema validation: passed
- cross-field validation: passed

### Fixture 2 – Warm Sofa Spot

File:

`tests/wp06/stealing-the-warm-sofa-spot.json`

Verified:

- primary category: `cheeky_romantic`
- archetype: `stealing_the_warm_sofa_spot`
- conflict level: `very_light`
- scene count: 4
- duration: 24 seconds
- final scene: `resolution`
- ending tone: `cozy_affection`
- schema validation: passed
- cross-field validation: passed

### Fixture 3 – Shared Moon Long Distance

File:

`tests/wp06/shared-moon-long-distance.json`

Verified:

- primary category: `sweet_everyday`
- secondary tag: `temporary_long_distance`
- archetype: `shared_moon_long_distance`
- conflict level: `none`
- scene count: 4
- duration: 28 seconds
- final scene: `resolution`
- ending tone: `romantic_reassurance`
- schema validation: passed
- cross-field validation: passed

Combined validator result:

```text
PASS: 3 WP06 story fixtures are valid
```

## 8. Prompt Alignment Audit

Verified prompt controls:

- output is JSON only
- output contract points to `config/story-schema.json`
- caller-selected primary category is binding
- caller-selected secondary tags are binding
- recent stories are used for duplicate avoidance
- canonical IDs are fixed
- deprecated IDs are blocked
- characters remain an adult established couple
- category rules are defined
- long-distance rules are defined
- scene and duration limits are defined
- final resolution is mandatory
- positive ending is mandatory
- dialogue limits are defined
- image prompts forbid generated text
- negative prompts require explicit continuity exclusions
- motion and transition enums align with the schema
- self-check covers schema and business rules

Result:

`passed`

## 9. Canonical Consistency Audit

Active values:

- style ID: `plain_chubby_comic_v2`
- Moki character ID: `cat_moki_01`
- Luma character ID: `fox_luma_01`
- Moki outfit: `blue_hoodie_dark_trousers_v2`
- Luma outfit: `pink_hoodie_dark_trousers_v2`
- Moki reference: `ref_moki_standard_v2`
- Luma reference: `ref_luma_standard_v2`
- couple reference: `ref_couple_scale_v2`

Deprecated values remain excluded from active story output.

Result:

`passed`

## 10. Deployment Boundary Audit

WP06 provides design and validation contracts only.

Not yet implemented:

- Supabase relational schema
- Make scenarios
- automated image generation
- JSON2Video template
- render polling
- approval queue
- Zernio private test
- duplicate-post persistence
- public publishing

The documentation does not treat those capabilities as deployed.

Result:

`passed`

## 11. Final Decision

Architecture contract:

`passed`

Publishing safety gate:

`passed`

JSON Schema:

`passed`

Cross-field validation:

`passed`

Representative fixtures:

`passed`

Prompt alignment:

`passed`

Canonical consistency:

`passed`

WP06 story-contract status:

`completed`

Automation deployment status:

`not_deployed`

Public publishing status:

`blocked_pending_e2e_validation`

Remaining WP06 blockers:

`none`

Next work package:

`WP07 – Supabase Data Model`
