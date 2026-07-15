# Architecture Addendum – WP10 Private E2E Preflight

**Status:** `prepared_not_executed`  
**Date:** 2026-07-15

## Architectural change

WP10 introduces no new production provider and no public-publishing path. It adds a controlled deployment and test boundary around the completed WP06–WP09 repository contracts.

The operational flow is now divided into explicit stages:

```text
Repository validation
→ guarded Supabase deployment
→ Make scenario construction while disabled
→ encrypted connection binding
→ idempotent ingestion dry run
→ one structured story generation
→ approved scene-asset gate
→ one private render
→ atomic pending-review handoff
→ manual review
→ optional private or unlisted publish test
→ separate WP11 launch evaluation
```

## Deployment control

`scripts/apply_supabase_contract.sh` is the only repository-provided live database application entry point for WP10. It supports:

- read-only state inspection;
- a one-time full schema application;
- runtime-bindings-only application for an existing WP07 deployment; and
- rollback-only verification.

Database-changing modes require a fixed explicit confirmation token. A full application refuses to continue when `public.stories` already exists, preventing blind replay of the non-idempotent base schema.

## Preflight control

`scripts/wp10_preflight.py` performs repository and optional environment-name checks without network calls. It does not print secret values. It validates that:

- live deployment flags remain false;
- public publishing remains disabled;
- required contracts and SQL functions exist;
- the deployment script contains its safety modes and confirmation guard; and
- repository files do not contain recognizable credential literals.

## Runtime boundaries

The Make scenarios remain disabled until:

1. the Supabase schema, seed, and runtime bindings are applied;
2. both rollback-only database verifications pass;
3. the three Make scenarios are constructed;
4. encrypted connections and webhook authentication are bound; and
5. sequential processing is verified.

The first end-to-end run uses `manual_review_without_publishing`. Private or unlisted publishing is a separate optional stage after an append-only `approved_private_test` decision.

## Evidence model

WP10 requires persisted evidence rather than a verbal success declaration. Required evidence includes:

- one story and one workflow idempotency identity;
- validated structured story output;
- normalized scenes and novelty fingerprint;
- one approved selected HTTPS primary image per scene;
- one render project per revision;
- one render asset and output;
- one pending-review record;
- duplicate ingest and callback replays without duplicate records; and
- no public publish action.

## Public launch boundary

WP10 success does not enable public publishing. It only makes the project eligible for a separate WP11 launch evaluation. The database still contains no public approval or visibility state.
