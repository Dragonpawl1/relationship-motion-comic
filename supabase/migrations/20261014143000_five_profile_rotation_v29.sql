begin;

create or replace function public.seed_daily_story_v5(p_run_date date default null)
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
  v_archetype text;
begin
  if v_date < timezone('Europe/Berlin',now())::date-1
     or v_date > timezone('Europe/Berlin',now())::date+1 then
    raise exception using errcode='22023',message='DAILY_SEED_DATE_OUT_OF_RANGE';
  end if;

  v_archetype := (array[
    'waiting_by_the_door',
    'kitchen_homecoming',
    'living_room_reunion',
    'kitchen_to_living_reunion',
    'doorway_to_kitchen_reunion'
  ])[1 + (extract(doy from v_date)::integer % 5)];
  v_request_id := md5('moki_luma_v5:'||v_date::text)::uuid;
  v_story_id := 'story_'||replace(v_request_id::text,'-','');
  v_idempotency_key := 'daily:moki_luma:v5:'||v_date::text;
  v_request_hash := encode(extensions.digest(convert_to(v_idempotency_key,'UTF8'),'sha256'),'hex');
  v_category := case extract(doy from v_date)::integer % 3
    when 0 then 'sweet_everyday'
    when 1 then 'light_misunderstanding'
    else 'cheeky_romantic'
  end;

  select is_new into v_is_new
  from public.claim_idempotency_key(v_idempotency_key,'workflow',v_request_id,v_request_hash,null);
  if v_is_new then
    perform * from public.ingest_story_request_v1(
      v_story_id,v_request_id::text,v_idempotency_key,'1.0','make_daily_v5',
      v_category,v_archetype,'false','daily-'||v_date::text,
      'Exactly three scenes and 12 seconds. Private review only. Five-profile rotation; no repeat inside four prior videos.',
      'generate_and_queue_review','manual_review_without_publishing','false','make_daily_v5'
    );
    perform public.complete_idempotency_key(
      v_idempotency_key,'succeeded','story',v_story_id,
      jsonb_build_object('story_id',v_story_id,'run_date',v_date,'private_review_only',true,'production_profile_id',v_archetype)
    );
  end if;
  return jsonb_build_object(
    'ok',true,'story_id',v_story_id,'run_date',v_date,
    'created',coalesce(v_is_new,false),'duplicate',not coalesce(v_is_new,false),
    'archetype_id',v_archetype,'production_profile_id',v_archetype,
    'rotation_size',5,'minimum_repeat_distance',5,'duration_seconds',12
  );
end
$function$;

revoke execute on function public.seed_daily_story_v5(date) from public, anon, authenticated;
grant execute on function public.seed_daily_story_v5(date) to service_role;

do $migration$
declare
  v_definition text;
  v_old text := $old$if v_story.archetype_id is distinct from 'waiting_by_the_door' then$old$;
  v_new text := $new$if v_story.archetype_id is null or v_story.archetype_id not in (
    'waiting_by_the_door','kitchen_homecoming','living_room_reunion',
    'kitchen_to_living_reunion','doorway_to_kitchen_reunion'
  ) then$new$;
begin
  select pg_get_functiondef('public.resolve_production_assets_v4(text)'::regprocedure) into v_definition;
  if position(v_old in v_definition)=0 and position('kitchen_homecoming' in v_definition)=0 then
    raise exception 'EXPECTED_ARCHETYPE_GATE_NOT_FOUND';
  end if;
  if position('kitchen_homecoming' in v_definition)=0 then
    execute replace(v_definition,v_old,v_new);
  end if;
end
$migration$;

do $migration$
declare
  v_definition text;
  v_anchor text := $anchor$'json2video_moki_luma_v28_native_30fps_sharp_motion'$anchor$;
  v_replacement text := $replacement$'json2video_moki_luma_v28_native_30fps_sharp_motion', 'json2video_moki_luma_v29_five_profile_rotation'$replacement$;
begin
  select pg_get_functiondef('public.claim_render_submission_v1(text,uuid,text,uuid,text,integer,text,jsonb)'::regprocedure)
    into v_definition;
  if position('json2video_moki_luma_v29_five_profile_rotation' in v_definition)=0 then
    if position(v_anchor in v_definition)=0 then raise exception 'EXPECTED_TEMPLATE_ALLOWLIST_ANCHOR_NOT_FOUND'; end if;
    execute replace(v_definition,v_anchor,v_replacement);
  end if;
end
$migration$;

commit;
