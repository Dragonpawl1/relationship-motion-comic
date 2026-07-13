# Decision Log Addendum – WP06

Status: active
Version: 1.1
Implementation phase: WP06
Last updated: 2026-07-13

## Purpose

This addendum records binding decisions introduced during WP06 before the next consolidated rewrite of `docs/decision-log.md`.

The decisions in this file have the same binding force as entries in the main decision log. A future consolidation must copy them into `docs/decision-log.md` without changing their meaning.

---

## Decision 033 – Development Publishing Gate

Decision status:

`approved`

Implementation phase:

`WP06`

Previous configuration state:

- canonical asset selection was enabled
- character-freeze enforcement was enabled
- story generation was marked enabled
- scene-image generation was marked enabled
- video rendering was marked enabled
- social publishing was marked enabled

Problem:

The canonical character and content system is approved, but the production automation, renderer templates, database workflow, private publishing test, approval queue, and duplicate-post protection are not yet deployed.

Marking public social publishing as enabled would therefore describe a capability that has not passed its required safety gates.

New binding state:

- canonical asset selection: `enabled`
- character-freeze enforcement: `enabled`
- story-generation contract: `completed`
- story-generation runtime: `configured_pending_wp09`
- scene-image generation: `configured_pending_wp09`
- video rendering: `configured_pending_wp08_wp09`
- social publishing: `blocked_pending_e2e_validation`
- automated production deployment: `not_deployed`
- public publishing allowed: `false`

Permitted development publishing modes:

- private
- unlisted
- manual review without publishing

Public publishing remains blocked until all of the following conditions have passed:

1. story output validation
2. asset-selection validation
3. speech-bubble readability validation
4. private or unlisted end-to-end publishing test
5. duplicate-post protection
6. manual approval gate
7. platform-post ID persistence
8. retry and failure-path validation

The final public-publishing blocker is:

`wp10_private_end_to_end_test`

Reason:

The project requires validation before scaling and must not publish unreviewed development outputs publicly.

Affected active files:

- `docs/architecture.md`
- `docs/content-bible.md`
- `config/channel-config.json`
- `config/story-engine-config.json`
- `docs/wp06-story-contract-audit.md`

Affected future systems:

- Supabase schema
- Make automation
- JSON2Video templates
- Zernio publishing workflow
- approval queue
- duplicate-post protection

Reactivation rule:

Public social publishing may only change to `enabled` through a new documented decision after the WP10 private end-to-end audit has passed.

---

## Decision 034 – Canonical WP06 Story Contract Reconciliation

Decision status:

`approved`

Implementation phase:

`WP06`

Context:

A pre-existing WP06 story-generation implementation was recovered from the repository after part of the working chat context was no longer available.

That implementation already contained a complete contract, separate story and scene schemas, a system prompt, a user template, an engine configuration, and three representative examples.

During reconstruction, temporary parallel placeholder paths were also populated. Keeping two active story contracts would create schema drift and ambiguous runtime selection.

Canonical WP06 files:

- `docs/story-generation-contract.md`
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
- `docs/architecture.md`

Deprecated parallel paths:

- `config/story-schema.json`
- `prompts/story-system.md`
- `tests/wp06/waiting-by-the-door.json`
- `tests/wp06/stealing-the-warm-sofa-spot.json`
- `tests/wp06/shared-moon-long-distance.json`

Binding rule:

Only the canonical WP06 files may be used for future Supabase, OpenAI, Make, renderer, and publishing implementations.

The deprecated parallel files must be removed rather than maintained as alternate contracts.

Schema-delivery rule:

The repository story schema may retain its relative reference to `scene.schema.json`.

Before an OpenAI request, the orchestration layer must resolve the relative reference and send a self-contained schema bundle.

Work-package sequence after reconciliation:

1. WP07 – Supabase Data Model
2. WP08 – JSON2Video Rendering Template
3. WP09 – Make Automation
4. WP10 – Private End-to-End Test
5. WP11 – Public Launch Gate

Reason:

One canonical contract prevents conflicting field names, enum values, example formats, validation logic, and downstream database mappings.

Affected files:

- `docs/architecture.md`
- `docs/content-bible.md`
- `config/channel-config.json`
- `config/story-engine-config.json`
- `tests/wp06/validate_story_contract.py`
- `docs/wp06-story-contract-audit.md`

Reconciliation result:

`one_canonical_wp06_contract`
