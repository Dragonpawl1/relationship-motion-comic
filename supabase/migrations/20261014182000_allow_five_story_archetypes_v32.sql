begin;

do $migration$
declare
  v_definition text;
  v_old_allowlist text := $old$  if v_archetype not in (
    'waiting_by_the_door',
    'stealing_the_warm_sofa_spot',
    'shared_moon_long_distance'
  ) then$old$;
  v_new_allowlist text := $new$  if v_archetype not in (
    'waiting_by_the_door',
    'kitchen_homecoming',
    'living_room_reunion',
    'kitchen_to_living_reunion',
    'doorway_to_kitchen_reunion',
    'stealing_the_warm_sofa_spot',
    'shared_moon_long_distance'
  ) then$new$;
  v_case_anchor text := $old$      v_temporary_long_distance := false;
    when 'stealing_the_warm_sofa_spot' then$old$;
  v_case_insert text := $new$      v_temporary_long_distance := false;
    when 'kitchen_homecoming' then
      v_primary_category := case
        when v_requested_category in ('sweet_everyday','cheeky_romantic','light_misunderstanding')
          then v_requested_category
        else 'sweet_everyday'
      end;
      v_conflict_level := 'very_light';
      v_conflict_type := 'timing_mismatch';
      v_resolution_type := 'reunion';
      v_ending_tone := 'affectionate_reunion';
      v_temporary_long_distance := false;
    when 'living_room_reunion' then
      v_primary_category := case
        when v_requested_category in ('sweet_everyday','cheeky_romantic','light_misunderstanding')
          then v_requested_category
        else 'sweet_everyday'
      end;
      v_conflict_level := 'very_light';
      v_conflict_type := 'timing_mismatch';
      v_resolution_type := 'reunion';
      v_ending_tone := 'affectionate_reunion';
      v_temporary_long_distance := false;
    when 'kitchen_to_living_reunion' then
      v_primary_category := case
        when v_requested_category in ('sweet_everyday','cheeky_romantic','light_misunderstanding')
          then v_requested_category
        else 'sweet_everyday'
      end;
      v_conflict_level := 'very_light';
      v_conflict_type := 'timing_mismatch';
      v_resolution_type := 'reunion';
      v_ending_tone := 'affectionate_reunion';
      v_temporary_long_distance := false;
    when 'doorway_to_kitchen_reunion' then
      v_primary_category := case
        when v_requested_category in ('sweet_everyday','cheeky_romantic','light_misunderstanding')
          then v_requested_category
        else 'sweet_everyday'
      end;
      v_conflict_level := 'very_light';
      v_conflict_type := 'timing_mismatch';
      v_resolution_type := 'reunion';
      v_ending_tone := 'affectionate_reunion';
      v_temporary_long_distance := false;
    when 'stealing_the_warm_sofa_spot' then$new$;
  v_tag_anchor text := $old$        when 'stealing_the_warm_sofa_spot' then 'sofa'
        else 'nighttime'$old$;
  v_tag_insert text := $new$        when 'kitchen_homecoming' then 'food'
        when 'living_room_reunion' then 'cozy'
        when 'kitchen_to_living_reunion' then 'reunion'
        when 'doorway_to_kitchen_reunion' then 'reunion'
        when 'stealing_the_warm_sofa_spot' then 'sofa'
        else 'nighttime'$new$;
begin
  select pg_get_functiondef('public.normalize_generated_story_payload_v1(text,jsonb)'::regprocedure)
    into v_definition;

  if position('kitchen_homecoming' in v_definition)=0 then
    if position(v_old_allowlist in v_definition)=0
       or position(v_case_anchor in v_definition)=0
       or position(v_tag_anchor in v_definition)=0 then
      raise exception 'NORMALIZER_V32_ANCHOR_NOT_FOUND';
    end if;
    v_definition := replace(v_definition,v_old_allowlist,v_new_allowlist);
    v_definition := replace(v_definition,v_case_anchor,v_case_insert);
    v_definition := replace(v_definition,v_tag_anchor,v_tag_insert);
    execute v_definition;
  end if;
end
$migration$;

commit;
