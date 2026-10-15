begin;

insert into public.assets(
  asset_key,asset_type,status,source,storage_bucket,storage_path,public_url,
  mime_type,sha256,byte_size,width_px,height_px,duration_seconds,
  character_ids,canonical_reference_ids,metadata,immutable_storage_identity,approved_at
) values
  ('motion:v11:moki-walk','motion_clip','approved','generated','assets-private','motion/v11/moki-walk.mp4',null,
   'video/mp4','8b01c4d1a06f1ce1fb29c5fd5f19f8f55829773e8b8bcbba26d768bcb82f5d0a',718423,778,778,4.000,
   array['cat_moki_01'],array['ref_moki_standard_v2'],
   '{"fps":60,"frames":240,"release":"planar_v14_crisp_opaque_lower_text","native_delivery_size_px":778,"pose_height_px":644,"crf":10,"optical_flow_used":false,"fully_opaque_character_matte":true,"remote_bytes_verified":true,"remote_size_mime_verified":true}'::jsonb,true,now()),
  ('motion:v11:luma-wait-wave','motion_clip','approved','generated','assets-private','motion/v11/luma-wait-wave.mp4',null,
   'video/mp4','d19165a75d80ae06e0fda9291cc5519b8cdfa27854b9f09d03a82397d9e4f03a',571008,778,778,4.000,
   array['fox_luma_01'],array['ref_luma_standard_v2'],
   '{"fps":60,"frames":240,"release":"planar_v14_crisp_opaque_lower_text","native_delivery_size_px":778,"pose_height_px":644,"crf":10,"motion_style":"simple_key_poses_with_holds","optical_flow_used":false,"fully_opaque_character_matte":true,"remote_bytes_verified":true,"remote_size_mime_verified":true}'::jsonb,true,now()),
  ('motion:v11:couple-hug','motion_clip','approved','generated','assets-private','motion/v11/couple-hug.mp4',null,
   'video/mp4','f763273a61a0838c6eb980dc9e3a401f14b739e964324f7455390978411459d0',501315,778,778,4.000,
   array['cat_moki_01','fox_luma_01'],array['ref_moki_standard_v2','ref_luma_standard_v2','ref_couple_scale_v2'],
   '{"fps":60,"frames":240,"release":"planar_v14_crisp_opaque_lower_text","native_delivery_size_px":778,"pose_height_px":625,"crf":10,"motion_style":"six_key_pose_hug_with_settled_hold","scale_change":false,"optical_flow_used":false,"fully_opaque_character_matte":true,"remote_bytes_verified":true,"remote_size_mime_verified":true}'::jsonb,true,now())
on conflict (asset_key) do update set
  status=excluded.status,storage_bucket=excluded.storage_bucket,storage_path=excluded.storage_path,
  mime_type=excluded.mime_type,sha256=excluded.sha256,byte_size=excluded.byte_size,
  width_px=excluded.width_px,height_px=excluded.height_px,duration_seconds=excluded.duration_seconds,
  character_ids=excluded.character_ids,canonical_reference_ids=excluded.canonical_reference_ids,
  metadata=excluded.metadata,immutable_storage_identity=true,approved_at=excluded.approved_at,updated_at=now();

with motion_passes(asset_key,pass_number,criteria,reviewer_source) as (
  values
    ('motion:v11:moki-walk',1,'{"fps":60,"frames":240,"duration_seconds":4,"dimensions_778_square":true,"decode_clean":true}'::jsonb,'ffprobe_and_full_decode'),
    ('motion:v11:moki-walk',2,'{"native_delivery_size_px":778,"no_upscale_in_renderer":true,"crf":10,"sharp_contours":true}'::jsonb,'native_resolution_and_visual_edge_review'),
    ('motion:v11:moki-walk',3,'{"hard_chroma_matte":true,"chroma_blend":0,"constant_layer_scale":true,"private_asset":true}'::jsonb,'composited_visual_contract'),
    ('motion:v11:luma-wait-wave',1,'{"fps":60,"frames":240,"duration_seconds":4,"dimensions_778_square":true,"decode_clean":true}'::jsonb,'ffprobe_and_full_decode'),
    ('motion:v11:luma-wait-wave',2,'{"native_delivery_size_px":778,"white_fur_opaque":true,"no_global_opacity":true,"crf":10}'::jsonb,'alpha_matte_and_visual_review'),
    ('motion:v11:luma-wait-wave',3,'{"hard_chroma_matte":true,"chroma_blend":0,"fully_opaque_character_matte":true,"private_asset":true}'::jsonb,'composited_visual_contract'),
    ('motion:v11:couple-hug',1,'{"fps":60,"frames":240,"duration_seconds":4,"dimensions_778_square":true,"decode_clean":true}'::jsonb,'ffprobe_and_full_decode'),
    ('motion:v11:couple-hug',2,'{"native_delivery_size_px":778,"constant_character_height":true,"scale_change":false,"crf":10}'::jsonb,'native_resolution_and_pose_geometry'),
    ('motion:v11:couple-hug',3,'{"hard_chroma_matte":true,"chroma_blend":0,"fully_opaque_character_matte":true,"private_asset":true}'::jsonb,'composited_visual_contract')
)
insert into public.asset_qa_reviews(asset_id,review_kind,pass_number,result,criteria,reviewer_source,reviewed_at)
select a.asset_id,'motion',p.pass_number,'pass',p.criteria,p.reviewer_source,now()
from motion_passes p join public.assets a on a.asset_key=p.asset_key
on conflict (asset_id,review_kind,pass_number) do update set
  result=excluded.result,criteria=excluded.criteria,reviewer_source=excluded.reviewer_source,reviewed_at=excluded.reviewed_at;

do $migration$
declare
  v_definition text;
begin
  select pg_get_functiondef('public.resolve_production_assets_v4(text)'::regprocedure) into v_definition;
  if position('motion:v11:moki-walk' in v_definition)=0 then
    if position('motion:v10:moki-walk' in v_definition)=0 then
      raise exception 'RESOLVER_V37_MOTION_ANCHOR_NOT_FOUND';
    end if;
    v_definition := replace(v_definition,'motion:v10:','motion:v11:');
    v_definition := replace(v_definition,$p$a.storage_path like 'motion/v10/%'$p$,$p$a.storage_path like 'motion/v11/%'$p$);
    execute v_definition;
  end if;

  select pg_get_functiondef('public.build_production_gate_inputs_v3(text)'::regprocedure) into v_definition;
  if position($p$a.storage_path like 'motion/v11/%'$p$ in v_definition)=0 then
    if position($p$a.storage_path like 'motion/v10/%'$p$ in v_definition)=0 then
      raise exception 'PRODUCTION_GATE_V37_MOTION_ANCHOR_NOT_FOUND';
    end if;
    v_definition := replace(v_definition,$p$a.storage_path like 'motion/v10/%'$p$,$p$a.storage_path like 'motion/v11/%'$p$);
    execute v_definition;
  end if;

  select pg_get_functiondef('public.claim_render_submission_v1(text,uuid,text,uuid,text,integer,text,jsonb)'::regprocedure) into v_definition;
  if position('json2video_moki_luma_v35_crisp_opaque_lower_text' in v_definition)=0 then
    if position('json2video_moki_luma_v34_natural60_fixed_scale' in v_definition)=0 then
      raise exception 'TEMPLATE_ALLOWLIST_V37_ANCHOR_NOT_FOUND';
    end if;
    v_definition := replace(
      v_definition,
      $a$'json2video_moki_luma_v34_natural60_fixed_scale'$a$,
      $a$'json2video_moki_luma_v34_natural60_fixed_scale', 'json2video_moki_luma_v35_crisp_opaque_lower_text'$a$
    );
    execute v_definition;
  end if;
end
$migration$;

commit;
