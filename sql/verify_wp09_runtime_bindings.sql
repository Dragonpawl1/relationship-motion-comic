-- Moki & Luma – WP09 Runtime Binding Verification
-- Status: ready_to_run_after_schema_seed_and_runtime_bindings
-- Version: 1.0
-- Last updated: 2026-07-15
--
-- Runs inside one transaction and rolls back every test record.

begin;

select * from public.claim_idempotency_key(
  'wp09:runtime:story:0001',
  'workflow',
  '90000000-0000-4000-8000-000000000001'::uuid,
  repeat('1', 64),
  now() + interval '1 day'
);

insert into public.stories (
  story_id,
  request_id,
  idempotency_key,
  status,
  make_scenario_version,
  story_engine_config_version,
  channel_config_version
)
values (
  'story_wp09_runtime_test_0001',
  '90000000-0000-4000-8000-000000000001'::uuid,
  'wp09:runtime:story:0001',
  'draft_request',
  'wp09_v1',
  '1.3',
  '2.8'
);

select * from public.claim_idempotency_key(
  'wp09:runtime:generation:0001',
  'story_generation',
  '90000000-0000-4000-8000-000000000002'::uuid,
  repeat('2', 64),
  now() + interval '1 day'
);

insert into public.generation_runs (
  generation_run_id,
  story_id,
  request_id,
  idempotency_key,
  attempt_number,
  run_kind,
  status,
  model,
  request_payload,
  started_at
)
values (
  '91000000-0000-4000-8000-000000000001'::uuid,
  'story_wp09_runtime_test_0001',
  '90000000-0000-4000-8000-000000000002'::uuid,
  'wp09:runtime:generation:0001',
  1,
  'initial_generation',
  'running',
  'test-model',
  jsonb_build_object('fixture', true),
  now()
);

update public.stories
   set status = 'generating'
 where story_id = 'story_wp09_runtime_test_0001';

select * from public.persist_generated_story_bundle(
  'story_wp09_runtime_test_0001',
  '91000000-0000-4000-8000-000000000001'::uuid,
  jsonb_build_object(
    'schema_version', '1.0',
    'story_id', 'story_wp09_runtime_test_0001',
    'status', 'generated',
    'language', 'en',
    'title', 'WP09 Runtime Test',
    'logline', 'Luma waits briefly, Moki arrives with a snack, and they reunite warmly.',
    'primary_category', 'light_misunderstanding',
    'secondary_tags', jsonb_build_array('waiting', 'reunion'),
    'archetype_id', 'waiting_by_the_door',
    'conflict_level', 'very_light',
    'conflict_type', 'timing_mismatch',
    'resolution_type', 'reunion',
    'ending_tone', 'affectionate_reunion',
    'duration_seconds', 26,
    'scene_count', 4,
    'positive_ending', true,
    'temporary_long_distance', false,
    'canonical_system', jsonb_build_object(
      'style_id', 'plain_chubby_comic_v2',
      'character_ids', jsonb_build_array('cat_moki_01', 'fox_luma_01'),
      'reference_ids', jsonb_build_array(
        'ref_moki_standard_v2',
        'ref_luma_standard_v2',
        'ref_couple_scale_v2'
      ),
      'character_freeze', 'active'
    ),
    'production_constraints', jsonb_build_object(
      'adult_couple_context_required', true
    ),
    'scenes', jsonb_build_array(
      jsonb_build_object(
        'scene_id', 'scene_1',
        'scene_number', 1,
        'function', 'setup',
        'duration_seconds', 6,
        'location_id', 'apartment_entrance',
        'time_of_day', 'evening',
        'emotional_beat', 'Luma waits beside the door.',
        'characters', jsonb_build_array(
          jsonb_build_object('character_id', 'fox_luma_01', 'visual_presence', 'on_screen')
        ),
        'dialogue', jsonb_build_array(
          jsonb_build_object(
            'speaker_character_id', 'fox_luma_01',
            'text', 'He said seven.',
            'bubble_order', 1
          )
        ),
        'image_brief', jsonb_build_object(
          'shot_type', 'wide_full_body',
          'generated_text_forbidden', true
        ),
        'prop_ids', jsonb_build_array('simple_clock'),
        'motion', jsonb_build_object('type', 'slow_zoom', 'direction', 'in', 'intensity', 'very_subtle'),
        'transition_out', 'cut',
        'canonical_reference_ids', jsonb_build_array(
          'ref_moki_standard_v2',
          'ref_luma_standard_v2',
          'ref_couple_scale_v2'
        ),
        'quality_requirements', jsonb_build_object(
          'complete_anatomy_required', true,
          'embedded_text_forbidden', true,
          'maximum_important_props', 3
        )
      ),
      jsonb_build_object(
        'scene_id', 'scene_2',
        'scene_number', 2,
        'function', 'development',
        'duration_seconds', 6,
        'location_id', 'front_door_interior',
        'time_of_day', 'evening',
        'emotional_beat', 'Moki arrives and Luma presents the exact delay.',
        'characters', jsonb_build_array(
          jsonb_build_object('character_id', 'cat_moki_01', 'visual_presence', 'on_screen'),
          jsonb_build_object('character_id', 'fox_luma_01', 'visual_presence', 'on_screen')
        ),
        'dialogue', jsonb_build_array(
          jsonb_build_object(
            'speaker_character_id', 'fox_luma_01',
            'text', 'Seven-oh-three.',
            'bubble_order', 1
          )
        ),
        'image_brief', jsonb_build_object(
          'shot_type', 'two_shot_full_body',
          'generated_text_forbidden', true
        ),
        'prop_ids', jsonb_build_array('simple_clock'),
        'motion', jsonb_build_object('type', 'static_hold', 'direction', 'none', 'intensity', 'very_subtle'),
        'transition_out', 'cut',
        'canonical_reference_ids', jsonb_build_array(
          'ref_moki_standard_v2',
          'ref_luma_standard_v2',
          'ref_couple_scale_v2'
        ),
        'quality_requirements', jsonb_build_object(
          'complete_anatomy_required', true,
          'embedded_text_forbidden', true,
          'maximum_important_props', 3
        )
      ),
      jsonb_build_object(
        'scene_id', 'scene_3',
        'scene_number', 3,
        'function', 'turn',
        'duration_seconds', 6,
        'location_id', 'front_door_interior',
        'time_of_day', 'evening',
        'emotional_beat', 'Moki reveals Luma''s favorite snack.',
        'characters', jsonb_build_array(
          jsonb_build_object('character_id', 'cat_moki_01', 'visual_presence', 'on_screen'),
          jsonb_build_object('character_id', 'fox_luma_01', 'visual_presence', 'on_screen')
        ),
        'dialogue', jsonb_build_array(
          jsonb_build_object(
            'speaker_character_id', 'cat_moki_01',
            'text', 'I brought your favorite.',
            'bubble_order', 1
          )
        ),
        'image_brief', jsonb_build_object(
          'shot_type', 'two_shot_full_body',
          'generated_text_forbidden', true
        ),
        'prop_ids', jsonb_build_array('snack_bag'),
        'motion', jsonb_build_object('type', 'simple_blush_change', 'direction', 'none', 'intensity', 'subtle'),
        'transition_out', 'crossfade',
        'canonical_reference_ids', jsonb_build_array(
          'ref_moki_standard_v2',
          'ref_luma_standard_v2',
          'ref_couple_scale_v2'
        ),
        'quality_requirements', jsonb_build_object(
          'complete_anatomy_required', true,
          'embedded_text_forbidden', true,
          'maximum_important_props', 3
        )
      ),
      jsonb_build_object(
        'scene_id', 'scene_4',
        'scene_number', 4,
        'function', 'resolution',
        'duration_seconds', 8,
        'location_id', 'simple_hallway',
        'time_of_day', 'evening',
        'emotional_beat', 'They reunite warmly.',
        'characters', jsonb_build_array(
          jsonb_build_object('character_id', 'cat_moki_01', 'visual_presence', 'on_screen'),
          jsonb_build_object('character_id', 'fox_luma_01', 'visual_presence', 'on_screen')
        ),
        'dialogue', jsonb_build_array(
          jsonb_build_object(
            'speaker_character_id', 'fox_luma_01',
            'text', 'Next time, snacks first.',
            'bubble_order', 1
          )
        ),
        'image_brief', jsonb_build_object(
          'shot_type', 'two_shot_full_body',
          'generated_text_forbidden', true
        ),
        'prop_ids', jsonb_build_array('snack_bag'),
        'motion', jsonb_build_object('type', 'slow_zoom', 'direction', 'in', 'intensity', 'subtle'),
        'transition_out', 'fade',
        'canonical_reference_ids', jsonb_build_array(
          'ref_moki_standard_v2',
          'ref_luma_standard_v2',
          'ref_couple_scale_v2'
        ),
        'quality_requirements', jsonb_build_object(
          'complete_anatomy_required', true,
          'embedded_text_forbidden', true,
          'maximum_important_props', 3
        )
      )
    )
  ),
  jsonb_build_object('status', 'passed'),
  jsonb_build_object('status', 'passed'),
  jsonb_build_array(
    jsonb_build_object(
      'layer', 'story_schema',
      'status', 'passed',
      'error_codes', jsonb_build_array(),
      'errors', jsonb_build_array(),
      'warnings', jsonb_build_array(),
      'validator_version', '1.0'
    ),
    jsonb_build_object(
      'layer', 'semantic_cross_field',
      'status', 'passed',
      'error_codes', jsonb_build_array(),
      'errors', jsonb_build_array(),
      'warnings', jsonb_build_array(),
      'validator_version', '1.0'
    )
  ),
  jsonb_build_object(
    'fingerprint_version', '1.0',
    'normalized_title', 'wp09 runtime test',
    'logline_hash', repeat('a', 64),
    'structure_hash', repeat('b', 64),
    'dialogue_hash', repeat('c', 64),
    'composite_fingerprint', repeat('d', 64)
  ),
  'response_wp09_runtime_test',
  jsonb_build_object('fixture', true),
  100,
  200,
  0.01
);

do $$
declare
  v_status public.story_workflow_status;
  v_scene_count integer;
  v_generation_status public.generation_run_status;
  v_fingerprint_count integer;
begin
  select status into v_status
    from public.stories
   where story_id = 'story_wp09_runtime_test_0001';

  select count(*) into v_scene_count
    from public.scenes
   where story_id = 'story_wp09_runtime_test_0001';

  select status into v_generation_status
    from public.generation_runs
   where generation_run_id = '91000000-0000-4000-8000-000000000001'::uuid;

  select count(*) into v_fingerprint_count
    from public.story_fingerprints
   where story_id = 'story_wp09_runtime_test_0001';

  if v_status <> 'persisted' then
    raise exception 'WP09_VERIFY_STORY_NOT_PERSISTED';
  end if;

  if v_scene_count <> 4 then
    raise exception 'WP09_VERIFY_SCENE_COUNT_INVALID';
  end if;

  if v_generation_status <> 'succeeded' then
    raise exception 'WP09_VERIFY_GENERATION_NOT_SUCCEEDED';
  end if;

  if v_fingerprint_count <> 1 then
    raise exception 'WP09_VERIFY_FINGERPRINT_MISSING';
  end if;
end;
$$;

update public.stories set status = 'asset_resolution_pending'
 where story_id = 'story_wp09_runtime_test_0001';
update public.stories set status = 'assets_ready'
 where story_id = 'story_wp09_runtime_test_0001';
update public.stories set status = 'render_pending'
 where story_id = 'story_wp09_runtime_test_0001';
update public.stories set status = 'rendering'
 where story_id = 'story_wp09_runtime_test_0001';

select * from public.claim_idempotency_key(
  'wp09:runtime:render:0001',
  'render',
  '90000000-0000-4000-8000-000000000003'::uuid,
  repeat('3', 64),
  now() + interval '1 day'
);

insert into public.render_jobs (
  render_job_id,
  story_id,
  idempotency_key,
  provider,
  render_revision,
  template_version,
  status,
  request_payload,
  external_job_id,
  last_provider_status,
  submitted_at,
  started_at
)
values (
  '92000000-0000-4000-8000-000000000001'::uuid,
  'story_wp09_runtime_test_0001',
  'wp09:runtime:render:0001',
  'json2video',
  1,
  'json2video_moki_luma_v1',
  'rendering',
  jsonb_build_object('fixture', true),
  'project_wp09_runtime_test_0001',
  'running',
  now(),
  now()
);

select * from public.claim_idempotency_key(
  'wp09:runtime:callback:0001',
  'workflow',
  '90000000-0000-4000-8000-000000000004'::uuid,
  repeat('4', 64),
  now() + interval '1 day'
);

select * from public.finalize_render_output_bundle(
  '92000000-0000-4000-8000-000000000001'::uuid,
  'done',
  'render:story_wp09_runtime_test_0001:r1',
  'renders-public',
  'story_wp09_runtime_test_0001/92000000-0000-4000-8000-000000000001.mp4',
  'https://example.supabase.co/storage/v1/object/public/renders-public/story_wp09_runtime_test_0001/92000000-0000-4000-8000-000000000001.mp4',
  'video/mp4',
  repeat('e', 64),
  1024000,
  1080,
  1920,
  26,
  jsonb_build_object('automatic_visual_qa_claimed', false),
  1,
  'wp09:runtime:callback:0001'
);

-- Repeat the same finalization to verify idempotent duplicate handling.
select * from public.finalize_render_output_bundle(
  '92000000-0000-4000-8000-000000000001'::uuid,
  'done',
  'render:story_wp09_runtime_test_0001:r1',
  'renders-public',
  'story_wp09_runtime_test_0001/92000000-0000-4000-8000-000000000001.mp4',
  'https://example.supabase.co/storage/v1/object/public/renders-public/story_wp09_runtime_test_0001/92000000-0000-4000-8000-000000000001.mp4',
  'video/mp4',
  repeat('e', 64),
  1024000,
  1080,
  1920,
  26,
  jsonb_build_object('automatic_visual_qa_claimed', false),
  1,
  'wp09:runtime:callback:0001'
);

do $$
declare
  v_story_status public.story_workflow_status;
  v_render_status public.render_job_status;
  v_output_count integer;
  v_asset_count integer;
  v_pending_review_count integer;
begin
  select status into v_story_status
    from public.stories
   where story_id = 'story_wp09_runtime_test_0001';

  select status into v_render_status
    from public.render_jobs
   where render_job_id = '92000000-0000-4000-8000-000000000001'::uuid;

  select count(*) into v_output_count
    from public.render_outputs
   where render_job_id = '92000000-0000-4000-8000-000000000001'::uuid;

  select count(*) into v_asset_count
    from public.assets
   where asset_key = 'render:story_wp09_runtime_test_0001:r1';

  select count(*) into v_pending_review_count
    from public.approval_decisions
   where story_id = 'story_wp09_runtime_test_0001'
     and decision = 'pending_review';

  if v_story_status <> 'pending_review' then
    raise exception 'WP09_VERIFY_STORY_NOT_PENDING_REVIEW';
  end if;

  if v_render_status <> 'succeeded' then
    raise exception 'WP09_VERIFY_RENDER_NOT_SUCCEEDED';
  end if;

  if v_output_count <> 1 then
    raise exception 'WP09_VERIFY_RENDER_OUTPUT_DUPLICATED';
  end if;

  if v_asset_count <> 1 then
    raise exception 'WP09_VERIFY_RENDER_ASSET_DUPLICATED';
  end if;

  if v_pending_review_count <> 1 then
    raise exception 'WP09_VERIFY_PENDING_REVIEW_DUPLICATED';
  end if;
end;
$$;

rollback;
