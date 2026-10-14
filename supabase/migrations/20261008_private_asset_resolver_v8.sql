begin;

do $migration$
declare
  v_definition text;
  v_updated text;
begin
  select pg_get_functiondef(p.oid) into v_definition
  from pg_proc p join pg_namespace n on n.oid=p.pronamespace
  where n.nspname='public' and p.proname='resolve_production_assets_v4'
    and pg_get_function_identity_arguments(p.oid)='p_story_id text';

  v_updated := replace(v_definition, '''motion:v4:moki-walk''', '''motion:v6:moki-walk''');
  v_updated := replace(v_updated, '''motion:v4:luma-wait-wave''', '''motion:v6:luma-wait-wave''');
  v_updated := replace(v_updated, '''motion:v4:couple-hug''', '''motion:v6:couple-hug''');
  v_updated := replace(v_updated,
    'and a.storage_bucket=''assets-public'' and a.public_url ~ ''^https://''' || chr(10) ||
    '      and (select count(*) from public.asset_qa_reviews q' || chr(10) ||
    '           where q.asset_id=a.asset_id and q.review_kind=''motion'' and q.result=''pass'')=3;',
    'and a.storage_bucket=''assets-private'' and a.storage_path like ''motion/v6/%'' and a.public_url is null' || chr(10) ||
    '      and coalesce((a.metadata->>''remote_bytes_verified'')::boolean,false) is true' || chr(10) ||
    '      and (select count(*) from public.asset_qa_reviews q' || chr(10) ||
    '           where q.asset_id=a.asset_id and q.review_kind=''motion'' and q.result=''pass'')=3;');
  v_updated := replace(v_updated, '''contract_version'',''4.0''', '''contract_version'',''8.0''');
  if v_updated is null or v_updated=v_definition or position('motion:v6:moki-walk' in v_updated)=0 or position('assets-private' in v_updated)=0 then
    raise exception 'RESOLVER_V8_REWRITE_FAILED';
  end if;
  execute v_updated;

  select pg_get_functiondef(p.oid) into v_definition
  from pg_proc p join pg_namespace n on n.oid=p.pronamespace
  where n.nspname='public' and p.proname='build_production_gate_inputs_v3'
    and pg_get_function_identity_arguments(p.oid)='p_story_id text';
  v_updated := replace(v_definition,
    'and a.storage_bucket=''assets-public'' and a.public_url ~ ''^https://''' || chr(10) ||
    '    and m.contains_character_motion and m.camera_static and m.muted and m.qa_status=''passed''',
    'and a.storage_bucket=''assets-private'' and a.storage_path like ''motion/v6/%'' and a.public_url is null' || chr(10) ||
    '    and coalesce((a.metadata->>''remote_bytes_verified'')::boolean,false) is true' || chr(10) ||
    '    and m.contains_character_motion and m.camera_static and m.muted and m.qa_status=''passed''');
  v_updated := replace(v_updated,
    '''storage_bucket'',a.storage_bucket,''url'',a.public_url,''contains_character_motion'',m.contains_character_motion',
    '''storage_bucket'',a.storage_bucket,''storage_path'',a.storage_path,''access'',''private_signed_url'',''contains_character_motion'',m.contains_character_motion');
  v_updated := replace(v_updated,
    '''asset_status'',a.status::text,''storage_bucket'',a.storage_bucket,''url'',a.public_url,',
    '''asset_status'',a.status::text,''storage_bucket'',''audio-private'',''storage_path'',a.storage_path,''access'',''private_signed_url'',');
  if v_updated is null or v_updated=v_definition or position('assets-private' in v_updated)=0 or position('private_signed_url' in v_updated)=0 then
    raise exception 'GATE_V8_REWRITE_FAILED';
  end if;
  execute v_updated;
end
$migration$;

revoke execute on function public.resolve_production_assets_v4(text) from public, anon, authenticated;
grant execute on function public.resolve_production_assets_v4(text) to service_role;
revoke execute on function public.build_production_gate_inputs_v3(text) from public, anon, authenticated;
grant execute on function public.build_production_gate_inputs_v3(text) to service_role;

commit;
