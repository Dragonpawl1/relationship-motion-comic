-- Moki & Luma – WP07 Transactional Verification
-- Status: ready_to_run_after_schema_and_canonical_seed
-- Version: 1.1
-- Last updated: 2026-07-13
--
-- This script verifies the relational contract inside one transaction and rolls
-- everything back. It does not leave test records in the target database.

begin;

-- -----------------------------------------------------------------------------
-- 1. Reserve deterministic test idempotency records
-- -----------------------------------------------------------------------------

select * from public.claim_idempotency_key(
  'wp07:story:test:0001',
  'story_generation',
  '70000000-0000-4000-8000-000000000001'::uuid,
  repeat('a', 64),
  now() + interval '1 day'
);

select * from public.claim_idempotency_key(
  'wp07:generation:test:0001',
  'workflow',
  '70000000-0000-4000-8000-000000000002'::uuid,
  repeat('b', 64),
  now() + interval '1 day'
);

select * from public.claim_idempotency_key(
  'wp07:render:test:0001',
  'render',
  '70000000-0000-4000-8000-000000000003'::uuid,
  repeat('c', 64),
  now() + interval '1 day'
);

select * from public.claim_idempotency_key(
  'wp07:publish:test:0001',
  'publish',
  '70000000-0000-4000-8000-000000000004'::uuid,
  repeat('d', 64),
  now() + interval '1 day'
);

-- -----------------------------------------------------------------------------
-- 2. Insert a generated story and four normalized scenes
-- -----------------------------------------------------------------------------

insert into public.stories (
  story_id,
  request_id,
  idempotency_key,
  status,
  title,
  logline,
  primary_category,
  secondary_tags,
  archetype_id,
  conflict_level,
  conflict_type,
  resolution_type,
  ending_tone,
  duration_seconds,
  scene_count,
  story_payload,
  validation_summary,
  novelty_summary,
  generated_at
)
values (
  'story_wp07_contract_test_0001',
  '70000000-0000-4000-8000-000000000001'::uuid,
  'wp07:story:test:0001',
  'generated',
  'WP07 Contract Test',
  'Luma waits for Moki, a tiny timing mismatch is resolved, and they end in a warm reunion.',
  'light_misunderstanding',
  array['waiting', 'reunion'],
  'waiting_by_the_door',
  'very_light',
  'timing_mismatch',
  'reunion',
  'affectionate_reunion',
  26,
  4,
  jsonb_build_object(
    'schema_version', '1.0',
    'story_id', 'story_wp07_contract_test_0001',
    'status', 'generated',
    'language', 'en',
    'positive_ending', true,
    'scene_count', 4,
    'duration_seconds', 26
  ),
  jsonb_build_object('status', 'passed'),
  jsonb_build_object('status', 'passed'),
  now()
);

insert into public.scenes (
  scene_record_id,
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
  quality_requirements,
  scene_payload
)
values
  (
    '71000000-0000-4000-8000-000000000001'::uuid,
    'story_wp07_contract_test_0001',
    'scene_1',
    1,
    'setup',
    6,
    'apartment_entrance',
    'evening',
    'Luma waits beside the door with affectionate impatience.',
    '[{"character_id":"fox_luma_01","visual_presence":"on_screen"}]'::jsonb,
    '[{"speaker_character_id":"fox_luma_01","text":"He said seven.","bubble_order":1}]'::jsonb,
    '{"shot_type":"wide_full_body","generated_text_forbidden":true}'::jsonb,
    array['simple_clock'],
    '{"type":"slow_zoom","direction":"in","intensity":"very_subtle"}'::jsonb,
    'cut',
    '{"complete_anatomy_required":true,"embedded_text_forbidden":true}'::jsonb,
    '{"scene_id":"scene_1","scene_number":1}'::jsonb
  ),
  (
    '71000000-0000-4000-8000-000000000002'::uuid,
    'story_wp07_contract_test_0001',
    'scene_2',
    2,
    'development',
    6,
    'front_door_interior',
    'evening',
    'Moki arrives while Luma points out the short delay.',
    '[{"character_id":"cat_moki_01","visual_presence":"on_screen"},{"character_id":"fox_luma_01","visual_presence":"on_screen"}]'::jsonb,
    '[{"speaker_character_id":"fox_luma_01","text":"Seven-oh-three.","bubble_order":1}]'::jsonb,
    '{"shot_type":"two_shot_full_body","generated_text_forbidden":true}'::jsonb,
    array['simple_clock'],
    '{"type":"static_hold","direction":"none","intensity":"very_subtle"}'::jsonb,
    'cut',
    '{"complete_anatomy_required":true,"embedded_text_forbidden":true}'::jsonb,
    '{"scene_id":"scene_2","scene_number":2}'::jsonb
  ),
  (
    '71000000-0000-4000-8000-000000000003'::uuid,
    'story_wp07_contract_test_0001',
    'scene_3',
    3,
    'turn',
    6,
    'front_door_interior',
    'evening',
    'Moki reveals a small thoughtful surprise.',
    '[{"character_id":"cat_moki_01","visual_presence":"on_screen"},{"character_id":"fox_luma_01","visual_presence":"on_screen"}]'::jsonb,
    '[{"speaker_character_id":"cat_moki_01","text":"I brought your favorite.","bubble_order":1}]'::jsonb,
    '{"shot_type":"two_shot_full_body","generated_text_forbidden":true}'::jsonb,
    array['snack_bag'],
    '{"type":"simple_blush_change","direction":"none","intensity":"subtle"}'::jsonb,
    'crossfade',
    '{"complete_anatomy_required":true,"embedded_text_forbidden":true}'::jsonb,
    '{"scene_id":"scene_3","scene_number":3}'::jsonb
  ),
  (
    '71000000-0000-4000-8000-000000000004'::uuid,
    'story_wp07_contract_test_0001',
    'scene_4',
    4,
    'resolution',
    8,
    'simple_hallway',
    'evening',
    'They share an affectionate reunion and the issue disappears.',
    '[{"character_id":"cat_moki_01","visual_presence":"on_screen"},{"character_id":"fox_luma_01","visual_presence":"on_screen"}]'::jsonb,
    '[{"speaker_character_id":"fox_luma_01","text":"Next time, snacks first.","bubble_order":1}]'::jsonb,
    '{"shot_type":"two_shot_full_body","generated_text_forbidden":true}'::jsonb,
    array['snack_bag'],
    '{"type":"slow_zoom","direction":"in","intensity":"subtle"}'::jsonb,
    'fade',
    '{"complete_anatomy_required":true,"embedded_text_forbidden":true}'::jsonb,
    '{"scene_id":"scene_4","scene_number":4}'::jsonb
  );

-- This transition invokes assert_story_persistence_ready().
update public.stories
   set status = 'persisted'
 where story_id = 'story_wp07_contract_test_0001';

-- -----------------------------------------------------------------------------
-- 3. Generation, validation, and duplicate-fingerprint records
-- -----------------------------------------------------------------------------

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
  raw_response,
  parsed_response,
  started_at,
  finished_at
)
values (
  '72000000-0000-4000-8000-000000000001'::uuid,
  'story_wp07_contract_test_0001',
  '70000000-0000-4000-8000-000000000002'::uuid,
  'wp07:generation:test:0001',
  1,
  'initial_generation',
  'succeeded',
  'wp07-test-model',
  '{"test":true}'::jsonb,
  '{"test":true}'::jsonb,
  '{"story_id":"story_wp07_contract_test_0001"}'::jsonb,
  now() - interval '2 seconds',
  now()
);

insert into public.validation_results (
  generation_run_id,
  story_id,
  layer,
  status
)
select
  '72000000-0000-4000-8000-000000000001'::uuid,
  'story_wp07_contract_test_0001',
  validation_layer,
  'passed'::public.validation_result_status
from unnest(enum_range(null::public.validation_layer)) as validation_layers(validation_layer);

insert into public.story_fingerprints (
  story_id,
  normalized_title,
  logline_hash,
  structure_hash,
  dialogue_hash,
  composite_fingerprint,
  archetype_id,
  resolution_type
)
values (
  'story_wp07_contract_test_0001',
  'wp07 contract test',
  repeat('1', 64),
  repeat('2', 64),
  repeat('3', 64),
  repeat('4', 64),
  'waiting_by_the_door',
  'reunion'
);

-- -----------------------------------------------------------------------------
-- 4. Asset, render, approval, and publishing-gate records
-- -----------------------------------------------------------------------------

insert into public.assets (
  asset_id,
  asset_key,
  asset_type,
  status,
  source,
  story_id,
  scene_record_id,
  storage_bucket,
  storage_path,
  mime_type,
  sha256,
  width_px,
  height_px,
  character_ids,
  canonical_reference_ids,
  approved_at
)
values (
  '73000000-0000-4000-8000-000000000001'::uuid,
  'wp07:test:scene:0001',
  'scene_image',
  'approved',
  'generated',
  'story_wp07_contract_test_0001',
  '71000000-0000-4000-8000-000000000001'::uuid,
  'assets-public',
  'scenes/story_wp07_contract_test_0001/1/wp07-test-scene.png',
  'image/png',
  repeat('5', 64),
  1080,
  1920,
  array['fox_luma_01'],
  array['ref_moki_standard_v2', 'ref_luma_standard_v2', 'ref_couple_scale_v2'],
  now()
);

insert into public.scene_assets (
  scene_record_id,
  asset_id,
  role,
  source,
  validation_status,
  is_selected,
  match_score,
  selected_at
)
values (
  '71000000-0000-4000-8000-000000000001'::uuid,
  '73000000-0000-4000-8000-000000000001'::uuid,
  'primary_scene_image',
  'generated',
  'passed',
  true,
  1.0,
  now()
);

insert into public.render_jobs (
  render_job_id,
  story_id,
  idempotency_key,
  render_revision,
  template_version,
  status,
  request_payload,
  external_job_id,
  submitted_at,
  started_at,
  completed_at
)
values (
  '74000000-0000-4000-8000-000000000001'::uuid,
  'story_wp07_contract_test_0001',
  'wp07:render:test:0001',
  1,
  'wp08-pending-test-template',
  'succeeded',
  '{"test":true}'::jsonb,
  'wp07-test-render-job',
  now() - interval '3 seconds',
  now() - interval '2 seconds',
  now()
);

insert into public.assets (
  asset_id,
  asset_key,
  asset_type,
  status,
  source,
  story_id,
  storage_bucket,
  storage_path,
  mime_type,
  sha256,
  byte_size,
  width_px,
  height_px,
  duration_seconds,
  approved_at
)
values (
  '73000000-0000-4000-8000-000000000002'::uuid,
  'wp07:test:render:0001',
  'render_video',
  'approved',
  'renderer_output',
  'story_wp07_contract_test_0001',
  'renders-public',
  'story_wp07_contract_test_0001/wp07-test-render.mp4',
  'video/mp4',
  repeat('6', 64),
  1000,
  1080,
  1920,
  26,
  now()
);

insert into public.render_outputs (
  render_output_id,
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
  '75000000-0000-4000-8000-000000000001'::uuid,
  '74000000-0000-4000-8000-000000000001'::uuid,
  'story_wp07_contract_test_0001',
  '73000000-0000-4000-8000-000000000002'::uuid,
  1,
  'selected',
  1080,
  1920,
  26,
  '{"status":"passed"}'::jsonb,
  true,
  now()
);

insert into public.approval_decisions (
  approval_decision_id,
  story_id,
  render_output_id,
  decision
)
values (
  '76000000-0000-4000-8000-000000000001'::uuid,
  'story_wp07_contract_test_0001',
  '75000000-0000-4000-8000-000000000001'::uuid,
  'pending_review'
);

insert into public.publish_jobs (
  publish_job_id,
  story_id,
  render_output_id,
  idempotency_key,
  platform,
  visibility,
  publish_revision,
  status,
  request_payload
)
values (
  '77000000-0000-4000-8000-000000000001'::uuid,
  'story_wp07_contract_test_0001',
  '75000000-0000-4000-8000-000000000001'::uuid,
  'wp07:publish:test:0001',
  'youtube_shorts',
  'unlisted',
  1,
  'queued',
  '{"test":true}'::jsonb
);

-- Submission without approved_private_test must be rejected.
do $$
begin
  begin
    update public.publish_jobs
       set status = 'submitted'
     where publish_job_id = '77000000-0000-4000-8000-000000000001'::uuid;

    raise exception 'PUBLISHING_GATE_NOT_ENFORCED';
  exception
    when check_violation then
      if sqlerrm <> 'PRIVATE_TEST_APPROVAL_REQUIRED' then
        raise;
      end if;
  end;
end;
$$;

-- -----------------------------------------------------------------------------
-- 5. Assertions
-- -----------------------------------------------------------------------------

do $$
begin
  if (select status from public.stories where story_id = 'story_wp07_contract_test_0001') <> 'persisted' then
    raise exception 'STORY_PERSISTENCE_STATE_INVALID';
  end if;

  if (select count(*) from public.scenes where story_id = 'story_wp07_contract_test_0001') <> 4 then
    raise exception 'SCENE_RECORD_COUNT_INVALID';
  end if;

  if (select sum(duration_seconds) from public.scenes where story_id = 'story_wp07_contract_test_0001') <> 26 then
    raise exception 'SCENE_DURATION_TOTAL_INVALID';
  end if;

  if (select count(*) from public.validation_results where story_id = 'story_wp07_contract_test_0001' and status = 'passed') <> 8 then
    raise exception 'VALIDATION_LAYER_COUNT_INVALID';
  end if;

  if not exists (
    select 1 from public.render_outputs
    where render_output_id = '75000000-0000-4000-8000-000000000001'::uuid
      and status = 'selected'
      and width_px = 1080
      and height_px = 1920
      and duration_seconds = 26
  ) then
    raise exception 'RENDER_OUTPUT_QA_CONTRACT_INVALID';
  end if;

  if (select status from public.publish_jobs where publish_job_id = '77000000-0000-4000-8000-000000000001'::uuid) <> 'queued' then
    raise exception 'PUBLISHING_GATE_ROLLBACK_INVALID';
  end if;
end;
$$;

-- The verification intentionally leaves no records behind.
rollback;
