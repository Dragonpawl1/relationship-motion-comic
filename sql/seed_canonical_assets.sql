-- Moki & Luma – WP07 Canonical Asset Registry Seed
-- Status: ready_to_apply_after_schema
-- Version: 1.0
-- Last updated: 2026-07-13
--
-- Apply after sql/schema.sql.
-- This script registers the already approved and storage-verified canonical assets.

begin;

insert into public.assets (
  asset_id,
  asset_key,
  asset_type,
  status,
  source,
  canonical_reference_id,
  storage_bucket,
  storage_path,
  mime_type,
  sha256,
  character_ids,
  canonical_reference_ids,
  metadata,
  approved_at
)
values
  (
    '00000000-0000-4000-8000-000000000101'::uuid,
    'ref_moki_standard_v2',
    'canonical_character',
    'approved',
    'canonical_upload',
    'ref_moki_standard_v2',
    'assets-public',
    'canonical/moki/moki_standard_reference_v2.png',
    'image/png',
    '3817a51adb22c29dc84826e6544fd1c0b395109b9a91fe2b858df15ae81db4a5',
    array['cat_moki_01'],
    array['ref_moki_standard_v2'],
    jsonb_build_object(
      'style_id', 'plain_chubby_comic_v2',
      'reference_type', 'full_body_four_view_turnaround',
      'storage_verification', 'passed',
      'production_eligibility', 'eligible'
    ),
    '2026-07-12T00:00:00Z'::timestamptz
  ),
  (
    '00000000-0000-4000-8000-000000000102'::uuid,
    'ref_luma_standard_v2',
    'canonical_character',
    'approved',
    'canonical_upload',
    'ref_luma_standard_v2',
    'assets-public',
    'canonical/luma/luma_standard_reference_v2.png',
    'image/png',
    '44819e6c164e04ddf7cab3deeb89e4a76f7e4813ca91f5828ab4b7f265dec220',
    array['fox_luma_01'],
    array['ref_luma_standard_v2'],
    jsonb_build_object(
      'style_id', 'plain_chubby_comic_v2',
      'reference_type', 'full_body_four_view_turnaround',
      'storage_verification', 'passed',
      'production_eligibility', 'eligible'
    ),
    '2026-07-12T00:00:00Z'::timestamptz
  ),
  (
    '00000000-0000-4000-8000-000000000103'::uuid,
    'ref_couple_scale_v2',
    'canonical_couple',
    'approved',
    'canonical_upload',
    'ref_couple_scale_v2',
    'assets-public',
    'canonical/couple/couple_scale_reference_v2.png',
    'image/png',
    'b95ecb9bb0fdb1225951a4f2778da9b7dd1b65936ad26442edbef88752c4226a',
    array['cat_moki_01', 'fox_luma_01'],
    array['ref_moki_standard_v2', 'ref_luma_standard_v2', 'ref_couple_scale_v2'],
    jsonb_build_object(
      'style_id', 'plain_chubby_comic_v2',
      'reference_type', 'couple_scale_and_interaction_reference',
      'storage_verification', 'passed',
      'production_eligibility', 'eligible',
      'moki_relative_scale', 1.00,
      'luma_relative_scale', 0.94
    ),
    '2026-07-12T00:00:00Z'::timestamptz
  )
on conflict (asset_key) do nothing;

-- Existing records must still point to the binding immutable keys.
do $$
begin
  if not exists (
    select 1 from public.assets
    where asset_key = 'ref_moki_standard_v2'
      and storage_bucket = 'assets-public'
      and storage_path = 'canonical/moki/moki_standard_reference_v2.png'
      and sha256 = '3817a51adb22c29dc84826e6544fd1c0b395109b9a91fe2b858df15ae81db4a5'
      and status = 'approved'
  ) then
    raise exception 'CANONICAL_MOKI_ASSET_MISMATCH';
  end if;

  if not exists (
    select 1 from public.assets
    where asset_key = 'ref_luma_standard_v2'
      and storage_bucket = 'assets-public'
      and storage_path = 'canonical/luma/luma_standard_reference_v2.png'
      and sha256 = '44819e6c164e04ddf7cab3deeb89e4a76f7e4813ca91f5828ab4b7f265dec220'
      and status = 'approved'
  ) then
    raise exception 'CANONICAL_LUMA_ASSET_MISMATCH';
  end if;

  if not exists (
    select 1 from public.assets
    where asset_key = 'ref_couple_scale_v2'
      and storage_bucket = 'assets-public'
      and storage_path = 'canonical/couple/couple_scale_reference_v2.png'
      and sha256 = 'b95ecb9bb0fdb1225951a4f2778da9b7dd1b65936ad26442edbef88752c4226a'
      and status = 'approved'
  ) then
    raise exception 'CANONICAL_COUPLE_ASSET_MISMATCH';
  end if;
end;
$$;

commit;
