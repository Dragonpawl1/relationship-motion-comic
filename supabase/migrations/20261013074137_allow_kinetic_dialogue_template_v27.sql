do $migration$
declare
  v_definition text;
  v_anchor text := $anchor$'json2video_moki_luma_v26_verified_60fps'$anchor$;
  v_replacement text := $replacement$'json2video_moki_luma_v26_verified_60fps', 'json2video_moki_luma_v27_kinetic_dialogue_60fps'$replacement$;
begin
  select pg_get_functiondef('public.claim_render_submission_v1(text,uuid,text,uuid,text,integer,text,jsonb)'::regprocedure)
    into v_definition;
  if position('json2video_moki_luma_v27_kinetic_dialogue_60fps' in v_definition)=0 then
    if position(v_anchor in v_definition)=0 then raise exception 'EXPECTED_TEMPLATE_ALLOWLIST_ANCHOR_NOT_FOUND'; end if;
    execute replace(v_definition,v_anchor,v_replacement);
  end if;
end
$migration$;
