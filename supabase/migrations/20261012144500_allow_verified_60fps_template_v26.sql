do $migration$
declare
  v_definition text;
begin
  select pg_get_functiondef(p.oid)
    into v_definition
    from pg_proc p
    join pg_namespace n on n.oid = p.pronamespace
   where n.nspname = 'public'
     and p.proname = 'claim_render_submission_v1'
     and pg_get_function_identity_arguments(p.oid) =
       'p_story_id text, p_render_job_id uuid, p_idempotency_key text, p_render_operation_request_id uuid, p_request_hash text, p_render_revision integer, p_template_version text, p_movie jsonb';

  if v_definition is null then
    raise exception 'CLAIM_RENDER_SUBMISSION_V1_NOT_FOUND';
  end if;
  if v_definition like '%json2video_moki_luma_v26_verified_60fps%' then
    return;
  end if;
  if v_definition not like '%''json2video_moki_luma_v24_verified_30fps''%' then
    raise exception 'EXPECTED_V24_TEMPLATE_ALLOWLIST_NOT_FOUND';
  end if;

  v_definition := replace(
    v_definition,
    '''json2video_moki_luma_v24_verified_30fps''',
    '''json2video_moki_luma_v24_verified_30fps'', ''json2video_moki_luma_v26_verified_60fps'''
  );
  execute v_definition;

  select pg_get_functiondef(p.oid)
    into v_definition
    from pg_proc p
    join pg_namespace n on n.oid = p.pronamespace
   where n.nspname = 'public'
     and p.proname = 'claim_render_submission_v1'
     and pg_get_function_identity_arguments(p.oid) =
       'p_story_id text, p_render_job_id uuid, p_idempotency_key text, p_render_operation_request_id uuid, p_request_hash text, p_render_revision integer, p_template_version text, p_movie jsonb';
  if v_definition not like '%json2video_moki_luma_v26_verified_60fps%' then
    raise exception 'V26_TEMPLATE_ALLOWLIST_UPDATE_FAILED';
  end if;
end
$migration$;
