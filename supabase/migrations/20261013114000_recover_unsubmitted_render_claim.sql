do $migration$
declare
  v_definition text;
  v_needle text := $needle$  select * into v_existing_idempotency from public.idempotency_keys i where i.idempotency_key=p_idempotency_key;$needle$;
  v_replacement text := $replacement$  select * into v_job from public.render_jobs r where r.idempotency_key=p_idempotency_key;
  if found
     and v_job.render_job_id=p_render_job_id
     and v_job.story_id=p_story_id
     and v_job.status='queued'
     and v_job.external_job_id is null
  then
    update public.idempotency_keys
       set request_id=p_render_operation_request_id,
           request_hash=p_request_hash,
           status='in_progress',
           last_seen_at=now()
     where idempotency_key=p_idempotency_key
       and scope='render'
       and coalesce(resource_id,'')=p_render_job_id::text;
    if not found then
      raise exception using errcode='23505',message='IDEMPOTENCY_CONFLICT';
    end if;
    update public.render_jobs
       set request_payload=p_movie,
           updated_at=now()
     where render_job_id=p_render_job_id;
    return query select true,p_render_job_id,'queued'::text,null::text;
    return;
  end if;

  select * into v_existing_idempotency from public.idempotency_keys i where i.idempotency_key=p_idempotency_key;$replacement$;
begin
  select pg_get_functiondef('public.claim_render_submission_v1(text,uuid,text,uuid,text,integer,text,jsonb)'::regprocedure)
    into v_definition;
  if position(v_needle in v_definition)=0 then
    raise exception 'EXPECTED_CLAIM_RENDER_ANCHOR_NOT_FOUND';
  end if;
  v_definition := replace(v_definition,v_needle,v_replacement);
  execute v_definition;
  select pg_get_functiondef('public.claim_render_submission_v1(text,uuid,text,uuid,text,integer,text,jsonb)'::regprocedure)
    into v_definition;
  if position('and v_job.external_job_id is null' in v_definition)=0 then
    raise exception 'UNSUBMITTED_RENDER_RECOVERY_NOT_INSTALLED';
  end if;
end
$migration$;
