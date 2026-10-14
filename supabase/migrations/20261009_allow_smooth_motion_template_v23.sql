create or replace function public.claim_render_submission_v1(
  p_story_id text,
  p_render_job_id uuid,
  p_idempotency_key text,
  p_render_operation_request_id uuid,
  p_request_hash text,
  p_render_revision integer,
  p_template_version text,
  p_movie jsonb
)
returns table(
  should_submit boolean,
  registered_render_job_id uuid,
  current_status text,
  current_external_job_id text
)
language plpgsql
set search_path to 'public','extensions','pg_temp'
as $function$
declare
  v_story_status public.story_workflow_status;
  v_existing_idempotency public.idempotency_keys%rowtype;
  v_job public.render_jobs%rowtype;
  v_row_count integer;
begin
  if p_story_id !~ '^story_[a-f0-9]{32}$' then raise exception using errcode='22023',message='STORY_ID_INVALID'; end if;
  if p_render_revision < 1 then raise exception using errcode='22023',message='RENDER_REVISION_INVALID'; end if;
  if p_template_version not in (
    'json2video_moki_luma_v1','json2video_moki_luma_v2','json2video_moki_luma_v3','json2video_moki_luma_v4',
    'json2video_moki_luma_v5','json2video_moki_luma_v6','json2video_moki_luma_v8_sfx',
    'json2video_moki_luma_v10_continuous_motion','json2video_moki_luma_v11_sprite_motion',
    'json2video_moki_luma_v12_rig_motion','json2video_moki_luma_v13_gif_rig_motion',
    'json2video_moki_luma_v14_planar_layered_motion','json2video_moki_luma_v15_planar_layered_motion',
    'json2video_moki_luma_v16_planar_layered_motion','json2video_moki_luma_v17_planar_layered_motion',
    'json2video_moki_luma_v18_safe_smooth_motion','json2video_moki_luma_v19_safe_smooth_motion',
    'json2video_moki_luma_v21_private_assets',
    'json2video_moki_luma_v22_motion_fix',
    'json2video_moki_luma_v23_smooth_motion'
  ) then raise exception using errcode='22023',message='TEMPLATE_VERSION_INVALID'; end if;
  if p_idempotency_key <> ('render:'||p_story_id||':r'||p_render_revision::text||':'||p_template_version) then raise exception using errcode='22023',message='IDEMPOTENCY_KEY_INVALID'; end if;
  if p_request_hash !~ '^[a-f0-9]{64}$' then raise exception using errcode='22023',message='REQUEST_HASH_INVALID'; end if;
  if jsonb_typeof(p_movie)<>'object' or jsonb_typeof(p_movie->'scenes')<>'array' or jsonb_array_length(p_movie->'scenes')<1
     or p_movie->>'id'<>p_render_job_id::text or p_movie->'client-data'->>'story_id'<>p_story_id
     or p_movie->'client-data'->>'render_job_id'<>p_render_job_id::text
     or p_movie->'client-data'->>'render_idempotency_key'<>p_idempotency_key
  then raise exception using errcode='22023',message='MOVIE_CONTRACT_INVALID'; end if;
  select s.status into v_story_status from public.stories s where s.story_id=p_story_id for update;
  if not found then raise exception using errcode='P0002',message='STORY_NOT_FOUND'; end if;
  if v_story_status not in ('assets_ready','render_pending','rendering') then raise exception using errcode='55000',message='STORY_NOT_RENDERABLE'; end if;
  select * into v_existing_idempotency from public.idempotency_keys i where i.idempotency_key=p_idempotency_key;
  if found and (v_existing_idempotency.scope<>'render' or v_existing_idempotency.request_hash<>p_request_hash or coalesce(v_existing_idempotency.resource_id,'')<>p_render_job_id::text)
  then raise exception using errcode='23505',message='IDEMPOTENCY_CONFLICT'; end if;
  insert into public.idempotency_keys(idempotency_key,scope,request_id,request_hash,status,resource_type,resource_id,first_seen_at,last_seen_at)
  values(p_idempotency_key,'render',p_render_operation_request_id,p_request_hash,'in_progress','render_job',p_render_job_id::text,now(),now())
  on conflict(idempotency_key) do update set last_seen_at=now();
  insert into public.render_jobs(render_job_id,story_id,idempotency_key,provider,render_revision,template_version,status,request_payload)
  values(p_render_job_id,p_story_id,p_idempotency_key,'json2video',p_render_revision,p_template_version,'queued',p_movie) on conflict do nothing;
  get diagnostics v_row_count=row_count;
  if v_row_count=1 then
    update public.stories set status='render_pending',updated_at=now() where story_id=p_story_id and status='assets_ready';
    return query select true,p_render_job_id,'queued'::text,null::text; return;
  end if;
  select * into v_job from public.render_jobs r where r.idempotency_key=p_idempotency_key;
  if not found or v_job.render_job_id<>p_render_job_id or v_job.story_id<>p_story_id or v_job.request_payload<>p_movie
  then raise exception using errcode='23505',message='RENDER_JOB_CONFLICT'; end if;
  return query select false,v_job.render_job_id,v_job.status::text,v_job.external_job_id;
end
$function$;

revoke execute on function public.claim_render_submission_v1(text,uuid,text,uuid,text,integer,text,jsonb)
  from public, anon, authenticated;
grant execute on function public.claim_render_submission_v1(text,uuid,text,uuid,text,integer,text,jsonb)
  to service_role;
