# WP09 – Atomic Supabase Runtime Bindings

**Status:** `completed_sql_not_applied`  
**Date:** 2026-07-15  
**Scope:** Database-side transactions required by the WP09 Make automation contract.

## Purpose

The Make worker must not persist a generated story or finalize a completed render through a chain of unrelated REST writes. A route failure between those writes could leave a partially persisted story, missing scenes, an incomplete fingerprint, a render without an approval record, or an idempotency key that does not match the durable state.

`sql/wp09_runtime_bindings.sql` therefore provides two service-role-only PostgreSQL functions.

## `persist_generated_story_bundle`

This function locks the existing story and generation run, validates the supplied bundle shape, and atomically:

1. updates the story with the canonical generated payload;
2. replaces and normalizes all scene records;
3. inserts validation-layer results;
4. inserts or updates the novelty fingerprint;
5. completes the generation run;
6. transitions the story through `generated` to `persisted`; and
7. completes the generation idempotency record.

A duplicate novelty fingerprint, invalid story transition, invalid scene sequence, duration mismatch, or other database constraint causes the entire call to roll back.

## `finalize_render_output_bundle`

This function locks the render job and story, validates the completed MP4 metadata, and atomically:

1. registers the render asset in `renders-public`;
2. creates the render-output record;
3. creates one `pending_review` approval decision;
4. marks the render job as succeeded;
5. transitions the story through `rendered` to `pending_review`;
6. completes render idempotency; and
7. optionally completes callback idempotency.

Repeating finalization for an already completed render returns the existing output instead of creating duplicate assets, outputs, or review decisions.

## Security boundary

Both functions use `security definer`, set a restricted search path, revoke execution from `public`, `anon`, and `authenticated`, and grant execution only to `service_role`.

No publishing table is written by either function. The final state is `pending_review`; public publishing remains unavailable.

## Verification

`sql/verify_wp09_runtime_bindings.sql` runs inside a transaction and rolls back all fixture records. It verifies:

- story and scene persistence;
- generation-run completion;
- validation and fingerprint persistence;
- render registration;
- pending-review handoff;
- idempotency completion; and
- duplicate callback finalization without duplicate rows.

GitHub Actions run 29 passed the PostgreSQL application and verification sequence.

## Live application order

```text
1. sql/schema.sql
2. sql/seed_canonical_assets.sql
3. sql/wp09_runtime_bindings.sql
4. sql/verify_wp07.sql
5. sql/verify_wp09_runtime_bindings.sql
```

The verification scripts roll back their fixture data. Applying these files to the live Supabase project and binding the corresponding Make RPC modules are still outstanding.
