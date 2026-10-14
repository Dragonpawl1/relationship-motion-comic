begin;

-- Register the crisp, native-CFR motion sources. These clips contain no
-- optical-flow interpolation; repeated source poses are encoded at 60 FPS.
insert into public.assets(
  asset_key,asset_type,status,source,storage_bucket,storage_path,public_url,
  mime_type,sha256,byte_size,width_px,height_px,duration_seconds,
  character_ids,canonical_reference_ids,metadata,immutable_storage_identity,approved_at
) values
  ('motion:v9:moki-walk','motion_clip','approved','generated','assets-private','motion/v9/moki-walk.mp4',null,
   'video/mp4','75ba7d16a8a1d53064390f01a64bd4a5323d73b7b1f1d21adc760f7711567cd1',261143,628,628,4.000,
   array['cat_moki_01'],array['ref_moki_standard_v2'],
   '{"fps":60,"frames":240,"release":"planar_v12_crisp60","sequence":"moki_walk","conversion":"cfr_frame_duplication_no_optical_flow","remote_bytes_verified":true,"remote_size_mime_verified":true}'::jsonb,true,now()),
  ('motion:v9:luma-wait-wave','motion_clip','approved','generated','assets-private','motion/v9/luma-wait-wave.mp4',null,
   'video/mp4','53d96cc0d34f28f92caa73bc68b04b1c490350ebe43960cf34c330d17c194d0f',295712,628,628,4.000,
   array['fox_luma_01'],array['ref_luma_standard_v2'],
   '{"fps":60,"frames":240,"release":"planar_v12_crisp60","sequence":"luma_wait_wave","conversion":"crisp_pose_hold_no_optical_flow","source_fps":4,"remote_bytes_verified":true,"remote_size_mime_verified":true}'::jsonb,true,now()),
  ('motion:v9:couple-hug','motion_clip','approved','generated','assets-private','motion/v9/couple-hug.mp4',null,
   'video/mp4','44c1e0e2f976a8ff536aefa695c8ef64ad7e6f1d9959e292a87c1fb6e0b931a5',272635,628,628,4.000,
   array['cat_moki_01','fox_luma_01'],array['ref_moki_standard_v2','ref_luma_standard_v2','ref_couple_scale_v2'],
   '{"fps":60,"frames":240,"release":"planar_v12_crisp60","sequence":"couple_hug","conversion":"crisp_pose_hold_no_optical_flow","source_fps":4,"remote_bytes_verified":true,"remote_size_mime_verified":true}'::jsonb,true,now())
on conflict (asset_key) do update set
  status=excluded.status,storage_bucket=excluded.storage_bucket,storage_path=excluded.storage_path,
  mime_type=excluded.mime_type,sha256=excluded.sha256,byte_size=excluded.byte_size,
  width_px=excluded.width_px,height_px=excluded.height_px,duration_seconds=excluded.duration_seconds,
  character_ids=excluded.character_ids,canonical_reference_ids=excluded.canonical_reference_ids,
  metadata=excluded.metadata,immutable_storage_identity=true,approved_at=excluded.approved_at,updated_at=now();

with motion_passes(asset_key,pass_number,criteria,reviewer_source) as (
  values
    ('motion:v9:moki-walk',1,'{"fps":60,"frames":240,"duration_seconds":4,"remote_byte_size":261143,"remote_mime_type":"video/mp4","dimensions_628_square":true,"validation_dimension":"container_and_remote_integrity"}'::jsonb,'ffprobe_sha256_and_remote_storage_metadata'),
    ('motion:v9:moki-walk',2,'{"cfr":true,"target_fps":60,"optical_flow_used":false,"decode_clean":true,"validation_dimension":"frame_timing_and_decode"}'::jsonb,'ffprobe_frame_timing_and_full_decode'),
    ('motion:v9:moki-walk',3,'{"private_signed_asset":true,"single_play_four_seconds":true,"no_interpolated_motion_artifacts":true,"validation_dimension":"visual_contact_sheet_and_motion_contract"}'::jsonb,'visual_contact_sheet_and_contract_review'),
    ('motion:v9:luma-wait-wave',1,'{"fps":60,"frames":240,"duration_seconds":4,"remote_byte_size":295712,"remote_mime_type":"video/mp4","dimensions_628_square":true,"validation_dimension":"container_and_remote_integrity"}'::jsonb,'ffprobe_sha256_and_remote_storage_metadata'),
    ('motion:v9:luma-wait-wave',2,'{"cfr":true,"source_fps":4,"target_fps":60,"optical_flow_used":false,"decode_clean":true,"validation_dimension":"frame_timing_and_decode"}'::jsonb,'ffprobe_frame_timing_and_full_decode'),
    ('motion:v9:luma-wait-wave',3,'{"private_signed_asset":true,"single_play_four_seconds":true,"no_interpolated_motion_artifacts":true,"validation_dimension":"visual_contact_sheet_and_motion_contract"}'::jsonb,'visual_contact_sheet_and_contract_review'),
    ('motion:v9:couple-hug',1,'{"fps":60,"frames":240,"duration_seconds":4,"remote_byte_size":272635,"remote_mime_type":"video/mp4","dimensions_628_square":true,"validation_dimension":"container_and_remote_integrity"}'::jsonb,'ffprobe_sha256_and_remote_storage_metadata'),
    ('motion:v9:couple-hug',2,'{"cfr":true,"source_fps":4,"target_fps":60,"optical_flow_used":false,"decode_clean":true,"validation_dimension":"frame_timing_and_decode"}'::jsonb,'ffprobe_frame_timing_and_full_decode'),
    ('motion:v9:couple-hug',3,'{"private_signed_asset":true,"single_play_four_seconds":true,"no_interpolated_motion_artifacts":true,"validation_dimension":"visual_contact_sheet_and_motion_contract"}'::jsonb,'visual_contact_sheet_and_contract_review')
)
insert into public.asset_qa_reviews(asset_id,review_kind,pass_number,result,criteria,reviewer_source,reviewed_at)
select a.asset_id,'motion',p.pass_number,'pass',p.criteria,p.reviewer_source,now()
from motion_passes p join public.assets a on a.asset_key=p.asset_key
on conflict (asset_id,review_kind,pass_number) do update set
  result=excluded.result,criteria=excluded.criteria,reviewer_source=excluded.reviewer_source,reviewed_at=excluded.reviewed_at;

-- The dedicated tap source is uploaded and registered, but deliberately not
-- approved until the human audio review of the local preview is complete.
insert into public.assets(
  asset_key,asset_type,status,source,storage_bucket,storage_path,public_url,
  mime_type,sha256,byte_size,duration_seconds,character_ids,canonical_reference_ids,
  metadata,immutable_storage_identity
) values (
  'foley:v9:waiting-foot-taps','sound_effect','validation_pending','generated',
  'audio-private','foley/v4/waiting-foot-taps-v9.mp3',null,'audio/mpeg',
  '9f51f87ef69e451cfc687f63359d588d00dfc54ff92cebb31e013276095e36ab',64941,4.032,
  array[]::text[],array[]::text[],
  '{"event":"four soft waiting foot taps","tap_seconds":[0.25,0.75,3.0,3.5],"release":"foley_v9","remote_bytes_verified":true,"remote_size_mime_verified":true,"human_listening_qa":"pending"}'::jsonb,true
)
on conflict (asset_key) do update set
  status='validation_pending',storage_bucket=excluded.storage_bucket,storage_path=excluded.storage_path,
  mime_type=excluded.mime_type,sha256=excluded.sha256,byte_size=excluded.byte_size,
  duration_seconds=excluded.duration_seconds,metadata=excluded.metadata,approved_at=null,updated_at=now();

do $migration$
declare
  v_definition text;
begin
  select pg_get_functiondef('public.resolve_production_assets_v4(text)'::regprocedure) into v_definition;
  if position('motion:v9:moki-walk' in v_definition)=0 then
    if position('motion:v8:moki-walk' in v_definition)=0 or position($p$a.storage_path like 'motion/v8/%'$p$ in v_definition)=0 then
      raise exception 'RESOLVER_V35_ANCHOR_NOT_FOUND';
    end if;
    v_definition := replace(v_definition,'motion:v8:','motion:v9:');
    v_definition := replace(v_definition,$p$a.storage_path like 'motion/v8/%'$p$,$p$a.storage_path like 'motion/v9/%'$p$);
    execute v_definition;
  end if;

  select pg_get_functiondef('public.build_production_gate_inputs_v3(text)'::regprocedure) into v_definition;
  if position($p$a.storage_path like 'motion/v9/%'$p$ in v_definition)=0 then
    if position($p$a.storage_path like 'motion/v8/%'$p$ in v_definition)=0 then
      raise exception 'PRODUCTION_GATE_V35_ANCHOR_NOT_FOUND';
    end if;
    v_definition := replace(v_definition,$p$a.storage_path like 'motion/v8/%'$p$,$p$a.storage_path like 'motion/v9/%'$p$);
    execute v_definition;
  end if;

  select pg_get_functiondef('public.claim_render_submission_v1(text,uuid,text,uuid,text,integer,text,jsonb)'::regprocedure) into v_definition;
  if position('json2video_moki_luma_v33_crisp60_collisionfree_text' in v_definition)=0 then
    if position('json2video_moki_luma_v30_end_to_end_60fps' in v_definition)=0 then
      raise exception 'TEMPLATE_ALLOWLIST_V35_ANCHOR_NOT_FOUND';
    end if;
    v_definition := replace(
      v_definition,
      $a$'json2video_moki_luma_v30_end_to_end_60fps'$a$,
      $a$'json2video_moki_luma_v30_end_to_end_60fps', 'json2video_moki_luma_v33_crisp60_collisionfree_text'$a$
    );
    execute v_definition;
  end if;
end
$migration$;

commit;
