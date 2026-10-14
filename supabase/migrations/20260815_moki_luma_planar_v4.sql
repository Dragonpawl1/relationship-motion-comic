begin;

alter table public.assets drop constraint if exists assets_storage_type_ck;
alter table public.assets add constraint assets_storage_type_ck check (
  storage_bucket is null
  or (asset_type in ('canonical_character','canonical_couple','scene_image','overlay_template','motion_clip') and storage_bucket='assets-public')
  or (asset_type in ('background_audio','sound_effect') and storage_bucket='audio-public')
  or (asset_type='render_video' and storage_bucket='renders-public')
);

do $migration$
declare
  v_oid oid;
  v_definition text;
begin
  select p.oid into strict v_oid
  from pg_proc p join pg_namespace n on n.oid=p.pronamespace
  where n.nspname='public' and p.proname='normalize_generated_story_payload_v1';
  v_definition := pg_get_functiondef(v_oid);
  v_definition := replace(v_definition, '''duration_seconds'',8', '''duration_seconds'',4');
  v_definition := replace(v_definition, '''duration_seconds'',24', '''duration_seconds'',12');
  if v_definition like '%''duration_seconds'',8%' or v_definition like '%''duration_seconds'',24%' then
    raise exception 'NORMALIZER_DURATION_REPLACEMENT_FAILED';
  end if;
  execute v_definition;

  select p.oid into strict v_oid
  from pg_proc p join pg_namespace n on n.oid=p.pronamespace
  where n.nspname='public' and p.proname='persist_generated_story_text_v1';
  v_definition := replace(pg_get_functiondef(v_oid), 'v_duration not between 22 and 32', 'v_duration not between 5 and 20');
  if v_definition like '%v_duration not between 22 and 32%' then raise exception 'PERSIST_DURATION_REPLACEMENT_FAILED'; end if;
  execute v_definition;

  select p.oid into strict v_oid
  from pg_proc p join pg_namespace n on n.oid=p.pronamespace
  where n.nspname='public' and p.proname='finalize_render_output_bundle';
  v_definition := replace(pg_get_functiondef(v_oid), 'p_duration_seconds not between 22 and 32', 'p_duration_seconds not between 5 and 20');
  if v_definition like '%p_duration_seconds not between 22 and 32%' then raise exception 'FINALIZE_DURATION_REPLACEMENT_FAILED'; end if;
  execute v_definition;
end
$migration$;

create or replace function public.mark_render_output_qa_v1(
  p_render_output_id uuid,
  p_passed boolean,
  p_qa_summary jsonb default '{}'::jsonb
) returns jsonb
language plpgsql
set search_path to 'public','extensions'
as $function$
declare
  v_output public.render_outputs%rowtype;
  v_stage text;
  v_required_keys constant text[] := array[
    'technical_dimensions','technical_duration','visual_character_consistency',
    'visual_background_present','visual_motion_continuity','visual_bubble_standard',
    'audio_foley_sync','audio_music_present','audio_no_clipping','private_visibility'
  ];
  v_key text;
begin
  select * into v_output from public.render_outputs where render_output_id=p_render_output_id for update;
  if not found then raise exception using errcode='P0002',message='RENDER_OUTPUT_NOT_FOUND'; end if;
  if p_passed and not (v_output.width_px=1080 and v_output.height_px=1920 and v_output.duration_seconds between 5 and 20)
  then raise exception using errcode='23514',message='RENDER_OUTPUT_TECHNICAL_QA_FAILED'; end if;
  if p_passed then
    v_stage := p_qa_summary->>'review_stage';
    if v_stage='automated_preflight' then
      foreach v_key in array array['technical_dimensions','technical_duration','production_gate','layer_contract','audio_contract'] loop
        if coalesce((p_qa_summary->>v_key)::boolean,false) is not true then
          raise exception using errcode='23514',message='RENDER_OUTPUT_PREFLIGHT_INCOMPLETE',detail=v_key;
        end if;
      end loop;
    elsif v_stage='human_final_review' then
      foreach v_key in array v_required_keys loop
        if coalesce((p_qa_summary->>v_key)::boolean,false) is not true then
          raise exception using errcode='23514',message='RENDER_OUTPUT_REVIEW_CHECKLIST_INCOMPLETE',detail=v_key;
        end if;
      end loop;
    else
      raise exception using errcode='23514',message='RENDER_OUTPUT_QA_STAGE_INVALID';
    end if;
  end if;
  update public.render_outputs
     set status=case when p_passed then 'qa_passed' else 'qa_failed' end,
         qa_summary=coalesce(v_output.qa_summary,'{}'::jsonb)||coalesce(p_qa_summary,'{}'::jsonb)
   where render_output_id=p_render_output_id;
  if not p_passed then
    update public.stories set status='changes_required' where story_id=v_output.story_id and status='pending_review';
  end if;
  return jsonb_build_object('ok',true,'render_output_id',p_render_output_id,'status',case when p_passed then 'qa_passed' else 'qa_failed' end);
end
$function$;

create or replace function public.get_production_readiness_v3(p_story_id text)
returns jsonb
language plpgsql
set search_path to 'public','extensions'
as $function$
declare
  v_scenes integer;
  v_plans integer;
  v_motion integer;
  v_bad_foley integer;
  v_selected_foley integer;
begin
  select scene_count into v_scenes from public.stories where story_id=p_story_id;
  if v_scenes is null then raise exception using errcode='P0002',message='STORY_NOT_FOUND'; end if;
  select count(*) into v_plans from public.character_action_plans where story_id=p_story_id and validation_status='passed';
  select count(*) into v_motion
  from public.scenes s
  join public.motion_asset_bindings m on m.scene_record_id=s.scene_record_id and m.is_selected
  join public.assets a on a.asset_id=m.asset_id
  where s.story_id=p_story_id and a.asset_type='motion_clip' and a.status='approved'
    and a.storage_bucket='assets-public' and a.public_url ~ '^https://'
    and m.contains_character_motion and m.camera_static and m.muted and m.qa_status='passed'
    and (select count(*) from public.asset_qa_reviews q
         where q.asset_id=a.asset_id and q.review_kind='motion' and q.result='pass')=3;
  select count(*) into v_selected_foley from public.foley_events where story_id=p_story_id and is_selected;
  select count(*) into v_bad_foley
  from public.foley_events f join public.assets a on a.asset_id=f.asset_id
  where f.story_id=p_story_id and f.is_selected and (
    f.qa_status<>'passed' or a.asset_type<>'sound_effect' or a.status<>'approved'
    or a.storage_bucket<>'audio-public' or a.public_url !~ '^https://'
    or (select count(*) from public.asset_qa_reviews q where q.asset_id=a.asset_id and q.review_kind='foley' and q.result='pass')<>3
  );
  return jsonb_build_object(
    'ok',true,'story_id',p_story_id,
    'ready',(v_plans>0 and v_motion=v_scenes and v_selected_foley>=v_scenes and v_bad_foley=0),
    'scene_count',v_scenes,'approved_action_plans',v_plans,
    'approved_motion_clips',v_motion,'selected_foley_events',v_selected_foley,'invalid_foley_events',v_bad_foley,
    'missing',jsonb_strip_nulls(jsonb_build_object(
      'action_plan',case when v_plans=0 then 'required' end,
      'motion_clips',case when v_motion<>v_scenes then (v_scenes-v_motion)::text end,
      'foley',case when v_selected_foley<v_scenes then (v_scenes-v_selected_foley)::text when v_bad_foley>0 then v_bad_foley::text end
    ))
  );
end
$function$;

create or replace function public.build_production_gate_inputs_v3(p_story_id text)
returns jsonb
language plpgsql
set search_path to 'public','extensions'
as $function$
declare
  v_scene_count integer;
  v_plan_count integer;
  v_motion_count integer;
  v_selected_foley integer;
  v_bad_foley integer;
  v_motion jsonb;
  v_foley jsonb;
begin
  select scene_count into v_scene_count from public.stories where story_id=p_story_id;
  if v_scene_count is null then raise exception using errcode='P0002',message='STORY_NOT_FOUND'; end if;
  select count(*) into v_plan_count from public.character_action_plans where story_id=p_story_id and validation_status='passed';
  if v_plan_count < 1 then raise exception using errcode='23514',message='ACTION_PLAN_V3_APPROVED_REQUIRED'; end if;
  select count(*) into v_motion_count
  from public.scenes s
  join public.motion_asset_bindings m on m.scene_record_id=s.scene_record_id and m.is_selected
  join public.assets a on a.asset_id=m.asset_id
  where s.story_id=p_story_id and a.asset_type='motion_clip' and a.status='approved'
    and a.storage_bucket='assets-public' and a.public_url ~ '^https://'
    and m.contains_character_motion and m.camera_static and m.muted and m.qa_status='passed'
    and (select count(*) from public.asset_qa_reviews q
         where q.asset_id=a.asset_id and q.review_kind='motion' and q.result='pass')=3;
  if v_motion_count <> v_scene_count then raise exception using errcode='23514',message='APPROVED_MOTION_CLIP_REQUIRED_PER_SCENE'; end if;
  select count(*) into v_selected_foley from public.foley_events where story_id=p_story_id and is_selected;
  if v_selected_foley < v_scene_count then raise exception using errcode='23514',message='FOLEY_REQUIRED_PER_SCENE'; end if;
  select count(*) into v_bad_foley
  from public.foley_events f join public.assets a on a.asset_id=f.asset_id
  where f.story_id=p_story_id and f.is_selected and (
    f.qa_status<>'passed' or a.asset_type<>'sound_effect' or a.status<>'approved'
    or a.storage_bucket<>'audio-public' or a.public_url !~ '^https://'
    or (select count(*) from public.asset_qa_reviews q where q.asset_id=a.asset_id and q.review_kind='foley')<>3
    or exists (
      select 1 from public.asset_qa_reviews q
      where q.asset_id=a.asset_id and q.review_kind='foley'
        and (q.result<>'pass'
          or coalesce((q.criteria->>'semantic_match')::boolean,false) is not true
          or coalesce((q.criteria->>'realism')::boolean,false) is not true
          or coalesce((q.criteria->>'timing')::boolean,false) is not true
          or coalesce((q.criteria->>'clean_audio')::boolean,false) is not true
          or coalesce((q.criteria->>'mix_compatible')::boolean,false) is not true)
    )
  );
  if v_bad_foley>0 then raise exception using errcode='23514',message='FOLEY_3X_QA_REQUIRED'; end if;

  select jsonb_agg(jsonb_build_object(
    'scene_id',s.scene_id,'asset_id',a.asset_id::text,'asset_status',a.status::text,
    'storage_bucket',a.storage_bucket,'url',a.public_url,'contains_character_motion',m.contains_character_motion,
    'muted',m.muted,'qa_status',m.qa_status
  ) order by s.scene_number) into v_motion
  from public.scenes s
  join public.motion_asset_bindings m on m.scene_record_id=s.scene_record_id and m.is_selected
  join public.assets a on a.asset_id=m.asset_id where s.story_id=p_story_id;

  select coalesce(jsonb_agg(jsonb_build_object(
    'event_id',f.event_id,'scene_id',s.scene_id,'sfx_key',f.sfx_key,'asset_id',a.asset_id::text,
    'asset_status',a.status::text,'storage_bucket',a.storage_bucket,'url',a.public_url,
    'start_seconds',f.start_seconds::double precision,'duration_seconds',f.duration_seconds::double precision,
    'volume',f.volume::double precision,
    'qa_passes',(select jsonb_agg(q.criteria||jsonb_build_object('pass_number',q.pass_number,'result',q.result) order by q.pass_number)
                 from public.asset_qa_reviews q where q.asset_id=a.asset_id and q.review_kind='foley')
  ) order by s.scene_number,f.start_seconds,f.event_id),'[]'::jsonb) into v_foley
  from public.foley_events f
  join public.scenes s on s.scene_record_id=f.scene_record_id
  join public.assets a on a.asset_id=f.asset_id
  where f.story_id=p_story_id and f.is_selected;
  return jsonb_build_object('ok',true,'story_id',p_story_id,'motion_assets',coalesce(v_motion,'[]'::jsonb),'sound_effects',v_foley);
end
$function$;

revoke execute on function public.mark_render_output_qa_v1(uuid,boolean,jsonb) from public, anon, authenticated;
grant execute on function public.mark_render_output_qa_v1(uuid,boolean,jsonb) to service_role;
revoke execute on function public.get_production_readiness_v3(text) from public, anon, authenticated;
grant execute on function public.get_production_readiness_v3(text) to service_role;
revoke execute on function public.build_production_gate_inputs_v3(text) from public, anon, authenticated;
grant execute on function public.build_production_gate_inputs_v3(text) to service_role;

commit;
