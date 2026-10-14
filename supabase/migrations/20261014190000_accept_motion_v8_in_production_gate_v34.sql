begin;

do $migration$
declare
  v_definition text;
  v_old text := $old$a.storage_path like 'motion/v6/%'$old$;
  v_new text := $new$a.storage_path like 'motion/v8/%'$new$;
begin
  select pg_get_functiondef('public.build_production_gate_inputs_v3(text)'::regprocedure)
    into v_definition;

  if position(v_new in v_definition)=0 then
    if position(v_old in v_definition)=0 then
      raise exception 'PRODUCTION_GATE_V34_ANCHOR_NOT_FOUND';
    end if;
    v_definition := replace(v_definition,v_old,v_new);
    execute v_definition;
  end if;
end
$migration$;

commit;
