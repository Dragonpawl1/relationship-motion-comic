# Moki & Luma – Planar Motion v4

## Release scope

The first private-review release supports exactly one deterministic choreography:

1. Moki walks through the apartment entrance.
2. Luma waits, taps a foot, waves, and moves the tail.
3. Moki and Luma approach and settle into a held hug.

The launch render is 12 seconds (three scenes of four seconds). The platform-wide duration guard accepts 5–20 seconds so later approved motion packs can vary inside that range. Unsupported archetypes fail closed; clips are never silently reused for a mismatched story.

Sora is not part of this architecture. Make is the orchestrator, Supabase stores state and enforces contracts, and JSON2Video composes the background, planar character motion, approved bubbles, music, and Foley.

## Fixed rules

- Character IDs, canonical references, relative scale, outfits, anatomy, and one correct tail per character remain frozen.
- Bubble shape assets and Nunito typography remain `comic_black_white_v1`.
- Every scene requires one background at z-index 0 and one muted, looped planar motion clip at z-index 5.
- The v4 launch maps exact clips to exact scene numbers. A wrong but otherwise approved clip fails the production contract.
- Music and at least one Foley event per scene are mandatory. Launch requires walking, waiting foot tap, clothing rustle, and hug fabric.
- Foley is accepted only after three ordered QA passes with semantic match, realism, timing, clean signal, and mix compatibility all true.
- The final human review requires all ten visual, audio, technical, and privacy checks.
- Approval schedules TikTok as `SELF_ONLY` and YouTube Shorts as `private`; change requests and rejection schedule nothing.
- Any change to the fixed character or bubble rules requires explicit user approval.

## Daily flow

At 12:00 Europe/Berlin, Make calls the idempotent daily seed and then processes the oldest open story. The date-based idempotency key prevents duplicate stories if Make retries. A successful render waits for human review. Approval creates private upload jobs for 18:30 Europe/Berlin.

The initial 18:30 slot is a controlled default, not a permanent claim about audience behavior. It should only change after enough account-specific performance data exists and after explicit user approval.

## Atomic rollout order

1. Upload corrected motion and audio bytes.
2. Verify remote MIME type, size, duration, dimensions, and SHA-256 against the release manifest.
3. Register approved assets and three QA rows per required motion/Foley asset.
4. Apply the v4 SQL migrations.
5. Deploy `build-render-payload`, `apply-production-v4`, and `review-portal`.
6. Update the Make worker blueprint and run one manual private end-to-end render.
7. Verify background, motion continuity, character identity, bubble styling, Foley sync, music, duration, and private visibility three times.
8. Activate only the daily worker and private publisher; keep public publishing disabled.

If any step fails, the worker remains inactive and the current private production configuration remains unchanged.

## Release gate

`config/planar-v4-release-manifest.json` is the source of truth for deployable asset bytes. `release_ready` must remain false until every required asset exists remotely and its exact hash has been verified. The current remaining external dependency is the CC0 soft-footsteps file plus re-upload of corrected local motion/audio bytes.
