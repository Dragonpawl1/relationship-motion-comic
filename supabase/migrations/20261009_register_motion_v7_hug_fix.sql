begin;

insert into public.assets(
  asset_key,asset_type,status,source,storage_bucket,storage_path,public_url,mime_type,
  sha256,byte_size,width_px,height_px,duration_seconds,character_ids,canonical_reference_ids,
  metadata,immutable_storage_identity,approved_at
) values (
  'motion:v7:couple-hug','motion_clip','approved','generated','assets-private',
  'motion/v7/couple-hug.mp4',null,'video/mp4',
  '054fe726079d9e67eea081dade3b7283bc1cb0cae0f18fb6f240dc29a350076a',607929,
  628,628,4,array['cat_moki_01','fox_luma_01'],
  array['ref_moki_standard_v2','ref_luma_standard_v2','ref_couple_scale_v2'],
  '{"fps":30,"frames":120,"release":"planar_v9_motion_fix","sequence":"couple_hug","access":"private_signed_url","remote_size_mime_verified":true,"active_motion_seconds":3.233333,"motion_coverage":0.808333,"detached_fragment":false,"final_hold_seconds":0.766667,"upload_execution_id":"7f992e755c324bd8b044fe3f719fb5de"}'::jsonb,
  true,now()
)
on conflict (asset_key) do update set
  status=excluded.status,storage_bucket=excluded.storage_bucket,storage_path=excluded.storage_path,
  public_url=null,mime_type=excluded.mime_type,sha256=excluded.sha256,byte_size=excluded.byte_size,
  width_px=excluded.width_px,height_px=excluded.height_px,duration_seconds=excluded.duration_seconds,
  metadata=excluded.metadata,immutable_storage_identity=true,approved_at=excluded.approved_at,
  archived_at=null,updated_at=now();

insert into public.asset_qa_reviews(
  asset_id,review_kind,pass_number,result,criteria,reviewer_source,provider_response_id,reviewed_at
)
select a.asset_id,'motion',p.pass_number,'pass',
  case p.pass_number
    when 1 then jsonb_build_object(
      'validation_dimension','container_and_upload_integrity','frames',120,'fps',30,
      'duration_seconds',4,'dimensions_628_square',true,'remote_byte_size',607929,
      'remote_mime_type','video/mp4','source_sha256','054fe726079d9e67eea081dade3b7283bc1cb0cae0f18fb6f240dc29a350076a')
    when 2 then jsonb_build_object(
      'validation_dimension','motion_continuity','active_motion_seconds',3.233333,
      'motion_coverage',0.808333,'minimum_motion_coverage',0.70,'final_hold_seconds',0.766667)
    else jsonb_build_object(
      'validation_dimension','visual_contract','detached_fragment',false,'opening_separation',true,
      'approach_readable',true,'completed_hug',true,'canonical_character_consistency',true)
  end,
  case p.pass_number
    when 1 then 'ffprobe_and_remote_storage_metadata'
    when 2 then 'freezedetect_motion_analysis'
    else 'contact_sheet_visual_review'
  end,
  'motion-v7-fix-20261009',now()
from public.assets a
cross join (values (1::smallint),(2::smallint),(3::smallint)) p(pass_number)
where a.asset_key='motion:v7:couple-hug'
on conflict (asset_id,review_kind,pass_number) do update set
  result=excluded.result,criteria=excluded.criteria,reviewer_source=excluded.reviewer_source,
  provider_response_id=excluded.provider_response_id,reviewed_at=excluded.reviewed_at;

commit;
