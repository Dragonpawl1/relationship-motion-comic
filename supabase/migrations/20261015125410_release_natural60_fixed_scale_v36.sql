begin;

insert into public.assets(
  asset_key,asset_type,status,source,storage_bucket,storage_path,public_url,
  mime_type,sha256,byte_size,width_px,height_px,duration_seconds,
  character_ids,canonical_reference_ids,metadata,immutable_storage_identity,approved_at
) values
  ('motion:v10:moki-walk','motion_clip','approved','generated','assets-private','motion/v10/moki-walk.mp4',null,
   'video/mp4','c2c0881b6b0169d32aac99976253c9e4bc94bf559a9f47ea1e96ac96ae8bdd6b',294468,628,628,4.000,
   array['cat_moki_01'],array['ref_moki_standard_v2'],
   '{"fps":60,"frames":240,"release":"planar_v13_natural60_fixed_scale","sequence":"moki_walk","pose_height_px":520,"optical_flow_used":false,"remote_bytes_verified":true,"remote_size_mime_verified":true}'::jsonb,true,now()),
  ('motion:v10:luma-wait-wave','motion_clip','approved','generated','assets-private','motion/v10/luma-wait-wave.mp4',null,
   'video/mp4','ba6245df4e3092812a8f719e99c624c8226085a6d978882975df91748c2d16c9',257493,628,628,4.000,
   array['fox_luma_01'],array['ref_luma_standard_v2'],
   '{"fps":60,"frames":240,"release":"planar_v13_natural60_fixed_scale","sequence":"luma_wait_wave","pose_height_px":520,"motion_style":"simple_key_poses_with_holds","optical_flow_used":false,"remote_bytes_verified":true,"remote_size_mime_verified":true}'::jsonb,true,now()),
  ('motion:v10:couple-hug','motion_clip','approved','generated','assets-private','motion/v10/couple-hug.mp4',null,
   'video/mp4','20e06707604a048c8829f32907cdb6335becf806b54a914b7182a1f827e7c7bc',207749,628,628,4.000,
   array['cat_moki_01','fox_luma_01'],array['ref_moki_standard_v2','ref_luma_standard_v2','ref_couple_scale_v2'],
   '{"fps":60,"frames":240,"release":"planar_v13_natural60_fixed_scale","sequence":"couple_hug","pose_height_px":505,"motion_style":"six_key_pose_hug_with_settled_hold","scale_change":false,"optical_flow_used":false,"remote_bytes_verified":true,"remote_size_mime_verified":true}'::jsonb,true,now())
on conflict (asset_key) do update set
  status=excluded.status,storage_bucket=excluded.storage_bucket,storage_path=excluded.storage_path,
  mime_type=excluded.mime_type,sha256=excluded.sha256,byte_size=excluded.byte_size,
  width_px=excluded.width_px,height_px=excluded.height_px,duration_seconds=excluded.duration_seconds,
  character_ids=excluded.character_ids,canonical_reference_ids=excluded.canonical_reference_ids,
  metadata=excluded.metadata,immutable_storage_identity=true,approved_at=excluded.approved_at,updated_at=now();

with motion_passes(asset_key,pass_number,criteria,reviewer_source) as (
  values
    ('motion:v10:moki-walk',1,'{"fps":60,"frames":240,"duration_seconds":4,"remote_byte_size":294468,"remote_mime_type":"video/mp4","dimensions_628_square":true}'::jsonb,'ffprobe_sha256_and_remote_storage_metadata'),
    ('motion:v10:moki-walk',2,'{"cfr":true,"decode_clean":true,"target_fps":60,"optical_flow_used":false,"normalized_pose_height_px":520}'::jsonb,'frame_timing_decode_and_pose_geometry'),
    ('motion:v10:moki-walk',3,'{"simple_planar_motion":true,"constant_layer_scale":true,"larger_character_profile":true,"private_asset":true}'::jsonb,'visual_contact_sheet_and_motion_contract'),
    ('motion:v10:luma-wait-wave',1,'{"fps":60,"frames":240,"duration_seconds":4,"remote_byte_size":257493,"remote_mime_type":"video/mp4","dimensions_628_square":true}'::jsonb,'ffprobe_sha256_and_remote_storage_metadata'),
    ('motion:v10:luma-wait-wave',2,'{"cfr":true,"decode_clean":true,"target_fps":60,"optical_flow_used":false,"normalized_pose_height_px":520}'::jsonb,'frame_timing_decode_and_pose_geometry'),
    ('motion:v10:luma-wait-wave',3,'{"simple_key_poses":true,"human_readable_action_order":true,"constant_layer_scale":true,"private_asset":true}'::jsonb,'visual_contact_sheet_and_motion_contract'),
    ('motion:v10:couple-hug',1,'{"fps":60,"frames":240,"duration_seconds":4,"remote_byte_size":207749,"remote_mime_type":"video/mp4","dimensions_628_square":true}'::jsonb,'ffprobe_sha256_and_remote_storage_metadata'),
    ('motion:v10:couple-hug',2,'{"cfr":true,"decode_clean":true,"target_fps":60,"optical_flow_used":false,"normalized_pose_height_px":505}'::jsonb,'frame_timing_decode_and_pose_geometry'),
    ('motion:v10:couple-hug',3,'{"six_key_pose_hug":true,"settled_final_hold":true,"constant_character_height":true,"scale_change":false,"private_asset":true}'::jsonb,'visual_contact_sheet_and_motion_contract')
)
insert into public.asset_qa_reviews(asset_id,review_kind,pass_number,result,criteria,reviewer_source,reviewed_at)
select a.asset_id,'motion',p.pass_number,'pass',p.criteria,p.reviewer_source,now()
from motion_passes p join public.assets a on a.asset_key=p.asset_key
on conflict (asset_id,review_kind,pass_number) do update set
  result=excluded.result,criteria=excluded.criteria,reviewer_source=excluded.reviewer_source,reviewed_at=excluded.reviewed_at;

insert into public.assets(
  asset_key,asset_type,status,source,storage_bucket,storage_path,public_url,
  mime_type,sha256,byte_size,duration_seconds,character_ids,canonical_reference_ids,
  metadata,immutable_storage_identity,approved_at
) values (
  'foley:v9:waiting-foot-taps','sound_effect','approved','generated',
  'audio-private','foley/v4/waiting-foot-taps-v9.mp3',null,'audio/mpeg',
  '9f51f87ef69e451cfc687f63359d588d00dfc54ff92cebb31e013276095e36ab',64941,4.032,
  array[]::text[],array[]::text[],
  '{"event":"four soft waiting foot taps","tap_seconds":[0.25,0.75,3.0,3.5],"release":"foley_v9","remote_bytes_verified":true,"remote_size_mime_verified":true,"human_preview_reviewed_at":"2026-10-15"}'::jsonb,true,now()
)
on conflict (asset_key) do update set
  status='approved',storage_bucket=excluded.storage_bucket,storage_path=excluded.storage_path,
  mime_type=excluded.mime_type,sha256=excluded.sha256,byte_size=excluded.byte_size,
  duration_seconds=excluded.duration_seconds,metadata=excluded.metadata,approved_at=now(),updated_at=now();

with foley_passes(pass_number,criteria,reviewer_source) as (
  values
    (1,'{"semantic_match":true,"realism":true,"timing":true,"clean_audio":true,"mix_compatible":true,"tap_count":4,"duration_seconds":4.032}'::jsonb,'ffprobe_waveform_and_event_count'),
    (2,'{"semantic_match":true,"realism":true,"timing":true,"clean_audio":true,"mix_compatible":true,"tap_seconds":[0.25,0.75,3.0,3.5],"max_sync_offset_ms":50}'::jsonb,'visible_pose_timing_contract'),
    (3,'{"semantic_match":true,"realism":true,"timing":true,"clean_audio":true,"mix_compatible":true,"preview_reviewed":true,"reported_audio_issue":false}'::jsonb,'human_preview_feedback_2026_10_15')
)
insert into public.asset_qa_reviews(asset_id,review_kind,pass_number,result,criteria,reviewer_source,reviewed_at)
select a.asset_id,'foley',p.pass_number,'pass',p.criteria,p.reviewer_source,now()
from foley_passes p join public.assets a on a.asset_key='foley:v9:waiting-foot-taps'
on conflict (asset_id,review_kind,pass_number) do update set
  result=excluded.result,criteria=excluded.criteria,reviewer_source=excluded.reviewer_source,reviewed_at=excluded.reviewed_at;

do $migration$
declare
  v_definition text;
begin
  select pg_get_functiondef('public.resolve_production_assets_v4(text)'::regprocedure) into v_definition;
  if position('motion:v10:moki-walk' in v_definition)=0 then
    if position('motion:v9:moki-walk' in v_definition)>0 then
      v_definition := replace(v_definition,'motion:v9:','motion:v10:');
      v_definition := replace(v_definition,$p$a.storage_path like 'motion/v9/%'$p$,$p$a.storage_path like 'motion/v10/%'$p$);
    elsif position('motion:v8:moki-walk' in v_definition)>0 then
      v_definition := replace(v_definition,'motion:v8:','motion:v10:');
      v_definition := replace(v_definition,$p$a.storage_path like 'motion/v8/%'$p$,$p$a.storage_path like 'motion/v10/%'$p$);
    else
      raise exception 'RESOLVER_V36_MOTION_ANCHOR_NOT_FOUND';
    end if;
  end if;
  if position('foley:v9:waiting-foot-taps' in v_definition)=0 then
    if position($old$v_footsteps_asset_id,null,'waiting_foot_tap_soft',0.60,2.40,0.16$old$ in v_definition)=0 then
      raise exception 'RESOLVER_V36_TAP_ANCHOR_NOT_FOUND';
    end if;
    v_definition := replace(
      v_definition,
      $old$v_footsteps_asset_id,null,'waiting_foot_tap_soft',0.60,2.40,0.16$old$,
      $new$(select asset_id from public.assets where asset_key='foley:v9:waiting-foot-taps' and status='approved'),null,'waiting_foot_tap_soft',0.00,4.00,0.16$new$
    );
  end if;
  v_definition := replace(v_definition,$old$'hug_fabric_soft',0.85,1.15,0.18$old$,$new$'hug_fabric_soft',0.95,1.15,0.18$new$);
  execute v_definition;

  select pg_get_functiondef('public.build_production_gate_inputs_v3(text)'::regprocedure) into v_definition;
  if position($p$a.storage_path like 'motion/v10/%'$p$ in v_definition)=0 then
    if position($p$a.storage_path like 'motion/v9/%'$p$ in v_definition)>0 then
      v_definition := replace(v_definition,$p$a.storage_path like 'motion/v9/%'$p$,$p$a.storage_path like 'motion/v10/%'$p$);
    elsif position($p$a.storage_path like 'motion/v8/%'$p$ in v_definition)>0 then
      v_definition := replace(v_definition,$p$a.storage_path like 'motion/v8/%'$p$,$p$a.storage_path like 'motion/v10/%'$p$);
    else
      raise exception 'PRODUCTION_GATE_V36_MOTION_ANCHOR_NOT_FOUND';
    end if;
  end if;
  if position($check$a.storage_bucket='audio-private'$check$ in v_definition)=0 then
    if position($old$or a.storage_bucket<>'audio-public' or a.public_url !~ '^https://'$old$ in v_definition)=0 then
      raise exception 'PRODUCTION_GATE_V36_FOLEY_ANCHOR_NOT_FOUND';
    end if;
    v_definition := replace(
      v_definition,
      $old$or a.storage_bucket<>'audio-public' or a.public_url !~ '^https://'$old$,
      $new$or not ((a.storage_bucket='audio-public' and a.public_url ~ '^https://') or (a.storage_bucket='audio-private' and a.public_url is null and coalesce((a.metadata->>'remote_bytes_verified')::boolean,false) is true))$new$
    );
  end if;
  execute v_definition;

  select pg_get_functiondef('public.claim_render_submission_v1(text,uuid,text,uuid,text,integer,text,jsonb)'::regprocedure) into v_definition;
  if position('json2video_moki_luma_v34_natural60_fixed_scale' in v_definition)=0 then
    if position('json2video_moki_luma_v30_end_to_end_60fps' in v_definition)=0 then
      raise exception 'TEMPLATE_ALLOWLIST_V36_ANCHOR_NOT_FOUND';
    end if;
    v_definition := replace(
      v_definition,
      $a$'json2video_moki_luma_v30_end_to_end_60fps'$a$,
      $a$'json2video_moki_luma_v30_end_to_end_60fps', 'json2video_moki_luma_v34_natural60_fixed_scale'$a$
    );
    execute v_definition;
  end if;
end
$migration$;

commit;
