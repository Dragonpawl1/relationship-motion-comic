-- Moki & Luma – WP07 Supabase Data Model
-- Status: completed_schema_not_applied
-- Version: 1.0
-- Last updated: 2026-07-13
-- Target: Supabase PostgreSQL
--
-- This file is the canonical WP07 relational schema.
-- Apply it once to the target Supabase project before WP09 runtime deployment.
-- Public publishing remains blocked. No public-publishing state exists in this schema.

begin;

create extension if not exists pgcrypto with schema extensions;

set search_path = public, extensions;

-- -----------------------------------------------------------------------------
-- 1. Enumerated workflow types
-- -----------------------------------------------------------------------------

create type public.story_workflow_status as enum (
  'draft_request',
  'generating',
  'validation_failed',
  'generated',
  'persisted',
  'asset_resolution_pending',
  'assets_ready',
  'render_pending',
  'rendering',
  'render_failed',
  'rendered',
  'quality_check_failed',
  'pending_review',
  'changes_required',
  'approved_private_test',
  'private_test_published',
  'rejected',
  'archived'
);

create type public.generation_run_kind as enum (
  'initial_generation',
  'structured_repair',
  'full_regeneration'
);

create type public.generation_run_status as enum (
  'queued',
  'running',
  'succeeded',
  'validation_failed',
  'failed',
  'cancelled'
);

create type public.validation_layer as enum (
  'json_syntax',
  'story_schema',
  'scene_schema',
  'semantic_cross_field',
  'canonical_reference',
  'dialogue',
  'visual_producibility',
  'novelty'
);

create type public.validation_result_status as enum (
  'pending',
  'passed',
  'failed',
  'warning'
);

create type public.asset_type as enum (
  'canonical_character',
  'canonical_couple',
  'scene_image',
  'background_audio',
  'render_video',
  'overlay_template'
);

create type public.asset_status as enum (
  'registered',
  'generation_pending',
  'generating',
  'uploaded',
  'validation_pending',
  'validation_failed',
  'approved',
  'rejected',
  'archived'
);

create type public.asset_source as enum (
  'canonical_upload',
  'manual_upload',
  'generated',
  'reused',
  'renderer_output'
);

create type public.scene_asset_role as enum (
  'primary_scene_image',
  'fallback_scene_image',
  'background_audio',
  'overlay'
);

create type public.render_job_status as enum (
  'queued',
  'submitted',
  'rendering',
  'succeeded',
  'failed',
  'cancelled',
  'timed_out'
);

create type public.render_output_status as enum (
  'registered',
  'available',
  'qa_pending',
  'qa_failed',
  'qa_passed',
  'selected',
  'archived'
);

create type public.approval_status as enum (
  'pending_review',
  'approved_private_test',
  'changes_required',
  'rejected'
);

create type public.platform_id as enum (
  'tiktok',
  'instagram_reels',
  'youtube_shorts'
);

create type public.publish_visibility as enum (
  'private',
  'unlisted',
  'manual_review_without_publishing'
);

create type public.publish_job_status as enum (
  'queued',
  'blocked',
  'submitted',
  'publishing',
  'succeeded',
  'failed',
  'cancelled'
);

create type public.platform_post_status as enum (
  'processing',
  'live_private',
  'live_unlisted',
  'failed',
  'deleted'
);

create type public.idempotency_scope as enum (
  'workflow',
  'story_generation',
  'asset_generation',
  'render',
  'publish'
);

create type public.idempotency_status as enum (
  'reserved',
  'in_progress',
  'succeeded',
  'failed',
  'expired'
);

create type public.workflow_stage as enum (
  'trigger',
  'story_request',
  'story_generation',
  'story_validation',
  'story_persistence',
  'asset_resolution',
  'asset_generation',
  'asset_validation',
  'render_payload',
  'render_submission',
  'render_polling',
  'render_quality_check',
  'manual_approval',
  'publishing',
  'platform_confirmation'
);

create type public.workflow_error_resolution as enum (
  'open',
  'retrying',
  'resolved',
  'ignored'
);

-- -----------------------------------------------------------------------------
-- 2. Shared trigger function
-- -----------------------------------------------------------------------------

create or replace function public.set_updated_at()
returns trigger
language plpgsql
security invoker
set search_path = public, extensions
as $$
begin
  new.updated_at := now();
  return new;
end;
$$;

-- -----------------------------------------------------------------------------
-- 3. Idempotency ledger
-- -----------------------------------------------------------------------------

create table public.idempotency_keys (
  idempotency_key text primary key,
  scope public.idempotency_scope not null,
  request_id uuid not null,
  request_hash text not null,
  status public.idempotency_status not null default 'reserved',
  resource_type text,
  resource_id text,
  response_snapshot jsonb,
  first_seen_at timestamptz not null default now(),
  last_seen_at timestamptz not null default now(),
  completed_at timestamptz,
  expires_at timestamptz,
  constraint idempotency_key_format_ck
    check (idempotency_key ~ '^[A-Za-z0-9:_\-\.]{12,200}$'),
  constraint idempotency_request_hash_ck
    check (length(request_hash) between 16 and 256),
  constraint idempotency_completed_time_ck
    check (completed_at is null or completed_at >= first_seen_at),
  constraint idempotency_expiry_time_ck
    check (expires_at is null or expires_at > first_seen_at),
  unique (scope, request_id)
);

create index idempotency_keys_status_idx
  on public.idempotency_keys (scope, status, last_seen_at);

create index idempotency_keys_resource_idx
  on public.idempotency_keys (resource_type, resource_id)
  where resource_id is not null;

create or replace function public.claim_idempotency_key(
  p_idempotency_key text,
  p_scope public.idempotency_scope,
  p_request_id uuid,
  p_request_hash text,
  p_expires_at timestamptz default null
)
returns table (
  is_new boolean,
  current_status public.idempotency_status,
  resource_type text,
  resource_id text
)
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_record public.idempotency_keys%rowtype;
begin
  insert into public.idempotency_keys (
    idempotency_key,
    scope,
    request_id,
    request_hash,
    expires_at
  )
  values (
    p_idempotency_key,
    p_scope,
    p_request_id,
    p_request_hash,
    p_expires_at
  )
  on conflict (idempotency_key) do nothing
  returning * into v_record;

  if found then
    return query
      select true, v_record.status, v_record.resource_type, v_record.resource_id;
    return;
  end if;

  select *
    into v_record
    from public.idempotency_keys
   where idempotency_key = p_idempotency_key
   for update;

  if v_record.scope <> p_scope
     or v_record.request_id <> p_request_id
     or v_record.request_hash <> p_request_hash then
    raise exception using
      errcode = '23505',
      message = 'IDEMPOTENCY_KEY_PAYLOAD_MISMATCH';
  end if;

  update public.idempotency_keys
     set last_seen_at = now()
   where idempotency_key = p_idempotency_key;

  return query
    select false, v_record.status, v_record.resource_type, v_record.resource_id;
end;
$$;

create or replace function public.complete_idempotency_key(
  p_idempotency_key text,
  p_status public.idempotency_status,
  p_resource_type text,
  p_resource_id text,
  p_response_snapshot jsonb default null
)
returns void
language plpgsql
security definer
set search_path = public, extensions
as $$
begin
  if p_status not in ('succeeded', 'failed') then
    raise exception using
      errcode = '22023',
      message = 'IDEMPOTENCY_COMPLETION_STATUS_INVALID';
  end if;

  update public.idempotency_keys
     set status = p_status,
         resource_type = p_resource_type,
         resource_id = p_resource_id,
         response_snapshot = p_response_snapshot,
         completed_at = now(),
         last_seen_at = now()
   where idempotency_key = p_idempotency_key;

  if not found then
    raise exception using
      errcode = 'P0002',
      message = 'IDEMPOTENCY_KEY_NOT_FOUND';
  end if;
end;
$$;

-- -----------------------------------------------------------------------------
-- 4. Story state machine
-- -----------------------------------------------------------------------------

create table public.story_status_transitions (
  from_status public.story_workflow_status not null,
  to_status public.story_workflow_status not null,
  primary key (from_status, to_status),
  constraint story_transition_self_ck check (from_status <> to_status)
);

insert into public.story_status_transitions (from_status, to_status) values
  ('draft_request', 'generating'),
  ('draft_request', 'archived'),
  ('generating', 'validation_failed'),
  ('generating', 'generated'),
  ('generating', 'archived'),
  ('validation_failed', 'generating'),
  ('validation_failed', 'archived'),
  ('generated', 'validation_failed'),
  ('generated', 'persisted'),
  ('generated', 'archived'),
  ('persisted', 'asset_resolution_pending'),
  ('persisted', 'archived'),
  ('asset_resolution_pending', 'assets_ready'),
  ('asset_resolution_pending', 'validation_failed'),
  ('asset_resolution_pending', 'archived'),
  ('assets_ready', 'render_pending'),
  ('assets_ready', 'archived'),
  ('render_pending', 'rendering'),
  ('render_pending', 'render_failed'),
  ('render_pending', 'archived'),
  ('rendering', 'rendered'),
  ('rendering', 'render_failed'),
  ('rendering', 'archived'),
  ('render_failed', 'render_pending'),
  ('render_failed', 'changes_required'),
  ('render_failed', 'archived'),
  ('rendered', 'pending_review'),
  ('rendered', 'quality_check_failed'),
  ('rendered', 'archived'),
  ('quality_check_failed', 'render_pending'),
  ('quality_check_failed', 'changes_required'),
  ('quality_check_failed', 'rejected'),
  ('quality_check_failed', 'archived'),
  ('pending_review', 'approved_private_test'),
  ('pending_review', 'changes_required'),
  ('pending_review', 'rejected'),
  ('pending_review', 'archived'),
  ('changes_required', 'generating'),
  ('changes_required', 'asset_resolution_pending'),
  ('changes_required', 'render_pending'),
  ('changes_required', 'rejected'),
  ('changes_required', 'archived'),
  ('approved_private_test', 'private_test_published'),
  ('approved_private_test', 'changes_required'),
  ('approved_private_test', 'rejected'),
  ('approved_private_test', 'archived'),
  ('private_test_published', 'archived'),
  ('rejected', 'archived');

-- -----------------------------------------------------------------------------
-- 5. Stories and scenes
-- -----------------------------------------------------------------------------

create table public.stories (
  story_id text primary key,
  request_id uuid not null unique,
  idempotency_key text not null unique
    references public.idempotency_keys (idempotency_key),
  status public.story_workflow_status not null default 'draft_request',

  schema_version text not null default '1.0',
  scene_schema_version text not null default '1.0',
  prompt_version text not null default '1.0',
  story_engine_config_version text not null default '1.1',
  channel_config_version text not null default '2.5',
  make_scenario_version text,

  language text not null default 'en',
  title text,
  logline text,
  primary_category text,
  secondary_tags text[] not null default '{}',
  archetype_id text,
  conflict_level text,
  conflict_type text,
  resolution_type text,
  ending_tone text,
  duration_seconds smallint,
  scene_count smallint,
  positive_ending boolean not null default true,
  temporary_long_distance boolean not null default false,
  adult_established_couple_context boolean not null default true,

  style_id text not null default 'plain_chubby_comic_v2',
  character_ids text[] not null default array['cat_moki_01', 'fox_luma_01'],
  canonical_reference_ids text[] not null default array[
    'ref_moki_standard_v2',
    'ref_luma_standard_v2',
    'ref_couple_scale_v2'
  ],
  character_freeze text not null default 'active',

  story_payload jsonb,
  validation_summary jsonb not null default '{}'::jsonb,
  novelty_summary jsonb not null default '{}'::jsonb,
  last_error_code text,

  generated_at timestamptz,
  persisted_at timestamptz,
  archived_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),

  constraint stories_story_id_ck
    check (story_id ~ '^story_[a-z0-9][a-z0-9_]{5,95}$'),
  constraint stories_language_ck check (language = 'en'),
  constraint stories_primary_category_ck
    check (primary_category is null or primary_category in (
      'sweet_everyday',
      'cheeky_romantic',
      'light_misunderstanding'
    )),
  constraint stories_conflict_level_ck
    check (conflict_level is null or conflict_level in ('none', 'very_light', 'light')),
  constraint stories_duration_ck
    check (duration_seconds is null or duration_seconds between 22 and 32),
  constraint stories_scene_count_ck
    check (scene_count is null or scene_count between 3 and 5),
  constraint stories_positive_ending_ck check (positive_ending),
  constraint stories_adult_couple_ck check (adult_established_couple_context),
  constraint stories_style_ck check (style_id = 'plain_chubby_comic_v2'),
  constraint stories_character_ids_ck
    check (character_ids = array['cat_moki_01', 'fox_luma_01']::text[]),
  constraint stories_reference_ids_ck
    check (canonical_reference_ids = array[
      'ref_moki_standard_v2',
      'ref_luma_standard_v2',
      'ref_couple_scale_v2'
    ]::text[]),
  constraint stories_character_freeze_ck check (character_freeze = 'active'),
  constraint stories_long_distance_ck check (
    (temporary_long_distance and 'temporary_long_distance' = any(secondary_tags))
    or
    (not temporary_long_distance and not ('temporary_long_distance' = any(secondary_tags)))
  ),
  constraint stories_generated_fields_ck check (
    status in ('draft_request', 'generating', 'validation_failed')
    or (
      title is not null
      and logline is not null
      and primary_category is not null
      and archetype_id is not null
      and conflict_level is not null
      and conflict_type is not null
      and resolution_type is not null
      and ending_tone is not null
      and duration_seconds is not null
      and scene_count is not null
      and story_payload is not null
    )
  )
);

create index stories_status_idx
  on public.stories (status, updated_at);

create index stories_category_archetype_idx
  on public.stories (primary_category, archetype_id, created_at desc);

create index stories_created_at_idx
  on public.stories (created_at desc);

create index stories_secondary_tags_gin_idx
  on public.stories using gin (secondary_tags);

create index stories_payload_gin_idx
  on public.stories using gin (story_payload jsonb_path_ops)
  where story_payload is not null;

create table public.scenes (
  scene_record_id uuid primary key default gen_random_uuid(),
  story_id text not null
    references public.stories (story_id) on delete cascade,
  scene_id text not null,
  scene_number smallint not null,
  scene_function text not null,
  duration_seconds smallint not null,
  location_id text not null,
  time_of_day text not null,
  emotional_beat text not null,
  character_plan jsonb not null,
  dialogue jsonb not null default '[]'::jsonb,
  image_brief jsonb not null,
  prop_ids text[] not null default '{}',
  motion jsonb not null,
  transition_out text not null,
  canonical_reference_ids text[] not null default array[
    'ref_moki_standard_v2',
    'ref_luma_standard_v2',
    'ref_couple_scale_v2'
  ],
  quality_requirements jsonb not null,
  scene_payload jsonb not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),

  constraint scenes_scene_id_ck check (scene_id ~ '^scene_[1-5]$'),
  constraint scenes_scene_number_ck check (scene_number between 1 and 5),
  constraint scenes_function_ck check (scene_function in (
    'setup', 'development', 'turn', 'reaction', 'resolution'
  )),
  constraint scenes_duration_ck check (duration_seconds between 3 and 10),
  constraint scenes_time_of_day_ck check (time_of_day in (
    'morning', 'day', 'evening', 'night', 'unspecified'
  )),
  constraint scenes_dialogue_json_ck check (jsonb_typeof(dialogue) = 'array'),
  constraint scenes_character_plan_json_ck check (jsonb_typeof(character_plan) = 'array'),
  constraint scenes_image_brief_json_ck check (jsonb_typeof(image_brief) = 'object'),
  constraint scenes_motion_json_ck check (jsonb_typeof(motion) = 'object'),
  constraint scenes_quality_json_ck check (jsonb_typeof(quality_requirements) = 'object'),
  constraint scenes_props_ck check (cardinality(prop_ids) between 0 and 3),
  constraint scenes_transition_ck check (transition_out in ('cut', 'crossfade', 'fade')),
  constraint scenes_reference_ids_ck check (canonical_reference_ids = array[
    'ref_moki_standard_v2',
    'ref_luma_standard_v2',
    'ref_couple_scale_v2'
  ]::text[]),
  unique (story_id, scene_number),
  unique (story_id, scene_id)
);

create index scenes_story_order_idx
  on public.scenes (story_id, scene_number);

create index scenes_location_idx
  on public.scenes (location_id);

create index scenes_character_plan_gin_idx
  on public.scenes using gin (character_plan jsonb_path_ops);

create index scenes_dialogue_gin_idx
  on public.scenes using gin (dialogue jsonb_path_ops);

create or replace function public.assert_story_persistence_ready(p_story_id text)
returns void
language plpgsql
security invoker
set search_path = public, extensions
as $$
declare
  v_story public.stories%rowtype;
  v_scene_count integer;
  v_duration_total integer;
  v_scene_numbers smallint[];
  v_scene_ids text[];
  v_final_function text;
  v_expected_numbers smallint[];
  v_expected_ids text[];
begin
  select *
    into v_story
    from public.stories
   where story_id = p_story_id
   for update;

  if not found then
    raise exception using
      errcode = 'P0002',
      message = 'STORY_NOT_FOUND';
  end if;

  if v_story.story_payload is null then
    raise exception using
      errcode = '23514',
      message = 'STORY_PAYLOAD_MISSING';
  end if;

  select
    count(*)::integer,
    coalesce(sum(duration_seconds), 0)::integer,
    array_agg(scene_number order by scene_number),
    array_agg(scene_id order by scene_number),
    (array_agg(scene_function order by scene_number desc))[1]
  into
    v_scene_count,
    v_duration_total,
    v_scene_numbers,
    v_scene_ids,
    v_final_function
  from public.scenes
  where story_id = p_story_id;

  select array_agg(i::smallint order by i)
    into v_expected_numbers
    from generate_series(1, v_story.scene_count) as g(i);

  select array_agg(('scene_' || i)::text order by i)
    into v_expected_ids
    from generate_series(1, v_story.scene_count) as g(i);

  if v_scene_count <> v_story.scene_count then
    raise exception using
      errcode = '23514',
      message = 'SCENE_COUNT_MISMATCH';
  end if;

  if v_duration_total <> v_story.duration_seconds then
    raise exception using
      errcode = '23514',
      message = 'DURATION_TOTAL_MISMATCH';
  end if;

  if v_scene_numbers <> v_expected_numbers or v_scene_ids <> v_expected_ids then
    raise exception using
      errcode = '23514',
      message = 'SCENE_SEQUENCE_INVALID';
  end if;

  if v_final_function <> 'resolution' then
    raise exception using
      errcode = '23514',
      message = 'RESOLUTION_SCENE_MISSING';
  end if;
end;
$$;

create or replace function public.guard_story_status_transition()
returns trigger
language plpgsql
security invoker
set search_path = public, extensions
as $$
begin
  if new.status = old.status then
    return new;
  end if;

  if not exists (
    select 1
      from public.story_status_transitions
     where from_status = old.status
       and to_status = new.status
  ) then
    raise exception using
      errcode = '23514',
      message = 'STORY_STATUS_TRANSITION_INVALID',
      detail = old.status::text || ' -> ' || new.status::text;
  end if;

  if new.status = 'generated' and new.generated_at is null then
    new.generated_at := now();
  end if;

  if new.status = 'persisted' then
    perform public.assert_story_persistence_ready(new.story_id);
    new.persisted_at := coalesce(new.persisted_at, now());
  end if;

  if new.status = 'archived' then
    new.archived_at := coalesce(new.archived_at, now());
  end if;

  return new;
end;
$$;

create trigger stories_set_updated_at
before update on public.stories
for each row execute function public.set_updated_at();

create trigger stories_guard_status_transition
before update of status on public.stories
for each row execute function public.guard_story_status_transition();

create trigger scenes_set_updated_at
before update on public.scenes
for each row execute function public.set_updated_at();

-- -----------------------------------------------------------------------------
-- 6. Generation and validation records
-- -----------------------------------------------------------------------------

create table public.generation_runs (
  generation_run_id uuid primary key default gen_random_uuid(),
  story_id text not null
    references public.stories (story_id) on delete cascade,
  request_id uuid not null,
  idempotency_key text not null unique
    references public.idempotency_keys (idempotency_key),
  attempt_number smallint not null,
  run_kind public.generation_run_kind not null,
  status public.generation_run_status not null default 'queued',
  provider text not null default 'openai',
  model text not null,
  schema_version text not null default '1.0',
  prompt_version text not null default '1.0',
  engine_config_version text not null default '1.1',
  novelty_seed text,
  request_payload jsonb not null,
  raw_response jsonb,
  parsed_response jsonb,
  input_tokens integer,
  output_tokens integer,
  estimated_cost numeric(12, 6),
  provider_request_id text,
  error_code text,
  sanitized_error_message text,
  started_at timestamptz,
  finished_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),

  constraint generation_runs_attempt_ck check (attempt_number between 1 and 3),
  constraint generation_runs_tokens_ck check (
    (input_tokens is null or input_tokens >= 0)
    and (output_tokens is null or output_tokens >= 0)
  ),
  constraint generation_runs_cost_ck check (estimated_cost is null or estimated_cost >= 0),
  constraint generation_runs_time_ck check (finished_at is null or finished_at >= coalesce(started_at, created_at)),
  unique (story_id, attempt_number)
);

create index generation_runs_story_status_idx
  on public.generation_runs (story_id, status, attempt_number);

create index generation_runs_provider_request_idx
  on public.generation_runs (provider, provider_request_id)
  where provider_request_id is not null;

create trigger generation_runs_set_updated_at
before update on public.generation_runs
for each row execute function public.set_updated_at();

create table public.validation_results (
  validation_result_id uuid primary key default gen_random_uuid(),
  generation_run_id uuid not null
    references public.generation_runs (generation_run_id) on delete cascade,
  story_id text not null
    references public.stories (story_id) on delete cascade,
  layer public.validation_layer not null,
  status public.validation_result_status not null,
  error_codes text[] not null default '{}',
  errors jsonb not null default '[]'::jsonb,
  warnings jsonb not null default '[]'::jsonb,
  validator_version text not null default '1.0',
  validated_at timestamptz not null default now(),

  constraint validation_results_errors_json_ck check (jsonb_typeof(errors) = 'array'),
  constraint validation_results_warnings_json_ck check (jsonb_typeof(warnings) = 'array'),
  constraint validation_results_passed_ck check (
    status <> 'passed' or cardinality(error_codes) = 0
  ),
  unique (generation_run_id, layer)
);

create index validation_results_story_idx
  on public.validation_results (story_id, status, layer);

create table public.story_fingerprints (
  story_id text primary key
    references public.stories (story_id) on delete cascade,
  fingerprint_version text not null default '1.0',
  normalized_title text not null,
  logline_hash text not null,
  structure_hash text not null,
  dialogue_hash text not null,
  composite_fingerprint text not null,
  archetype_id text not null,
  resolution_type text not null,
  created_at timestamptz not null default now(),

  constraint story_fingerprints_hash_ck check (
    logline_hash ~ '^[a-f0-9]{64}$'
    and structure_hash ~ '^[a-f0-9]{64}$'
    and dialogue_hash ~ '^[a-f0-9]{64}$'
    and composite_fingerprint ~ '^[a-f0-9]{64}$'
  ),
  unique (composite_fingerprint)
);

create index story_fingerprints_title_idx
  on public.story_fingerprints (normalized_title);

create index story_fingerprints_archetype_idx
  on public.story_fingerprints (archetype_id, resolution_type, created_at desc);

-- -----------------------------------------------------------------------------
-- 7. Asset registry and scene-asset resolution
-- -----------------------------------------------------------------------------

create table public.assets (
  asset_id uuid primary key default gen_random_uuid(),
  asset_key text not null unique,
  asset_type public.asset_type not null,
  status public.asset_status not null default 'registered',
  source public.asset_source not null,
  canonical_reference_id text unique,
  story_id text references public.stories (story_id) on delete set null,
  scene_record_id uuid references public.scenes (scene_record_id) on delete set null,

  storage_bucket text,
  storage_path text,
  public_url text,
  mime_type text,
  sha256 text,
  byte_size bigint,
  width_px integer,
  height_px integer,
  duration_seconds numeric(8, 3),

  character_ids text[] not null default '{}',
  canonical_reference_ids text[] not null default '{}',
  metadata jsonb not null default '{}'::jsonb,
  immutable_storage_identity boolean not null default true,

  approved_at timestamptz,
  archived_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),

  constraint assets_key_ck check (asset_key ~ '^[A-Za-z0-9:_\-\.]{3,160}$'),
  constraint assets_storage_pair_ck check (
    (storage_bucket is null and storage_path is null)
    or
    (storage_bucket is not null and storage_path is not null)
  ),
  constraint assets_storage_bucket_ck check (
    storage_bucket is null or storage_bucket in (
      'assets-public', 'audio-public', 'renders-public'
    )
  ),
  constraint assets_storage_path_ck check (
    storage_path is null or (
      storage_path <> ''
      and left(storage_path, 1) <> '/'
      and position('..' in storage_path) = 0
    )
  ),
  constraint assets_storage_type_ck check (
    storage_bucket is null
    or (asset_type in ('canonical_character', 'canonical_couple', 'scene_image', 'overlay_template') and storage_bucket = 'assets-public')
    or (asset_type = 'background_audio' and storage_bucket = 'audio-public')
    or (asset_type = 'render_video' and storage_bucket = 'renders-public')
  ),
  constraint assets_sha256_ck check (sha256 is null or sha256 ~ '^[a-f0-9]{64}$'),
  constraint assets_byte_size_ck check (byte_size is null or byte_size > 0),
  constraint assets_dimensions_ck check (
    (width_px is null and height_px is null)
    or (width_px > 0 and height_px > 0)
  ),
  constraint assets_duration_ck check (duration_seconds is null or duration_seconds > 0),
  constraint assets_approved_ck check (
    status <> 'approved'
    or (
      storage_bucket is not null
      and storage_path is not null
      and sha256 is not null
      and approved_at is not null
    )
  ),
  unique (storage_bucket, storage_path)
);

create index assets_type_status_idx
  on public.assets (asset_type, status, created_at desc);

create index assets_story_scene_idx
  on public.assets (story_id, scene_record_id, status);

create index assets_character_ids_gin_idx
  on public.assets using gin (character_ids);

create index assets_canonical_refs_gin_idx
  on public.assets using gin (canonical_reference_ids);

create or replace function public.guard_immutable_asset_identity()
returns trigger
language plpgsql
security invoker
set search_path = public, extensions
as $$
begin
  if tg_op = 'DELETE' then
    if old.immutable_storage_identity and old.status in ('approved', 'archived') then
      raise exception using
        errcode = '23514',
        message = 'APPROVED_ASSET_DELETE_FORBIDDEN';
    end if;
    return old;
  end if;

  if old.immutable_storage_identity and old.status in ('approved', 'archived') then
    if new.asset_key is distinct from old.asset_key
       or new.asset_type is distinct from old.asset_type
       or new.canonical_reference_id is distinct from old.canonical_reference_id
       or new.storage_bucket is distinct from old.storage_bucket
       or new.storage_path is distinct from old.storage_path
       or new.sha256 is distinct from old.sha256 then
      raise exception using
        errcode = '23514',
        message = 'APPROVED_ASSET_STORAGE_IDENTITY_IMMUTABLE';
    end if;
  end if;

  if new.status = 'approved' and new.approved_at is null then
    new.approved_at := now();
  end if;

  if new.status = 'archived' and new.archived_at is null then
    new.archived_at := now();
  end if;

  return new;
end;
$$;

create trigger assets_set_updated_at
before update on public.assets
for each row execute function public.set_updated_at();

create trigger assets_guard_immutable_identity
before update or delete on public.assets
for each row execute function public.guard_immutable_asset_identity();

create table public.scene_assets (
  scene_asset_id uuid primary key default gen_random_uuid(),
  scene_record_id uuid not null
    references public.scenes (scene_record_id) on delete cascade,
  asset_id uuid not null
    references public.assets (asset_id) on delete restrict,
  role public.scene_asset_role not null,
  source public.asset_source not null,
  validation_status public.validation_result_status not null default 'pending',
  is_selected boolean not null default false,
  match_score numeric(5, 4),
  match_metadata jsonb not null default '{}'::jsonb,
  selected_at timestamptz,
  created_at timestamptz not null default now(),

  constraint scene_assets_score_ck check (match_score is null or match_score between 0 and 1),
  constraint scene_assets_selected_ck check (
    not is_selected
    or (validation_status = 'passed' and selected_at is not null)
  ),
  unique (scene_record_id, asset_id, role)
);

create unique index scene_assets_one_selected_primary_idx
  on public.scene_assets (scene_record_id)
  where role = 'primary_scene_image'
    and is_selected
    and validation_status = 'passed';

create index scene_assets_resolution_idx
  on public.scene_assets (scene_record_id, role, validation_status, is_selected);

-- -----------------------------------------------------------------------------
-- 8. Rendering
-- -----------------------------------------------------------------------------

create table public.render_jobs (
  render_job_id uuid primary key default gen_random_uuid(),
  story_id text not null
    references public.stories (story_id) on delete cascade,
  idempotency_key text not null unique
    references public.idempotency_keys (idempotency_key),
  provider text not null default 'json2video',
  render_revision integer not null default 1,
  template_version text not null,
  status public.render_job_status not null default 'queued',
  request_payload jsonb not null,
  external_job_id text,
  poll_count integer not null default 0,
  last_provider_status text,
  error_code text,
  sanitized_error_message text,
  submitted_at timestamptz,
  started_at timestamptz,
  completed_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),

  constraint render_jobs_revision_ck check (render_revision >= 1),
  constraint render_jobs_poll_count_ck check (poll_count >= 0),
  constraint render_jobs_time_ck check (completed_at is null or completed_at >= created_at)
);

create unique index render_jobs_one_active_revision_idx
  on public.render_jobs (story_id, render_revision, template_version)
  where status in ('queued', 'submitted', 'rendering', 'succeeded');

create index render_jobs_status_idx
  on public.render_jobs (status, created_at);

create index render_jobs_external_job_idx
  on public.render_jobs (provider, external_job_id)
  where external_job_id is not null;

create trigger render_jobs_set_updated_at
before update on public.render_jobs
for each row execute function public.set_updated_at();

create table public.render_outputs (
  render_output_id uuid primary key default gen_random_uuid(),
  render_job_id uuid not null
    references public.render_jobs (render_job_id) on delete cascade,
  story_id text not null
    references public.stories (story_id) on delete cascade,
  asset_id uuid not null unique
    references public.assets (asset_id) on delete restrict,
  output_revision integer not null default 1,
  status public.render_output_status not null default 'registered',
  width_px integer,
  height_px integer,
  duration_seconds numeric(8, 3),
  qa_summary jsonb not null default '{}'::jsonb,
  is_selected boolean not null default false,
  selected_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),

  constraint render_outputs_revision_ck check (output_revision >= 1),
  constraint render_outputs_selected_ck check (
    not is_selected
    or (status in ('qa_passed', 'selected') and selected_at is not null)
  ),
  constraint render_outputs_qa_dimensions_ck check (
    status not in ('qa_passed', 'selected')
    or (
      width_px = 1080
      and height_px = 1920
      and duration_seconds between 22 and 32
    )
  )
);

create unique index render_outputs_one_selected_per_job_idx
  on public.render_outputs (render_job_id)
  where is_selected;

create index render_outputs_story_status_idx
  on public.render_outputs (story_id, status, created_at desc);

create trigger render_outputs_set_updated_at
before update on public.render_outputs
for each row execute function public.set_updated_at();

-- -----------------------------------------------------------------------------
-- 9. Manual approval
-- -----------------------------------------------------------------------------

create table public.approval_decisions (
  approval_decision_id uuid primary key default gen_random_uuid(),
  story_id text not null
    references public.stories (story_id) on delete cascade,
  render_output_id uuid not null
    references public.render_outputs (render_output_id) on delete cascade,
  decision public.approval_status not null,
  reviewer_user_id uuid references auth.users (id) on delete set null,
  reviewer_notes text,
  requested_changes jsonb not null default '[]'::jsonb,
  decided_at timestamptz,
  created_at timestamptz not null default now(),

  constraint approval_requested_changes_ck check (jsonb_typeof(requested_changes) = 'array'),
  constraint approval_reviewer_ck check (
    decision = 'pending_review'
    or reviewer_user_id is not null
  ),
  constraint approval_decided_at_ck check (
    (decision = 'pending_review' and decided_at is null)
    or (decision <> 'pending_review' and decided_at is not null)
  )
);

create unique index approval_one_pending_per_output_idx
  on public.approval_decisions (render_output_id)
  where decision = 'pending_review';

create unique index approval_one_private_approval_per_output_idx
  on public.approval_decisions (render_output_id)
  where decision = 'approved_private_test';

create index approval_story_created_idx
  on public.approval_decisions (story_id, created_at desc);

create or replace function public.guard_approval_decision()
returns trigger
language plpgsql
security invoker
set search_path = public, extensions
as $$
declare
  v_output public.render_outputs%rowtype;
begin
  select *
    into v_output
    from public.render_outputs
   where render_output_id = new.render_output_id;

  if not found then
    raise exception using
      errcode = '23503',
      message = 'RENDER_OUTPUT_NOT_FOUND';
  end if;

  if v_output.story_id <> new.story_id then
    raise exception using
      errcode = '23514',
      message = 'APPROVAL_STORY_RENDER_MISMATCH';
  end if;

  if new.decision = 'approved_private_test'
     and v_output.status not in ('qa_passed', 'selected') then
    raise exception using
      errcode = '23514',
      message = 'RENDER_OUTPUT_NOT_QA_APPROVED';
  end if;

  return new;
end;
$$;

create trigger approval_guard_decision
before insert on public.approval_decisions
for each row execute function public.guard_approval_decision();

create or replace view public.current_approval_decisions
with (security_invoker = true)
as
select distinct on (render_output_id)
  approval_decision_id,
  story_id,
  render_output_id,
  decision,
  reviewer_user_id,
  reviewer_notes,
  requested_changes,
  decided_at,
  created_at
from public.approval_decisions
order by render_output_id, created_at desc, approval_decision_id desc;

-- -----------------------------------------------------------------------------
-- 10. Publishing and platform confirmation
-- -----------------------------------------------------------------------------

create table public.publish_jobs (
  publish_job_id uuid primary key default gen_random_uuid(),
  story_id text not null
    references public.stories (story_id) on delete cascade,
  render_output_id uuid not null
    references public.render_outputs (render_output_id) on delete restrict,
  idempotency_key text not null unique
    references public.idempotency_keys (idempotency_key),
  platform public.platform_id not null,
  visibility public.publish_visibility not null,
  publish_revision integer not null default 1,
  status public.publish_job_status not null default 'queued',
  request_payload jsonb not null,
  external_request_id text,
  scheduled_for timestamptz,
  submitted_at timestamptz,
  completed_at timestamptz,
  error_code text,
  sanitized_error_message text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),

  constraint publish_jobs_revision_ck check (publish_revision >= 1),
  constraint publish_jobs_time_ck check (completed_at is null or completed_at >= created_at)
);

create unique index publish_jobs_one_active_revision_idx
  on public.publish_jobs (render_output_id, platform, publish_revision)
  where status in ('queued', 'submitted', 'publishing', 'succeeded');

create index publish_jobs_status_idx
  on public.publish_jobs (status, platform, created_at);

create or replace function public.guard_publish_job()
returns trigger
language plpgsql
security invoker
set search_path = public, extensions
as $$
declare
  v_output_story_id text;
begin
  select story_id
    into v_output_story_id
    from public.render_outputs
   where render_output_id = new.render_output_id;

  if v_output_story_id is null then
    raise exception using
      errcode = '23503',
      message = 'PUBLISH_RENDER_OUTPUT_NOT_FOUND';
  end if;

  if v_output_story_id <> new.story_id then
    raise exception using
      errcode = '23514',
      message = 'PUBLISH_STORY_RENDER_MISMATCH';
  end if;

  if new.status in ('submitted', 'publishing', 'succeeded')
     and not exists (
       select 1
         from public.approval_decisions
        where render_output_id = new.render_output_id
          and decision = 'approved_private_test'
     ) then
    raise exception using
      errcode = '23514',
      message = 'PRIVATE_TEST_APPROVAL_REQUIRED';
  end if;

  return new;
end;
$$;

create trigger publish_jobs_guard
before insert or update on public.publish_jobs
for each row execute function public.guard_publish_job();

create trigger publish_jobs_set_updated_at
before update on public.publish_jobs
for each row execute function public.set_updated_at();

create table public.platform_posts (
  platform_post_id uuid primary key default gen_random_uuid(),
  publish_job_id uuid not null unique
    references public.publish_jobs (publish_job_id) on delete restrict,
  story_id text not null
    references public.stories (story_id) on delete cascade,
  platform public.platform_id not null,
  visibility public.publish_visibility not null,
  external_post_id text not null,
  status public.platform_post_status not null,
  permalink text,
  provider_response jsonb not null default '{}'::jsonb,
  published_at timestamptz,
  confirmed_at timestamptz not null default now(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),

  constraint platform_posts_external_id_ck check (length(external_post_id) between 1 and 255),
  constraint platform_posts_published_time_ck check (
    published_at is null or published_at <= confirmed_at
  ),
  unique (platform, external_post_id)
);

create index platform_posts_story_idx
  on public.platform_posts (story_id, platform, created_at desc);

create or replace function public.guard_platform_post()
returns trigger
language plpgsql
security invoker
set search_path = public, extensions
as $$
declare
  v_job public.publish_jobs%rowtype;
begin
  select *
    into v_job
    from public.publish_jobs
   where publish_job_id = new.publish_job_id;

  if not found then
    raise exception using
      errcode = '23503',
      message = 'PUBLISH_JOB_NOT_FOUND';
  end if;

  if v_job.status <> 'succeeded' then
    raise exception using
      errcode = '23514',
      message = 'PUBLISH_JOB_NOT_SUCCEEDED';
  end if;

  if v_job.story_id <> new.story_id
     or v_job.platform <> new.platform
     or v_job.visibility <> new.visibility then
    raise exception using
      errcode = '23514',
      message = 'PLATFORM_POST_JOB_MISMATCH';
  end if;

  return new;
end;
$$;

create trigger platform_posts_guard
before insert or update on public.platform_posts
for each row execute function public.guard_platform_post();

create trigger platform_posts_set_updated_at
before update on public.platform_posts
for each row execute function public.set_updated_at();

-- -----------------------------------------------------------------------------
-- 11. Workflow errors
-- -----------------------------------------------------------------------------

create table public.workflow_errors (
  workflow_error_id uuid primary key default gen_random_uuid(),
  occurred_at timestamptz not null default now(),
  workflow_stage public.workflow_stage not null,
  request_id uuid not null,
  story_id text references public.stories (story_id) on delete set null,
  scene_record_id uuid references public.scenes (scene_record_id) on delete set null,
  provider text,
  provider_job_id text,
  error_code text not null,
  sanitized_message text not null,
  retryable boolean not null default false,
  attempt_number smallint not null default 1,
  resolution_status public.workflow_error_resolution not null default 'open',
  resolution_notes text,
  details jsonb not null default '{}'::jsonb,
  resolved_at timestamptz,
  resolved_by uuid references auth.users (id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),

  constraint workflow_errors_attempt_ck check (attempt_number between 1 and 20),
  constraint workflow_errors_message_ck check (length(sanitized_message) between 1 and 2000),
  constraint workflow_errors_no_secret_keys_ck check (
    not (details ?| array[
      'authorization',
      'api_key',
      'secret',
      'access_token',
      'refresh_token',
      'headers'
    ])
  ),
  constraint workflow_errors_resolution_ck check (
    (resolution_status in ('open', 'retrying') and resolved_at is null)
    or
    (resolution_status in ('resolved', 'ignored') and resolved_at is not null)
  )
);

create index workflow_errors_open_idx
  on public.workflow_errors (workflow_stage, occurred_at)
  where resolution_status in ('open', 'retrying');

create index workflow_errors_story_idx
  on public.workflow_errors (story_id, occurred_at desc)
  where story_id is not null;

create index workflow_errors_request_idx
  on public.workflow_errors (request_id, occurred_at desc);

create trigger workflow_errors_set_updated_at
before update on public.workflow_errors
for each row execute function public.set_updated_at();

-- -----------------------------------------------------------------------------
-- 12. Operational overview
-- -----------------------------------------------------------------------------

create or replace view public.story_pipeline_overview
with (security_invoker = true)
as
select
  s.story_id,
  s.status,
  s.title,
  s.primary_category,
  s.archetype_id,
  s.duration_seconds,
  s.scene_count,
  s.created_at,
  s.updated_at,
  (
    select count(*)
      from public.scenes sc
     where sc.story_id = s.story_id
  ) as persisted_scene_count,
  (
    select count(*)
      from public.render_jobs rj
     where rj.story_id = s.story_id
  ) as render_job_count,
  (
    select count(*)
      from public.publish_jobs pj
     where pj.story_id = s.story_id
  ) as publish_job_count,
  (
    select decision
      from public.approval_decisions ad
     where ad.story_id = s.story_id
     order by ad.created_at desc
     limit 1
  ) as latest_approval_status,
  (
    select count(*)
      from public.workflow_errors we
     where we.story_id = s.story_id
       and we.resolution_status in ('open', 'retrying')
  ) as open_error_count
from public.stories s;

-- -----------------------------------------------------------------------------
-- 13. Row-level security and grants
-- -----------------------------------------------------------------------------

alter table public.idempotency_keys enable row level security;
alter table public.story_status_transitions enable row level security;
alter table public.stories enable row level security;
alter table public.scenes enable row level security;
alter table public.generation_runs enable row level security;
alter table public.validation_results enable row level security;
alter table public.story_fingerprints enable row level security;
alter table public.assets enable row level security;
alter table public.scene_assets enable row level security;
alter table public.render_jobs enable row level security;
alter table public.render_outputs enable row level security;
alter table public.approval_decisions enable row level security;
alter table public.publish_jobs enable row level security;
alter table public.platform_posts enable row level security;
alter table public.workflow_errors enable row level security;

revoke all on table public.idempotency_keys from anon, authenticated;
revoke all on table public.story_status_transitions from anon, authenticated;
revoke all on table public.stories from anon, authenticated;
revoke all on table public.scenes from anon, authenticated;
revoke all on table public.generation_runs from anon, authenticated;
revoke all on table public.validation_results from anon, authenticated;
revoke all on table public.story_fingerprints from anon, authenticated;
revoke all on table public.assets from anon, authenticated;
revoke all on table public.scene_assets from anon, authenticated;
revoke all on table public.render_jobs from anon, authenticated;
revoke all on table public.render_outputs from anon, authenticated;
revoke all on table public.approval_decisions from anon, authenticated;
revoke all on table public.publish_jobs from anon, authenticated;
revoke all on table public.platform_posts from anon, authenticated;
revoke all on table public.workflow_errors from anon, authenticated;

-- Reviewers may inspect review-relevant records.
grant select on table public.story_status_transitions to authenticated;
grant select on table public.stories to authenticated;
grant select on table public.scenes to authenticated;
grant select on table public.assets to authenticated;
grant select on table public.scene_assets to authenticated;
grant select on table public.render_jobs to authenticated;
grant select on table public.render_outputs to authenticated;
grant select on table public.approval_decisions to authenticated;
grant select on table public.publish_jobs to authenticated;
grant select on table public.platform_posts to authenticated;
grant select on public.current_approval_decisions to authenticated;
grant select on public.story_pipeline_overview to authenticated;

-- Reviewers create append-only decisions. Operational writes remain service-role only.
grant insert on table public.approval_decisions to authenticated;

create policy authenticated_read_story_transitions
on public.story_status_transitions
for select
to authenticated
using (true);

create policy authenticated_read_stories
on public.stories
for select
to authenticated
using (true);

create policy authenticated_read_scenes
on public.scenes
for select
to authenticated
using (true);

create policy authenticated_read_assets
on public.assets
for select
to authenticated
using (true);

create policy authenticated_read_scene_assets
on public.scene_assets
for select
to authenticated
using (true);

create policy authenticated_read_render_jobs
on public.render_jobs
for select
to authenticated
using (true);

create policy authenticated_read_render_outputs
on public.render_outputs
for select
to authenticated
using (true);

create policy authenticated_read_approval_decisions
on public.approval_decisions
for select
to authenticated
using (true);

create policy authenticated_insert_own_approval_decision
on public.approval_decisions
for insert
to authenticated
with check (
  reviewer_user_id = auth.uid()
  and decision in ('approved_private_test', 'changes_required', 'rejected')
  and decided_at is not null
);

create policy authenticated_read_publish_jobs
on public.publish_jobs
for select
to authenticated
using (true);

create policy authenticated_read_platform_posts
on public.platform_posts
for select
to authenticated
using (true);

-- Internal functions are callable only with the service role.
revoke execute on function public.claim_idempotency_key(text, public.idempotency_scope, uuid, text, timestamptz) from public, anon, authenticated;
revoke execute on function public.complete_idempotency_key(text, public.idempotency_status, text, text, jsonb) from public, anon, authenticated;
grant execute on function public.claim_idempotency_key(text, public.idempotency_scope, uuid, text, timestamptz) to service_role;
grant execute on function public.complete_idempotency_key(text, public.idempotency_status, text, text, jsonb) to service_role;

-- No anon policies are created.
-- service_role bypasses RLS and is used by Make for controlled operational writes.

comment on table public.stories is 'Operational source of truth for one Moki & Luma story and its workflow state.';
comment on table public.scenes is 'Normalized scene records derived from the canonical WP06 story JSON.';
comment on table public.assets is 'Immutable registry for canonical, generated, audio, overlay, and render assets.';
comment on table public.approval_decisions is 'Append-only manual review decisions; public approval is intentionally unavailable.';
comment on table public.platform_posts is 'Confirmed private or unlisted platform posts. Public states are intentionally unavailable.';

commit;
