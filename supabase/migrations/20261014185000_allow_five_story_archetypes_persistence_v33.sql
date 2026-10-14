begin;

do $migration$
declare
  v_definition text;
  v_anchor text := $old$    when 'stealing_the_warm_sofa_spot' then
      if v_payload ->> 'primary_category' not in ('cheeky_romantic', 'light_misunderstanding')$old$;
  v_insert text := $new$    when 'kitchen_homecoming' then
      if v_payload ->> 'primary_category' not in ('sweet_everyday', 'cheeky_romantic', 'light_misunderstanding')
         or v_payload ->> 'conflict_level' <> 'very_light'
         or v_payload ->> 'conflict_type' <> 'timing_mismatch'
         or v_payload ->> 'resolution_type' <> 'reunion'
         or v_payload ->> 'ending_tone' <> 'affectionate_reunion'
         or coalesce((v_payload ->> 'temporary_long_distance')::boolean, false) is true then
        raise exception using errcode = '23514', message = 'KITCHEN_HOMECOMING_RULES_FAILED';
      end if;
    when 'living_room_reunion' then
      if v_payload ->> 'primary_category' not in ('sweet_everyday', 'cheeky_romantic', 'light_misunderstanding')
         or v_payload ->> 'conflict_level' <> 'very_light'
         or v_payload ->> 'conflict_type' <> 'timing_mismatch'
         or v_payload ->> 'resolution_type' <> 'reunion'
         or v_payload ->> 'ending_tone' <> 'affectionate_reunion'
         or coalesce((v_payload ->> 'temporary_long_distance')::boolean, false) is true then
        raise exception using errcode = '23514', message = 'LIVING_ROOM_REUNION_RULES_FAILED';
      end if;
    when 'kitchen_to_living_reunion' then
      if v_payload ->> 'primary_category' not in ('sweet_everyday', 'cheeky_romantic', 'light_misunderstanding')
         or v_payload ->> 'conflict_level' <> 'very_light'
         or v_payload ->> 'conflict_type' <> 'timing_mismatch'
         or v_payload ->> 'resolution_type' <> 'reunion'
         or v_payload ->> 'ending_tone' <> 'affectionate_reunion'
         or coalesce((v_payload ->> 'temporary_long_distance')::boolean, false) is true then
        raise exception using errcode = '23514', message = 'KITCHEN_TO_LIVING_REUNION_RULES_FAILED';
      end if;
    when 'doorway_to_kitchen_reunion' then
      if v_payload ->> 'primary_category' not in ('sweet_everyday', 'cheeky_romantic', 'light_misunderstanding')
         or v_payload ->> 'conflict_level' <> 'very_light'
         or v_payload ->> 'conflict_type' <> 'timing_mismatch'
         or v_payload ->> 'resolution_type' <> 'reunion'
         or v_payload ->> 'ending_tone' <> 'affectionate_reunion'
         or coalesce((v_payload ->> 'temporary_long_distance')::boolean, false) is true then
        raise exception using errcode = '23514', message = 'DOORWAY_TO_KITCHEN_REUNION_RULES_FAILED';
      end if;
    when 'stealing_the_warm_sofa_spot' then
      if v_payload ->> 'primary_category' not in ('cheeky_romantic', 'light_misunderstanding')$new$;
begin
  select pg_get_functiondef('public.persist_generated_story_text_v1(text,text,text,text,text,text,text,text,text)'::regprocedure)
    into v_definition;

  if position('LIVING_ROOM_REUNION_RULES_FAILED' in v_definition)=0 then
    if position(v_anchor in v_definition)=0 then
      raise exception 'PERSISTENCE_V33_ANCHOR_NOT_FOUND';
    end if;
    v_definition := replace(v_definition,v_anchor,v_insert);
    execute v_definition;
  end if;
end
$migration$;

commit;
