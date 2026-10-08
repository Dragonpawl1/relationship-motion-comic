begin;

alter table public.assets drop constraint if exists assets_storage_bucket_ck;
alter table public.assets add constraint assets_storage_bucket_ck check (
  storage_bucket is null or storage_bucket in (
    'assets-public','audio-public','renders-public',
    'assets-private','audio-private','renders-private'
  )
);

alter table public.assets drop constraint if exists assets_storage_type_ck;
alter table public.assets add constraint assets_storage_type_ck check (
  storage_bucket is null
  or (asset_type in ('canonical_character','canonical_couple','scene_image','overlay_template','motion_clip')
      and storage_bucket in ('assets-public','assets-private'))
  or (asset_type in ('background_audio','sound_effect')
      and storage_bucket in ('audio-public','audio-private'))
  or (asset_type='render_video' and storage_bucket in ('renders-public','renders-private'))
);

insert into public.assets(
  asset_key,asset_type,status,source,storage_bucket,storage_path,public_url,mime_type,
  sha256,byte_size,width_px,height_px,duration_seconds,character_ids,canonical_reference_ids,
  metadata,immutable_storage_identity,approved_at
) values
  ('motion:v6:moki-walk','motion_clip','approved','generated','assets-private','motion/v6/moki-walk.mp4',null,'video/mp4','81e825acf479672c3d20a309c6975a82555b5c36d15037f38f9c9c1c871ac1b9',266498,628,628,4,array['cat_moki_01'],array['ref_moki_standard_v2'],'{"fps":30,"frames":120,"release":"planar_v8_private","sequence":"moki_walk","access":"private_signed_url","remote_bytes_verified":true}'::jsonb,true,now()),
  ('motion:v6:luma-wait-wave','motion_clip','approved','generated','assets-private','motion/v6/luma-wait-wave.mp4',null,'video/mp4','c9835ec3a49431a48dc035669e9cdce8dcad7a61524234056c4afa1851fe9e18',280953,628,628,4,array['fox_luma_01'],array['ref_luma_standard_v2'],'{"fps":30,"frames":120,"release":"planar_v8_private","sequence":"luma_wait_wave","access":"private_signed_url","remote_bytes_verified":true}'::jsonb,true,now()),
  ('motion:v6:couple-hug','motion_clip','approved','generated','assets-private','motion/v6/couple-hug.mp4',null,'video/mp4','ea089e3be0eaa53889b90c264fb485ea96045b10b045ed41e0778d9173a7d65c',274355,628,628,4,array['cat_moki_01','fox_luma_01'],array['ref_moki_standard_v2','ref_luma_standard_v2','ref_couple_scale_v2'],'{"fps":30,"frames":120,"release":"planar_v8_private","sequence":"couple_hug","access":"private_signed_url","remote_bytes_verified":true}'::jsonb,true,now()),
  ('music:v5:soft-lofi-piano-mastered-cc0','background_audio','approved','manual_upload','audio-private','music/v5/soft-lofi-piano-mastered-cc0.mp3',null,'audio/mpeg','1e11ccfbb6ef08c8a29515ce4e8dc77e057fcf3d8fd339625e9bd22ad27f11a1',971757,null,null,40.464,'{}','{}','{"release":"planar_v8_private","license":"CC0","source_url":"https://freesound.org/people/holizna/sounds/629176/","integrated_lufs":-14.7,"true_peak_dbtp":-1.3,"access":"private_signed_url","remote_bytes_verified":true}'::jsonb,true,now())
on conflict (asset_key) do nothing;

insert into public.asset_qa_reviews(asset_id,review_kind,pass_number,result,criteria,reviewer_source,provider_response_id)
select a.asset_id,'motion',p.pass_number,'pass',
  case p.pass_number
    when 1 then jsonb_build_object('validation_dimension','remote_integrity','frames',120,'fps',30,'duration_seconds',4,'dimensions_628_square',true,'sha256_verified',true,'byte_size_verified',true)
    when 2 then jsonb_build_object('validation_dimension','registration_geometry','safe_frame',true,'stable_end',true,'ghosting',false,'registration','pass')
    else jsonb_build_object('validation_dimension','visual_contract','canonical_character_consistency',true,'outfit_consistency',true,'tail_and_anatomy_consistency',true)
  end,
  case p.pass_number when 1 then 'remote_byte_frame_integrity' when 2 then 'registration_geometry_review' else 'canonical_visual_contract_review' end,
  'private-assets-v8-20261008'
from public.assets a
cross join (values (1::smallint),(2::smallint),(3::smallint)) p(pass_number)
where a.asset_key in ('motion:v6:moki-walk','motion:v6:luma-wait-wave','motion:v6:couple-hug')
on conflict (asset_id,review_kind,pass_number) do nothing;

insert into public.asset_qa_reviews(asset_id,review_kind,pass_number,result,criteria,reviewer_source,provider_response_id)
select a.asset_id,'foley',p.pass_number,'pass',
  case p.pass_number
    when 1 then jsonb_build_object('validation_dimension','background_music_provenance','license','CC0','remote_bytes_verified',true,'sha256_verified',true)
    when 2 then jsonb_build_object('validation_dimension','background_music_mastering','integrated_lufs',-14.7,'true_peak_dbtp',-1.3)
    else jsonb_build_object('validation_dimension','full_mix_compatibility','mix_integrated_lufs',-15.7,'mix_true_peak_dbtp',-2.1,'duration_seconds',12)
  end,
  case p.pass_number when 1 then 'source_and_remote_integrity' when 2 then 'mastering_analysis' else 'production_mix_analysis' end,
  'private-assets-v8-20261008'
from public.assets a
cross join (values (1::smallint),(2::smallint),(3::smallint)) p(pass_number)
where a.asset_key='music:v5:soft-lofi-piano-mastered-cc0'
on conflict (asset_id,review_kind,pass_number) do nothing;

commit;
