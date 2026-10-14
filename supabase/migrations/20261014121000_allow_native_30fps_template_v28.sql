do $migration$
declare
  v_definition text;
  v_needle text := $needle$'json2video_moki_luma_v27_kinetic_dialogue_60fps'$needle$;
  v_replacement text := $replacement$'json2video_moki_luma_v27_kinetic_dialogue_60fps', 'json2video_moki_luma_v28_native_30fps_sharp_motion'$replacement$;
begin
  select pg_get_functiondef('public.claim_render_submission_v1(text,uuid,text,uuid,text,integer,text,jsonb)'::regprocedure)
    into v_definition;
  if position(v_needle in v_definition)=0 then
    raise exception 'EXPECTED_TEMPLATE_ALLOWLIST_ANCHOR_NOT_FOUND';
  end if;
  if position('json2video_moki_luma_v28_native_30fps_sharp_motion' in v_definition)=0 then
    v_definition := replace(v_definition,v_needle,v_replacement);
    execute v_definition;
  end if;
  select pg_get_functiondef('public.claim_render_submission_v1(text,uuid,text,uuid,text,integer,text,jsonb)'::regprocedure)
    into v_definition;
  if position('json2video_moki_luma_v28_native_30fps_sharp_motion' in v_definition)=0 then
    raise exception 'NATIVE_30FPS_TEMPLATE_ALLOWLIST_NOT_INSTALLED';
  end if;
end
$migration$;
