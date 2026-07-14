# Architecture Addendum – WP09 Make Automation

**Status:** completed scenario contract, not deployed  
**Date:** 2026-07-14

## Added orchestration layer

WP09 adds Make as a durable state-machine orchestrator around the contracts already defined in WP06–WP08.

```text
Secure Make ingestion webhook
→ Supabase workflow idempotency claim
→ persisted draft story request

Scheduled sequential Make worker
→ OpenAI strict story generation
→ repository business-rule validation
→ Supabase story/scenes/validation/fingerprint persistence
→ approved scene-asset gate
→ optional candidate image generation and review queue
→ render idempotency claim
→ deterministic WP08 JSON2Video mapping
→ immediate project-ID persistence
→ polling or callback finalization
→ Supabase MP4 storage
→ pending manual review
```

## Durable-state principle

Make execution bundles are transient. Supabase is the durable source of truth for story status, attempts, selected assets, provider IDs, outputs, approvals, and workflow errors. A scenario can be interrupted and safely resumed from the database state.

## Scenario separation

The architecture uses three scenarios rather than one long synchronous webhook:

- ingestion is fast and returns HTTP 202;
- the scheduled worker advances one durable state at a time;
- the render callback accelerates completion but is not required for correctness.

This separation limits webhook execution time, prevents a render wait from holding the initial request open, and provides a polling fallback.

## Provider boundaries

OpenAI and JSON2Video are invoked through Make HTTP v4 connections. Credentials are bound in Make and are not present in repository files. Supabase REST, RPC, and Storage endpoints are also accessed through a service-role connection.

The repository's Python renderer builder remains the canonical executable reference for WP08. Make reproduces its mapping through the binding templates; WP09 does not claim that Make executes Python directly.

## Asset approval boundary

Generated image candidates are not production-ready by default. They remain unselected and `validation_pending` until a separate review validates canonical identity, anatomy, outfit, relative scale, text absence, and scene suitability.

## Deployment boundary

The architecture is not active. Supabase is not yet applied, Make scenarios are not created, connections are not bound, and no live OpenAI or JSON2Video request has been made under WP09.

WP10 begins only after those prerequisites are fulfilled.
