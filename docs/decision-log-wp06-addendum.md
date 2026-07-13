# Decision Log Addendum – WP06

Status: active
Version: 1.0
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
- story generation: `configured_pending_wp09`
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

Affected files:

- `docs/architecture.md`
- `docs/content-bible.md`
- `config/channel-config.json`
- `config/story-schema.json`
- `prompts/story-system.md`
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
