#!/usr/bin/env bash
set -euo pipefail

# Moki & Luma – controlled Supabase contract deployment.
# This script never prints the database URL and requires an explicit confirmation
# token before changing a live database.

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODE="${1:-}"
CONFIRM_VALUE="APPLY_MOKI_LUMA_CONTRACT"

usage() {
  cat <<'EOF'
Usage:
  SUPABASE_DB_URL='postgresql://...' \
  CONFIRM_SUPABASE_APPLY='APPLY_MOKI_LUMA_CONTRACT' \
  ./scripts/apply_supabase_contract.sh --full

Modes:
  --full           Apply base schema, canonical seed, WP09 runtime bindings,
                   then run both rollback-only verification scripts. Refuses to
                   run when public.stories already exists.
  --bindings-only  Apply or replace only the WP09 runtime binding functions,
                   then run both rollback-only verification scripts. Requires
                   the WP07 base schema and three canonical asset rows.
  --verify-only    Run both rollback-only verification scripts without applying
                   schema changes. Requires the base schema and WP09 functions.
  --check          Check local files, psql availability, database connectivity,
                   and current deployment state without modifying the database.
EOF
}

fail() {
  printf 'ERROR: %s\n' "$1" >&2
  exit 1
}

require_file() {
  [[ -f "$REPO_ROOT/$1" ]] || fail "Missing required file: $1"
}

for required in \
  sql/schema.sql \
  sql/seed_canonical_assets.sql \
  sql/wp09_runtime_bindings.sql \
  sql/verify_wp07.sql \
  sql/verify_wp09_runtime_bindings.sql; do
  require_file "$required"
done

case "$MODE" in
  --full|--bindings-only|--verify-only|--check) ;;
  *) usage; exit 2 ;;
esac

command -v psql >/dev/null 2>&1 || fail "psql is required but was not found."
[[ -n "${SUPABASE_DB_URL:-}" ]] || fail "SUPABASE_DB_URL is required."

psql_safe() {
  psql "$SUPABASE_DB_URL" -X -v ON_ERROR_STOP=1 "$@"
}

printf 'Checking database connectivity...\n'
psql_safe -Atqc "select 'connected';" | grep -qx 'connected' \
  || fail "Database connectivity check failed."

stories_exists="$(psql_safe -Atqc "select case when to_regclass('public.stories') is null then 'false' else 'true' end;")"
seed_count="0"
bindings_count="0"

if [[ "$stories_exists" == "true" ]]; then
  seed_count="$(psql_safe -Atqc "select count(*) from public.assets where canonical_reference_id in ('ref_moki_standard_v2','ref_luma_standard_v2','ref_couple_scale_v2');")"
  bindings_count="$(psql_safe -Atqc "select count(*) from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and p.proname in ('persist_generated_story_bundle','finalize_render_output_bundle');")"
fi

printf 'Base schema present: %s\n' "$stories_exists"
printf 'Canonical reference rows present: %s/3\n' "$seed_count"
printf 'WP09 runtime functions present: %s/2\n' "$bindings_count"

if [[ "$MODE" == "--check" ]]; then
  printf 'CHECK COMPLETE: no database changes were made.\n'
  exit 0
fi

[[ "${CONFIRM_SUPABASE_APPLY:-}" == "$CONFIRM_VALUE" ]] \
  || fail "Set CONFIRM_SUPABASE_APPLY=$CONFIRM_VALUE before database changes or verification."

run_verification() {
  printf 'Running WP07 rollback-only verification...\n'
  psql_safe -f "$REPO_ROOT/sql/verify_wp07.sql"
  printf 'Running WP09 rollback-only runtime-binding verification...\n'
  psql_safe -f "$REPO_ROOT/sql/verify_wp09_runtime_bindings.sql"
}

case "$MODE" in
  --full)
    [[ "$stories_exists" == "false" ]] \
      || fail "public.stories already exists. Refusing a full one-time schema application. Use --bindings-only or --verify-only after reviewing the existing deployment."

    printf 'Applying WP07 schema...\n'
    psql_safe -f "$REPO_ROOT/sql/schema.sql"
    printf 'Seeding canonical asset registry...\n'
    psql_safe -f "$REPO_ROOT/sql/seed_canonical_assets.sql"
    printf 'Applying WP09 atomic runtime bindings...\n'
    psql_safe -f "$REPO_ROOT/sql/wp09_runtime_bindings.sql"
    run_verification
    ;;

  --bindings-only)
    [[ "$stories_exists" == "true" ]] \
      || fail "WP07 base schema is missing. Use --full for a new project."
    [[ "$seed_count" == "3" ]] \
      || fail "Expected all three canonical asset registry rows before applying runtime bindings."

    printf 'Applying WP09 atomic runtime bindings...\n'
    psql_safe -f "$REPO_ROOT/sql/wp09_runtime_bindings.sql"
    run_verification
    ;;

  --verify-only)
    [[ "$stories_exists" == "true" ]] || fail "WP07 base schema is missing."
    [[ "$seed_count" == "3" ]] || fail "Canonical asset registry is incomplete."
    [[ "$bindings_count" == "2" ]] || fail "WP09 runtime functions are incomplete."
    run_verification
    ;;
esac

printf 'SUCCESS: requested Supabase contract operation completed.\n'
printf 'No Make scenario, provider request, render, or publishing action was performed.\n'
