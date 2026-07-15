-- Moki & Luma – WP09 Atomic Runtime Bindings
-- Status: completed_repository_not_applied
-- Version: 1.0
-- Last updated: 2026-07-15
--
-- Apply after sql/schema.sql and sql/seed_canonical_assets.sql.
-- These functions provide the two single-transaction bindings required by the
-- Make scenario contract. They are callable only by service_role.

begin;

-- -----------------------------------------------------------------------------
-- 1. Persist a validated generated story, its scenes, validation records, and
--    novelty fingerprint as one atomic operation.
-- -----------------------------------------------------------------------------

create or replace function public.persist_generated_story_bundle(
  p_story_id text,
  p_generation_run_id uuid,
  p_story_payload jsonb,
  p_validation_summary jsonb,
  p_novelty_summary jsonb,
  p_validation_results jsonb,
  p_fingerprint jsonb,
  p_provider_request_id text default null,
  p_raw_response jsonb default null,
  p_input_tokens integer default null,
  p_output_tokens integer default null,
  p_estimated_cost numeric default null
)
returns table (
  persisted_story_id text,
  persisted_status public.story_workflow_status,
  persisted_scene_count integer,
  persisted_generation_run_id uuid
)
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_story public.stories%rowtype;
  v_generation public.generation_runs%rowtype;
  v_scene jsonb;
  v_validation jsonb;
  v_scene_count integer;
  v_generation_idempotency_key text;
begin
  if jsonb_typeof(p_story_payload) <> 'object' then
    raise exception using errcode = '22023', message = 'STORY_PAYLOAD_MUST_BE_OBJECT';
  end if;

  if jsonb_typeof(p_story_payload -> 'scenes') <> 'array' then
    raise exception using errcode = '22023', message = 'STORY_SCENES_MUST_BE_ARRAY';
  end if;

  if jsonb_typeof(p_validation_results) <> 'array' then
    raise exception using errcode = '22023', message = 'VALIDATION_RESULTS_MUST_BE_ARRAY';
  end if;

  if jsonb_typeof(p_fingerprint) <> 'object' then
    raise exception using errcode = '22023', message = 'FINGERPRINT_MUST_BE_OBJECT';
  end if;

  if p_story_payload ->> 'story_id' <> p_story_id then
    raise exception using errcode = '23514', message = 'STORY_ID_PAYLOAD_MISMATCH';
  end if;

  if p_story_payload ->> 'status' <> 'generated' then
    raise exception using errcode = '23514', message = 'STORY_PAYLOAD_STATUS_INVALID';
  end if;

  if coalesce((p_story_payload ->> 'positive_ending')::boolean, false) is not true then
    raise exception using errcode = '23514', message = 'POSITIVE_ENDING_REQUIRED';
  end if;

  select *
    into v_story
    from public.stories
   where story_id = p_story_id
   for update;

  if not found then
    raise exception using errcode = 'P0002', message = 'STORY_NOT_FOUND';
  end if;

  if v_story.status <> 'generating' then
    raise exception using
      errcode = '23514',
      message = 'STORY_NOT_IN_GENERATING_STATE',
      detail = v_story.status::text;
  end if;

  select *
    into v_generation
    from public.generation_runs
   where generation_run_id = p_generation_run_id
   for update;

  if not found then
    raise exception using errcode = 'P0002', message = 'GENERATION_RUN_NOT_FOUND';
  end if;

  if v_generation.story_id <> p_story_id then
    raise exception using errcode = '23514', message = 'GENERATION_RUN_STORY_MISMATCH';
  end if;

  if v_generation.status not in ('queued', 'running') then
    raise exception using
      errcode = '23514',
      message = 'GENERATION_RUN_STATUS_INVALID',
      detail = v_generation.status::text;
  end if;

  v_generation_idempotency_key := v_generation.idempotency_key;
  v_scene_count := jsonb_array_length(p_story_payload -> 'scenes');

  if v_scene_count not between 3 and 5 then
    raise exception using errcode = '23514', message = 'SCENE_COUNT_OUTSIDE_ALLOWED_RANGE';
  end if;

  if (p_story_payload ->> 'scene_count')::integer <> v_scene_count then
    raise exception using errcode = '23514', message = 'SCENE_COUNT_PAYLOAD_MISMATCH';
  end if;

  delete from public.validation_results
   where generation_run_id = p_generation_run_id;

  delete from public.scenes
   where story_id = p_story_id;

  update public.stories
     set title = p_story_payload ->> 'title',
         logline = p_story_payload ->> 'logline',
         primary_category = p_story_payload ->> 'primary_category',
         secondary_tags = coalesce(
           array(select jsonb_array_elements_text(p_story_payload -> 'secondary_tags')),
           '{}'::text[]
         ),
         archetype_id = p_story_payload ->> 'archetype_id',
         conflict_level = p_story_payload ->> 'conflict_level',
         conflict_type = p_story_payload ->> 'conflict_type',
         resolution_type = p_story_payload ->> 'resolution_type',
         ending_tone = p_story_payload ->> 'ending_tone',
         duration_seconds = (p_story_payload ->> 'duration_seconds')::smallint,
         scene_count = (p_story_payload ->> 'scene_count')::smallint,
         positive_ending = (p_story_payload ->> 'positive_ending')::boolean,
         temporary_long_distance = (p_story_payload ->> 'temporary_long_distance')::boolean,
         adult_established_couple_context = coalesce(
           (p_story_payload #>> '{production_constraints,adult_couple_context_required}')::boolean,
           true
         ),
         style_id = p_story_payload #>> '{canonical_system,style_id}',
         character_ids = array(
           select jsonb_array_elements_text(p_story_payload #> '{canonical_system,character_ids}')
         ),
         canonical_reference_ids = array(
           select jsonb_array_elements_text(p_story_payload #> '{canonical_system,reference_ids}')
         ),
         character_freeze = p_story_payload #>> '{canonical_system,character_freeze}',
         story_payload = p_story_payload,
         validation_summary = coalesce(p_validation_summary, '{}'::jsonb),
         novelty_summary = coalesce(p_novelty_summary, '{}'::jsonb),
         last_error_code = null,
         status = 'generated'
   where story_id = p_story_id;

  for v_scene in
    select value
      from jsonb_array_elements(p_story_payload -> 'scenes')
  loop
    insert into public.scenes (
      story_id,
      scene_id,
      scene_number,
      scene_function,
      duration_seconds,
      location_id,
      time_of_day,
      emotional_beat,
      character_plan,
      dialogue,
      image_brief,
      prop_ids,
      motion,
      transition_out,
      canonical_reference_ids,
      quality_requirements,
      scene_payload
    )
    values (
      p_story_id,
      v_scene ->> 'scene_id',
      (v_scene ->> 'scene_number')::smallint,
      v_scene ->> 'function',
      (v_scene ->> 'duration_seconds')::smallint,
      v_scene ->> 'location_id',
      v_scene ->> 'time_of_day',
      v_scene ->> 'emotional_beat',
      v_scene -> 'characters',
      coalesce(v_scene -> 'dialogue', '[]'::jsonb),
      v_scene -> 'image_brief',
      coalesce(
        array(select jsonb_array_elements_text(v_scene -> 'prop_ids')),
        '{}'::text[]
      ),
      v_scene -> 'motion',
      v_scene ->> 'transition_out',
      array(select jsonb_array_elements_text(v_scene -> 'canonical_reference_ids')),
      v_scene -> 'quality_requirements',
      v_scene
    );
  end loop;

  for v_validation in
    select value
      from jsonb_array_elements(p_validation_results)
  loop
    insert into public.validation_results (
      generation_run_id,
      story_id,
      layer,
      status,
      error_codes,
      errors,
      warnings,
      validator_version
    )
    values (
      p_generation_run_id,
      p_story_id,
      (v_validation ->> 'layer')::public.validation_layer,
      (v_validation ->> 'status')::public.validation_result_status,
      coalesce(
        array(select jsonb_array_elements_text(v_validation -> 'error_codes')),
        '{}'::text[]
      ),
      coalesce(v_validation -> 'errors', '[]'::jsonb),
      coalesce(v_validation -> 'warnings', '[]'::jsonb),
      coalesce(v_validation ->> 'validator_version', '1.0')
    );
  end loop;

  insert into public.story_fingerprints (
    story_id,
    fingerprint_version,
    normalized_title,
    logline_hash,
    structure_hash,
    dialogue_hash,
    composite_fingerprint,
    archetype_id,
    resolution_type
  )
  values (
    p_story_id,
    coalesce(p_fingerprint ->> 'fingerprint_version', '1.0'),
    p_fingerprint ->> 'normalized_title',
    p_fingerprint ->> 'logline_hash',
    p_fingerprint ->> 'structure_hash',
    p_fingerprint ->> 'dialogue_hash',
    p_fingerprint ->> 'composite_fingerprint',
    p_story_payload ->> 'archetype_id',
    p_story_payload ->> 'resolution_type'
  )
  on conflict (story_id) do update
     set fingerprint_version = excluded.fingerprint_version,
         normalized_title = excluded.normalized_title,
         logline_hash = excluded.logline_hash,
         structure_hash = excluded.structure_hash,
         dialogue_hash = excluded.dialogue_hash,
         composite_fingerprint = excluded.composite_fingerprint,
         archetype_id = excluded.archetype_id,
         resolution_type = excluded.resolution_type;

  update public.generation_runs
     set status = 'succeeded',
         raw_response = p_raw_response,
         parsed_response = p_story_payload,
         input_tokens = p_input_tokens,
         output_tokens = p_output_tokens,
         estimated_cost = p_estimated_cost,
         provider_request_id = p_provider_request_id,
         error_code = null,
         sanitized_error_message = null,
         started_at = coalesce(started_at, created_at),
         finished_at = now()
   where generation_run_id = p_generation_run_id;

  update public.stories
     set status = 'persisted'
   where story_id = p_story_id;

  perform public.complete_idempotency_key(
    v_generation_idempotency_key,
    'succeeded',
    'story',
    p_story_id,
    jsonb_build_object(
      'story_id', p_story_id,
      'generation_run_id', p_generation_run_id,
      'scene_count', v_scene_count,
      'status', 'persisted'
    )
  );

  return query
  select
    s.story_id,
    s.status,
    v_scene_count,
    p_generation_run_id
  from public.stories s
  where s.story_id = p_story_id;
end;
$$;

-- -----------------------------------------------------------------------------
-- 2. Register a completed render, create its review handoff, and advance the
--    story through rendered to pending_review as one atomic operation.
-- -----------------------------------------------------------------------------

create or replace function public.finalize_render_output_bundle(
  p_render_job_id uuid,
  p_provider_status text,
  p_output_asset_key text,
  p_storage_bucket text,
  p_storage_path text,
  p_public_url text,
  p_mime_type text,
  p_sha256 text,
  p_byte_size bigint,
  p_width_px integer,
  p_height_px integer,
  p_duration_seconds numeric,
  p_qa_summary jsonb default '{}'::jsonb,
  p_output_revision integer default 1,
  p_callback_idempotency_key text default null
)
returns table (
  finalized_story_id text,
  finalized_render_job_id uuid,
  finalized_render_output_id uuid,
  finalized_asset_id uuid,
  finalized_story_status public.story_workflow_status
)
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_job public.render_jobs%rowtype;
  v_story public.stories%rowtype;
  v_asset_id uuid;
  v_render_output_id uuid;
  v_existing_output public.render_outputs%rowtype;
begin
  if p_provider_status <> 'done' then
    raise exception using errcode = '23514', message = 'RENDER_PROVIDER_STATUS_NOT_DONE';
  end if;

  if p_storage_bucket <> 'renders-public' then
    raise exception using errcode = '23514', message = 'RENDER_OUTPUT_BUCKET_INVALID';
  end if;

  if p_storage_path is null
     or p_storage_path = ''
     or left(p_storage_path, 1) = '/'
     or position('..' in p_storage_path) > 0
     or right(p_storage_path, 4) <> '.mp4' then
    raise exception using errcode = '23514', message = 'RENDER_OUTPUT_PATH_INVALID';
  end if;

  if p_public_url is null or p_public_url !~ '^https://' then
    raise exception using errcode = '23514', message = 'RENDER_OUTPUT_URL_INVALID';
  end if;

  if p_sha256 is null or p_sha256 !~ '^[a-f0-9]{64}$' then
    raise exception using errcode = '23514', message = 'RENDER_OUTPUT_SHA256_INVALID';
  end if;

  if p_byte_size is null or p_byte_size <= 0 then
    raise exception using errcode = '23514', message = 'RENDER_OUTPUT_BYTE_SIZE_INVALID';
  end if;

  if p_width_px <> 1080 or p_height_px <> 1920 then
    raise exception using errcode = '23514', message = 'RENDER_OUTPUT_DIMENSIONS_INVALID';
  end if;

  if p_duration_seconds not between 22 and 32 then
    raise exception using errcode = '23514', message = 'RENDER_OUTPUT_DURATION_INVALID';
  end if;

  select *
    into v_job
    from public.render_jobs
   where render_job_id = p_render_job_id
   for update;

  if not found then
    raise exception using errcode = 'P0002', message = 'RENDER_JOB_NOT_FOUND';
  end if;

  select *
    into v_story
    from public.stories
   where story_id = v_job.story_id
   for update;

  if not found then
    raise exception using errcode = 'P0002', message = 'RENDER_STORY_NOT_FOUND';
  end if;

  select *
    into v_existing_output
    from public.render_outputs
   where render_job_id = p_render_job_id
   order by created_at desc
   limit 1;

  if found then
    if v_job.status <> 'succeeded' or v_story.status <> 'pending_review' then
      raise exception using errcode = '23514', message = 'PARTIAL_RENDER_FINALIZATION_DETECTED';
    end if;

    if p_callback_idempotency_key is not null then
      perform public.complete_idempotency_key(
        p_callback_idempotency_key,
        'succeeded',
        'render_job',
        p_render_job_id::text,
        jsonb_build_object(
          'render_output_id', v_existing_output.render_output_id,
          'duplicate_finalization', true
        )
      );
    end if;

    return query
    select
      v_story.story_id,
      p_render_job_id,
      v_existing_output.render_output_id,
      v_existing_output.asset_id,
      v_story.status;
    return;
  end if;

  if v_job.status not in ('submitted', 'rendering') then
    raise exception using
      errcode = '23514',
      message = 'RENDER_JOB_STATUS_INVALID_FOR_FINALIZATION',
      detail = v_job.status::text;
  end if;

  if v_story.status <> 'rendering' then
    raise exception using
      errcode = '23514',
      message = 'STORY_NOT_IN_RENDERING_STATE',
      detail = v_story.status::text;
  end if;

  insert into public.assets (
    asset_key,
    asset_type,
    status,
    source,
    story_id,
    storage_bucket,
    storage_path,
    public_url,
    mime_type,
    sha256,
    byte_size,
    width_px,
    height_px,
    duration_seconds,
    metadata,
    immutable_storage_identity
  )
  values (
    p_output_asset_key,
    'render_video',
    'uploaded',
    'renderer_output',
    v_job.story_id,
    p_storage_bucket,
    p_storage_path,
    p_public_url,
    coalesce(p_mime_type, 'video/mp4'),
    p_sha256,
    p_byte_size,
    p_width_px,
    p_height_px,
    p_duration_seconds,
    jsonb_build_object(
      'render_job_id', p_render_job_id,
      'provider', v_job.provider,
      'provider_status', p_provider_status,
      'template_version', v_job.template_version
    ),
    true
  )
  on conflict (asset_key) do update
     set public_url = excluded.public_url,
         mime_type = excluded.mime_type,
         byte_size = excluded.byte_size,
         width_px = excluded.width_px,
         height_px = excluded.height_px,
         duration_seconds = excluded.duration_seconds,
         metadata = excluded.metadata
  returning asset_id into v_asset_id;

  insert into public.render_outputs (
    render_job_id,
    story_id,
    asset_id,
    output_revision,
    status,
    width_px,
    height_px,
    duration_seconds,
    qa_summary,
    is_selected,
    selected_at
  )
  values (
    p_render_job_id,
    v_job.story_id,
    v_asset_id,
    p_output_revision,
    'available',
    p_width_px,
    p_height_px,
    p_duration_seconds,
    coalesce(p_qa_summary, '{}'::jsonb),
    false,
    null
  )
  returning render_output_id into v_render_output_id;

  insert into public.approval_decisions (
    story_id,
    render_output_id,
    decision,
    reviewer_user_id,
    reviewer_notes,
    requested_changes,
    decided_at
  )
  values (
    v_job.story_id,
    v_render_output_id,
    'pending_review',
    null,
    null,
    '[]'::jsonb,
    null
  );

  update public.render_jobs
     set status = 'succeeded',
         last_provider_status = p_provider_status,
         completed_at = now(),
         error_code = null,
         sanitized_error_message = null
   where render_job_id = p_render_job_id;

  update public.stories
     set status = 'rendered'
   where story_id = v_job.story_id;

  update public.stories
     set status = 'pending_review'
   where story_id = v_job.story_id;

  perform public.complete_idempotency_key(
    v_job.idempotency_key,
    'succeeded',
    'render_output',
    v_render_output_id::text,
    jsonb_build_object(
      'story_id', v_job.story_id,
      'render_job_id', p_render_job_id,
      'render_output_id', v_render_output_id,
      'asset_id', v_asset_id,
      'status', 'pending_review'
    )
  );

  if p_callback_idempotency_key is not null then
    perform public.complete_idempotency_key(
      p_callback_idempotency_key,
      'succeeded',
      'render_job',
      p_render_job_id::text,
      jsonb_build_object(
        'render_output_id', v_render_output_id,
        'duplicate_finalization', false
      )
    );
  end if;

  return query
  select
    s.story_id,
    p_render_job_id,
    v_render_output_id,
    v_asset_id,
    s.status
  from public.stories s
  where s.story_id = v_job.story_id;
end;
$$;

revoke execute on function public.persist_generated_story_bundle(
  text, uuid, jsonb, jsonb, jsonb, jsonb, jsonb, text, jsonb, integer, integer, numeric
) from public, anon, authenticated;

revoke execute on function public.finalize_render_output_bundle(
  uuid, text, text, text, text, text, text, text, bigint, integer, integer, numeric, jsonb, integer, text
) from public, anon, authenticated;

grant execute on function public.persist_generated_story_bundle(
  text, uuid, jsonb, jsonb, jsonb, jsonb, jsonb, text, jsonb, integer, integer, numeric
) to service_role;

grant execute on function public.finalize_render_output_bundle(
  uuid, text, text, text, text, text, text, text, bigint, integer, integer, numeric, jsonb, integer, text
) to service_role;

comment on function public.persist_generated_story_bundle(
  text, uuid, jsonb, jsonb, jsonb, jsonb, jsonb, text, jsonb, integer, integer, numeric
) is 'Atomically persists one validated generated story, its scenes, validation records, fingerprint, generation completion, and persisted workflow state.';

comment on function public.finalize_render_output_bundle(
  uuid, text, text, text, text, text, text, text, bigint, integer, integer, numeric, jsonb, integer, text
) is 'Atomically registers one completed private-test render, creates the pending-review handoff, and completes render idempotency.';

commit;
