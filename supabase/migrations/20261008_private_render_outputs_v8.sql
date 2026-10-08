begin;

do $migration$
declare
  v_definition text;
  v_updated text;
begin
  select pg_get_functiondef(p.oid) into v_definition
  from pg_proc p join pg_namespace n on n.oid=p.pronamespace
  where n.nspname='public' and p.proname='finalize_render_output_bundle';

  v_updated := replace(
    v_definition,
    'if p_storage_bucket <> ''renders-public'' then',
    'if p_storage_bucket <> ''renders-private'' then'
  );
  v_updated := replace(
    v_updated,
    'if p_public_url is null or p_public_url !~ ''^https://'' then',
    'if p_public_url is not null then'
  );
  if v_updated is null or v_updated=v_definition
     or position('p_storage_bucket <> ''renders-private''' in v_updated)=0
     or position('p_public_url is not null' in v_updated)=0 then
    raise exception 'PRIVATE_RENDER_FINALIZER_REWRITE_FAILED';
  end if;
  execute v_updated;
end
$migration$;

revoke execute on function public.finalize_render_output_bundle(uuid,text,text,text,text,text,text,text,bigint,integer,integer,numeric,jsonb,integer,text) from public, anon, authenticated;
grant execute on function public.finalize_render_output_bundle(uuid,text,text,text,text,text,text,text,bigint,integer,integer,numeric,jsonb,integer,text) to service_role;

commit;
