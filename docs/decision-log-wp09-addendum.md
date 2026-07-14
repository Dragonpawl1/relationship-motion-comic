# Decision Log Addendum – WP09

## Decision 050 — Use a persisted state-machine worker

**Decision:** Make advances stories from Supabase state instead of running the full pipeline inside one webhook execution.

**Reason:** Story generation, asset review, and asynchronous rendering have different durations and failure modes. Persisted state supports safe retries and restartability.

## Decision 051 — Separate ingestion, worker, and render callback

**Decision:** WP09 defines three Make scenarios.

**Reason:** Ingestion can return HTTP 202 quickly, the scheduled worker can process one story sequentially, and the callback can accelerate render completion without becoming the only completion path.

## Decision 052 — Supabase remains the orchestration source of truth

**Decision:** Durable workflow state, attempts, provider identifiers, outputs, approvals, and errors are stored in WP07 tables.

**Reason:** Make scenario memory is not sufficient for recovery, auditability, or duplicate prevention.

## Decision 053 — Claim idempotency before every provider side effect

**Decision:** The worker calls `claim_idempotency_key` before OpenAI generation, candidate image generation, and JSON2Video submission.

**Reason:** Provider POST requests can be retried by automation platforms and may not be idempotent.

## Decision 054 — Persist JSON2Video project IDs immediately

**Decision:** The project identifier is written to `render_jobs.external_job_id` in the module directly after submission.

**Reason:** Once an identifier exists, retries must poll the existing project rather than create a duplicate render.

## Decision 055 — Generated scene images require review

**Decision:** Candidate images enter `validation_pending`, remain unselected, and are never automatically approved in WP09.

**Reason:** Canonical character consistency and the no-embedded-text rule require an explicit quality gate.

## Decision 056 — Repository spec instead of a falsely portable Make blueprint

**Decision:** `wp09-scenario-spec.json` is the binding repository contract. An account-independent importable blueprint is not claimed.

**Reason:** Make blueprints contain account-specific webhook, connection, and data-structure metadata that must be bound in the target organization.

## Decision 057 — Polling remains available when callbacks fail

**Decision:** The scheduled worker polls persisted JSON2Video projects even when a callback connection is configured.

**Reason:** Callback delivery must not be a single point of failure.

## Decision 058 — WP09 excludes publishing

**Decision:** No Zernio or social-platform module is included.

**Reason:** Public publishing remains blocked by Decisions 033, 040, and 049 until the WP10 private end-to-end gate passes.
