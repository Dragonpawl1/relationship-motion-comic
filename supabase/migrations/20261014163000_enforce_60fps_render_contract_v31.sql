begin;

-- The renderer contract is 60 FPS end to end. Keep historical rows intact, but
-- prevent every new or retried provider submission from registering any other
-- frame rate, regardless of which older template name a caller supplies.
do $migration$
declare
  v_definition text;
  v_anchor text := $anchor$or p_movie->'client-data'->>'render_idempotency_key'<>p_idempotency_key$anchor$;
  v_replacement text := $replacement$or p_movie->'client-data'->>'render_idempotency_key'<>p_idempotency_key
     or jsonb_typeof(p_movie->'fps')<>'number'
     or (p_movie->>'fps')::numeric<>60$replacement$;
begin
  select pg_get_functiondef(
    'public.claim_render_submission_v1(text,uuid,text,uuid,text,integer,text,jsonb)'::regprocedure
  ) into v_definition;

  if position($needle$(p_movie->>'fps')::numeric<>60$needle$ in v_definition)=0 then
    if position(v_anchor in v_definition)=0 then
      raise exception 'RENDER_CLAIM_FPS_ANCHOR_NOT_FOUND';
    end if;
    execute replace(v_definition,v_anchor,v_replacement);
  end if;
end
$migration$;

-- v30 had already switched the resolver to motion/v8 on some installations,
-- which caused its conditional migration to skip this metadata update.
do $migration$
declare
  v_definition text;
begin
  select pg_get_functiondef('public.resolve_production_assets_v4(text)'::regprocedure)
    into v_definition;
  if position($needle$'contract_version','13.0'$needle$ in v_definition)=0 then
    if position($anchor$'contract_version','8.0'$anchor$ in v_definition)=0 then
      raise exception 'RESOLVER_CONTRACT_VERSION_ANCHOR_NOT_FOUND';
    end if;
    execute replace(
      v_definition,
      $anchor$'contract_version','8.0'$anchor$,
      $replacement$'contract_version','13.0'$replacement$
    );
  end if;
end
$migration$;

commit;
