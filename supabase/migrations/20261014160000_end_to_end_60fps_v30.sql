begin;

insert into public.assets(
  asset_key,asset_type,status,source,storage_bucket,storage_path,public_url,mime_type,
  sha256,byte_size,width_px,height_px,duration_seconds,character_ids,canonical_reference_ids,
  metadata,immutable_storage_identity,approved_at
) values
(
  'motion:v8:moki-walk','motion_clip','approved','generated','assets-private',
  'motion/v8/moki-walk.mp4',null,'video/mp4',
  '703b9c743aa32a043340179a6bb34aa2faf422ca1d2c4096270918534b1c30cc',267079,
  628,628,4,array['cat_moki_01'],array['ref_moki_standard_v2'],
  '{"fps":60,"frames":240,"source_fps":30,"conversion":"cfr_frame_duplication_no_optical_flow","release":"planar_v11_end_to_end_60fps","sequence":"moki_walk","access":"private_signed_url","remote_bytes_verified":true,"remote_size_mime_verified":true}'::jsonb,
  true,now()
),
(
  'motion:v8:luma-wait-wave','motion_clip','approved','generated','assets-private',
  'motion/v8/luma-wait-wave.mp4',null,'video/mp4',
  'eb1ad58bcb0181bf7d23651cbe4fb8a8f12bf209323472dd4e81c4d0a87b83c4',745535,
  628,628,4,array['fox_luma_01'],array['ref_luma_standard_v2'],
  '{"fps":60,"frames":240,"source_fps":30,"conversion":"cfr_frame_duplication_no_optical_flow","release":"planar_v11_end_to_end_60fps","sequence":"luma_wait_wave","access":"private_signed_url","remote_bytes_verified":true,"remote_size_mime_verified":true}'::jsonb,
  true,now()
),
(
  'motion:v8:couple-hug','motion_clip','approved','generated','assets-private',
  'motion/v8/couple-hug.mp4',null,'video/mp4',
  'd7edbf847fe486b17157a6c05acab77ad044fa8bafb9b53d9fea073e6ed0bc0b',617645,
  628,628,4,array['cat_moki_01','fox_luma_01'],
  array['ref_moki_standard_v2','ref_luma_standard_v2','ref_couple_scale_v2'],
  '{"fps":60,"frames":240,"source_fps":30,"conversion":"cfr_frame_duplication_no_optical_flow","release":"planar_v11_end_to_end_60fps","sequence":"couple_hug","access":"private_signed_url","remote_bytes_verified":true,"remote_size_mime_verified":true}'::jsonb,
  true,now()
)
on conflict (asset_key) do update set
  status=excluded.status,storage_bucket=excluded.storage_bucket,storage_path=excluded.storage_path,
  public_url=null,mime_type=excluded.mime_type,sha256=excluded.sha256,byte_size=excluded.byte_size,
  width_px=excluded.width_px,height_px=excluded.height_px,duration_seconds=excluded.duration_seconds,
  character_ids=excluded.character_ids,canonical_reference_ids=excluded.canonical_reference_ids,
  metadata=excluded.metadata,immutable_storage_identity=true,approved_at=excluded.approved_at,
  archived_at=null,updated_at=now();

insert into public.asset_qa_reviews(
  asset_id,review_kind,pass_number,result,criteria,reviewer_source,provider_response_id,reviewed_at
)
select a.asset_id,'motion',p.pass_number,'pass',
  case p.pass_number
    when 1 then jsonb_build_object(
      'validation_dimension','container_and_remote_integrity','fps',60,'frames',240,
      'duration_seconds',4,'dimensions_628_square',true,'remote_byte_size',a.byte_size,
      'remote_mime_type','video/mp4','source_sha256',a.sha256)
    when 2 then jsonb_build_object(
      'validation_dimension','sharpness_preserving_conversion','source_fps',30,'target_fps',60,
      'optical_flow_used',false,'cfr',true,'ssim_downsampled_vs_approved_source',
      case a.asset_key
        when 'motion:v8:moki-walk' then 0.998610
        when 'motion:v8:luma-wait-wave' then 0.997597
        else 0.997543
      end)
    else jsonb_build_object(
      'validation_dimension','end_to_end_motion_contract','private_signed_asset',true,
      'single_play_four_seconds',true,'canonical_character_consistency_inherited_from_approved_source',true,
      'no_new_interpolated_motion_artifacts',true)
  end,
  case p.pass_number
    when 1 then 'ffprobe_sha256_and_remote_storage_metadata'
    when 2 then 'frame_timing_and_ssim_regression'
    else 'approved_source_visual_contract_and_60fps_pipeline_gate'
  end,
  'motion-v8-60fps-20261014',now()
from public.assets a
cross join (values (1::smallint),(2::smallint),(3::smallint)) p(pass_number)
where a.asset_key in ('motion:v8:moki-walk','motion:v8:luma-wait-wave','motion:v8:couple-hug')
on conflict (asset_id,review_kind,pass_number) do update set
  result=excluded.result,criteria=excluded.criteria,reviewer_source=excluded.reviewer_source,
  provider_response_id=excluded.provider_response_id,reviewed_at=excluded.reviewed_at;

do $migration$
declare
  v_definition text;
begin
  select pg_get_functiondef('public.resolve_production_assets_v4(text)'::regprocedure) into v_definition;
  if position('motion:v8:moki-walk' in v_definition)=0 then
    if position('motion:v6:moki-walk' in v_definition)=0
       or position('motion:v6:luma-wait-wave' in v_definition)=0
       or position('motion:v6:couple-hug' in v_definition)=0
       or position('motion/v6/%' in v_definition)=0 then
      raise exception 'EXPECTED_V6_MOTION_RESOLVER_ANCHOR_NOT_FOUND';
    end if;
    v_definition := replace(v_definition, 'motion:v6:moki-walk', 'motion:v8:moki-walk');
    v_definition := replace(v_definition, 'motion:v6:luma-wait-wave', 'motion:v8:luma-wait-wave');
    v_definition := replace(v_definition, 'motion:v6:couple-hug', 'motion:v8:couple-hug');
    v_definition := replace(v_definition, 'motion/v6/%', 'motion/v8/%');
    v_definition := replace(v_definition, '''contract_version'', ''8.0''', '''contract_version'', ''13.0''');
    execute v_definition;
  end if;
end
$migration$;

do $migration$
declare
  v_definition text;
  v_anchor text := $anchor$'json2video_moki_luma_v29_five_profile_rotation'$anchor$;
  v_replacement text := $replacement$'json2video_moki_luma_v29_five_profile_rotation', 'json2video_moki_luma_v30_end_to_end_60fps'$replacement$;
begin
  select pg_get_functiondef('public.claim_render_submission_v1(text,uuid,text,uuid,text,integer,text,jsonb)'::regprocedure)
    into v_definition;
  if position('json2video_moki_luma_v30_end_to_end_60fps' in v_definition)=0 then
    if position(v_anchor in v_definition)=0 then raise exception 'EXPECTED_TEMPLATE_ALLOWLIST_ANCHOR_NOT_FOUND'; end if;
    execute replace(v_definition,v_anchor,v_replacement);
  end if;
end
$migration$;

commit;
