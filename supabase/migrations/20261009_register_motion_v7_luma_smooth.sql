begin;

insert into public.assets(
  asset_key,asset_type,status,source,storage_bucket,storage_path,public_url,mime_type,
  sha256,byte_size,width_px,height_px,duration_seconds,character_ids,canonical_reference_ids,
  metadata,immutable_storage_identity,approved_at
) values (
  'motion:v7:luma-wait-wave','motion_clip','approved','generated','assets-private',
  'motion/v7/luma-wait-wave.mp4',null,'video/mp4',
  'bc991829b1c03a090a8a305a613b38296a5db3f21d4052d3d79a633c43d8b7e9',737714,
  628,628,4,array['fox_luma_01'],array['ref_luma_standard_v2'],
  '{"fps":30,"frames":120,"release":"planar_v10_smooth_motion","sequence":"luma_wait_wave","access":"private_signed_url","remote_size_mime_verified":true,"active_motion_seconds":3.766667,"motion_coverage":0.941667,"final_hold_seconds":0.233333}'::jsonb,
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
    when 1 then jsonb_build_object('validation_dimension','container_and_upload_integrity','frames',120,'fps',30,'duration_seconds',4,'dimensions_628_square',true,'remote_byte_size',737714,'remote_mime_type','video/mp4','source_sha256','bc991829b1c03a090a8a305a613b38296a5db3f21d4052d3d79a633c43d8b7e9')
    when 2 then jsonb_build_object('validation_dimension','motion_continuity','active_motion_seconds',3.766667,'motion_coverage',0.941667,'minimum_motion_coverage',0.70,'final_hold_seconds',0.233333)
    else jsonb_build_object('validation_dimension','visual_contract','foot_tap_readable',true,'wave_readable',true,'tail_motion_readable',true,'canonical_character_consistency',true)
  end,
  case p.pass_number when 1 then 'ffprobe_and_remote_storage_metadata' when 2 then 'freezedetect_motion_analysis' else 'contact_sheet_visual_review' end,
  'motion-v7-smooth-20261009',now()
from public.assets a
cross join (values (1::smallint),(2::smallint),(3::smallint)) p(pass_number)
where a.asset_key='motion:v7:luma-wait-wave'
on conflict (asset_id,review_kind,pass_number) do update set
  result=excluded.result,criteria=excluded.criteria,reviewer_source=excluded.reviewer_source,
  provider_response_id=excluded.provider_response_id,reviewed_at=excluded.reviewed_at;

commit;
