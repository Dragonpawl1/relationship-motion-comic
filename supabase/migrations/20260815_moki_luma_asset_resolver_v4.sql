begin;

create or replace function public.seed_daily_story_v4(p_run_date date default null)
returns jsonb
language plpgsql
security definer
set search_path to 'public','extensions'
as $function$
declare
  v_date date := coalesce(p_run_date, timezone('Europe/Berlin',now())::date);
  v_request_id uuid;
  v_story_id text;
  v_idempotency_key text;
  v_request_hash text;
  v_is_new boolean;
  v_category text;
begin
  if v_date < timezone('Europe/Berlin',now())::date-1
     or v_date > timezone('Europe/Berlin',now())::date+1
  then
    raise exception using errcode='22023',message='DAILY_SEED_DATE_OUT_OF_RANGE';
  end if;
  v_request_id := md5('moki_luma_v4:'||v_date::text)::uuid;
  v_story_id := 'story_'||replace(v_request_id::text,'-','');
  v_idempotency_key := 'daily:moki_luma:v4:'||v_date::text;
  v_request_hash := encode(extensions.digest(convert_to(v_idempotency_key,'UTF8'),'sha256'),'hex');
  v_category := case extract(doy from v_date)::integer % 3
    when 0 then 'sweet_everyday'
    when 1 then 'cheeky_romantic'
    else 'light_misunderstanding'
  end;

  select is_new into v_is_new
  from public.claim_idempotency_key(v_idempotency_key,'workflow',v_request_id,v_request_hash,null);
  if v_is_new then
    perform * from public.ingest_story_request_v1(
      v_story_id,v_request_id::text,v_idempotency_key,'1.0','make_daily_v4',
      v_category,'waiting_by_the_door','false','daily-'||v_date::text,
      'Exactly three scenes and 12 seconds. Private review only.',
      'generate_and_queue_review','manual_review_without_publishing','false','make_daily_v4'
    );
    perform public.complete_idempotency_key(
      v_idempotency_key,'succeeded','story',v_story_id,
      jsonb_build_object('story_id',v_story_id,'run_date',v_date,'private_review_only',true)
    );
  end if;
  return jsonb_build_object(
    'ok',true,'story_id',v_story_id,'run_date',v_date,
    'created',coalesce(v_is_new,false),'duplicate',not coalesce(v_is_new,false),
    'archetype_id','waiting_by_the_door','duration_seconds',12
  );
end
$function$;

create or replace function public.resolve_production_assets_v4(p_story_id text)
returns jsonb
language plpgsql
security definer
set search_path to 'public','extensions'
as $function$
declare
  v_story public.stories%rowtype;
  v_plan_id uuid;
  v_scene public.scenes%rowtype;
  v_motion_key text;
  v_motion_asset_id uuid;
  v_footsteps_asset_id uuid;
  v_clothing_asset_id uuid;
  v_bound_motion integer := 0;
  v_bound_foley integer := 0;
begin
  if p_story_id is null or btrim(p_story_id)='' then
    raise exception using errcode='22023',message='STORY_ID_REQUIRED';
  end if;

  select * into v_story
  from public.stories
  where story_id=p_story_id
  for update;
  if not found then
    raise exception using errcode='P0002',message='STORY_NOT_FOUND';
  end if;
  if v_story.archetype_id is distinct from 'waiting_by_the_door' then
    raise exception using errcode='23514',message='V4_ARCHETYPE_NOT_RELEASED';
  end if;
  if v_story.scene_count<>3 or v_story.duration_seconds<>12 then
    raise exception using errcode='23514',message='V4_STORY_SHAPE_INVALID';
  end if;
  if (select count(*) from public.scenes where story_id=p_story_id)<>3
     or exists (select 1 from public.scenes where story_id=p_story_id and duration_seconds<>4)
  then
    raise exception using errcode='23514',message='V4_SCENE_SHAPE_INVALID';
  end if;

  select action_plan_id into v_plan_id
  from public.character_action_plans
  where story_id=p_story_id and validation_status='passed'
  order by created_at desc
  limit 1;
  if v_plan_id is null then
    raise exception using errcode='23514',message='V4_APPROVED_ACTION_PLAN_REQUIRED';
  end if;

  -- Both sounds are mandatory for the released choreography. Asset approval is
  -- insufficient on its own: exactly three complete independent QA passes are
  -- required before this function will bind either file.
  select a.asset_id into v_footsteps_asset_id
  from public.assets a
  where a.asset_key='foley:v4:walking-in-socks'
    and a.asset_type='sound_effect' and a.status='approved'
    and a.storage_bucket='audio-public' and a.public_url ~ '^https://'
    and (select count(*) from public.asset_qa_reviews q
         where q.asset_id=a.asset_id and q.review_kind='foley')=3
    and not exists (
      select 1 from public.asset_qa_reviews q
      where q.asset_id=a.asset_id and q.review_kind='foley'
        and (q.result<>'pass'
          or coalesce((q.criteria->>'semantic_match')::boolean,false) is not true
          or coalesce((q.criteria->>'realism')::boolean,false) is not true
          or coalesce((q.criteria->>'timing')::boolean,false) is not true
          or coalesce((q.criteria->>'clean_audio')::boolean,false) is not true
          or coalesce((q.criteria->>'mix_compatible')::boolean,false) is not true)
    );
  if v_footsteps_asset_id is null then
    raise exception using errcode='23514',message='V4_FOOTSTEPS_3X_QA_REQUIRED';
  end if;

  select a.asset_id into v_clothing_asset_id
  from public.assets a
  where a.asset_key='foley:v4:clothing-rustle'
    and a.asset_type='sound_effect' and a.status='approved'
    and a.storage_bucket='audio-public' and a.public_url ~ '^https://'
    and (select count(*) from public.asset_qa_reviews q
         where q.asset_id=a.asset_id and q.review_kind='foley')=3
    and not exists (
      select 1 from public.asset_qa_reviews q
      where q.asset_id=a.asset_id and q.review_kind='foley'
        and (q.result<>'pass'
          or coalesce((q.criteria->>'semantic_match')::boolean,false) is not true
          or coalesce((q.criteria->>'realism')::boolean,false) is not true
          or coalesce((q.criteria->>'timing')::boolean,false) is not true
          or coalesce((q.criteria->>'clean_audio')::boolean,false) is not true
          or coalesce((q.criteria->>'mix_compatible')::boolean,false) is not true)
    );
  if v_clothing_asset_id is null then
    raise exception using errcode='23514',message='V4_CLOTHING_RUSTLE_3X_QA_REQUIRED';
  end if;

  -- Clear only prior selections for this story. Rows remain available for audit.
  update public.motion_asset_bindings set is_selected=false where story_id=p_story_id and is_selected;
  update public.foley_events set is_selected=false where story_id=p_story_id and is_selected;

  for v_scene in
    select * from public.scenes where story_id=p_story_id order by scene_number
  loop
    v_motion_key := case v_scene.scene_number
      when 1 then 'motion:v4:moki-walk'
      when 2 then 'motion:v4:luma-wait-wave'
      when 3 then 'motion:v4:couple-hug'
    end;

    select a.asset_id into v_motion_asset_id
    from public.assets a
    where a.asset_key=v_motion_key
      and a.asset_type='motion_clip' and a.status='approved'
      and a.storage_bucket='assets-public' and a.public_url ~ '^https://'
      and (select count(*) from public.asset_qa_reviews q
           where q.asset_id=a.asset_id and q.review_kind='motion' and q.result='pass')=3;
    if v_motion_asset_id is null then
      raise exception using errcode='23514',message='V4_MOTION_3X_QA_REQUIRED',detail=v_motion_key;
    end if;

    insert into public.motion_asset_bindings(
      story_id,scene_record_id,action_plan_id,asset_id,action_beat_orders,
      contains_character_motion,camera_static,muted,qa_status,is_selected,reviewed_at
    ) values (
      p_story_id,v_scene.scene_record_id,v_plan_id,v_motion_asset_id,'{}'::smallint[],
      true,true,true,'passed',true,now()
    )
    on conflict (scene_record_id,asset_id) do update set
      action_plan_id=excluded.action_plan_id,
      action_beat_orders=excluded.action_beat_orders,
      contains_character_motion=true,camera_static=true,muted=true,
      qa_status='passed',is_selected=true,reviewed_at=now();
    v_bound_motion := v_bound_motion+1;
  end loop;

  -- Stable event IDs make retries idempotent. Start times are scene-relative.
  select * into v_scene from public.scenes where story_id=p_story_id and scene_number=1;
  insert into public.foley_events(event_id,story_id,scene_record_id,asset_id,action_beat_order,sfx_key,start_seconds,duration_seconds,volume,qa_status,is_selected)
  values ('v4_'||md5(p_story_id)||'_s1_walk',p_story_id,v_scene.scene_record_id,v_footsteps_asset_id,null,'walking_soft',0.35,3.20,0.24,'passed',true)
  on conflict (event_id) do update set scene_record_id=excluded.scene_record_id,asset_id=excluded.asset_id,sfx_key=excluded.sfx_key,start_seconds=excluded.start_seconds,duration_seconds=excluded.duration_seconds,volume=excluded.volume,qa_status='passed',is_selected=true;
  v_bound_foley := v_bound_foley+1;

  select * into v_scene from public.scenes where story_id=p_story_id and scene_number=2;
  insert into public.foley_events(event_id,story_id,scene_record_id,asset_id,action_beat_order,sfx_key,start_seconds,duration_seconds,volume,qa_status,is_selected)
  values ('v4_'||md5(p_story_id)||'_s2_tap',p_story_id,v_scene.scene_record_id,v_footsteps_asset_id,null,'waiting_foot_tap_soft',0.60,2.40,0.16,'passed',true)
  on conflict (event_id) do update set scene_record_id=excluded.scene_record_id,asset_id=excluded.asset_id,sfx_key=excluded.sfx_key,start_seconds=excluded.start_seconds,duration_seconds=excluded.duration_seconds,volume=excluded.volume,qa_status='passed',is_selected=true;
  v_bound_foley := v_bound_foley+1;

  insert into public.foley_events(event_id,story_id,scene_record_id,asset_id,action_beat_order,sfx_key,start_seconds,duration_seconds,volume,qa_status,is_selected)
  values ('v4_'||md5(p_story_id)||'_s2_rustle',p_story_id,v_scene.scene_record_id,v_clothing_asset_id,null,'clothing_rustle',1.10,1.15,0.14,'passed',true)
  on conflict (event_id) do update set scene_record_id=excluded.scene_record_id,asset_id=excluded.asset_id,sfx_key=excluded.sfx_key,start_seconds=excluded.start_seconds,duration_seconds=excluded.duration_seconds,volume=excluded.volume,qa_status='passed',is_selected=true;
  v_bound_foley := v_bound_foley+1;

  select * into v_scene from public.scenes where story_id=p_story_id and scene_number=3;
  insert into public.foley_events(event_id,story_id,scene_record_id,asset_id,action_beat_order,sfx_key,start_seconds,duration_seconds,volume,qa_status,is_selected)
  values ('v4_'||md5(p_story_id)||'_s3_hug',p_story_id,v_scene.scene_record_id,v_clothing_asset_id,null,'hug_fabric_soft',0.85,1.15,0.18,'passed',true)
  on conflict (event_id) do update set scene_record_id=excluded.scene_record_id,asset_id=excluded.asset_id,sfx_key=excluded.sfx_key,start_seconds=excluded.start_seconds,duration_seconds=excluded.duration_seconds,volume=excluded.volume,qa_status='passed',is_selected=true;
  v_bound_foley := v_bound_foley+1;

  return jsonb_build_object(
    'ok',true,'contract_version','4.0','story_id',p_story_id,
    'motion_bindings',v_bound_motion,'foley_events',v_bound_foley,
    'safe_to_build_gate',v_bound_motion=3 and v_bound_foley=4
  );
end
$function$;

revoke execute on function public.resolve_production_assets_v4(text) from public, anon, authenticated;
grant execute on function public.resolve_production_assets_v4(text) to service_role;
revoke execute on function public.seed_daily_story_v4(date) from public, anon, authenticated;
grant execute on function public.seed_daily_story_v4(date) to service_role;

commit;
