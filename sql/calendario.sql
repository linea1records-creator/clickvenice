-- clickVenice · myClick → Calendario: gli eventi personali di ogni account, con promemoria nel banner di Naviga
-- La tabella non ha policy: si legge e si scrive solo tramite le funzioni qui sotto.

create table if not exists public.calendario (
  id bigserial primary key,
  profile_id bigint not null references public.profiles(id) on delete cascade,
  titolo text not null,
  inizio timestamptz not null,
  luogo text not null default '',
  nota text not null default '',
  avviso_min int not null default 1440 check (avviso_min between 0 and 20160),   -- da quanto prima compare nel banner (di default dal giorno prima)
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists calendario_prof on public.calendario(profile_id, inizio);
alter table public.calendario enable row level security;

create or replace function public.cal_json(x public.calendario) returns jsonb language sql stable as $$
  select jsonb_build_object('id', x.id, 'titolo', x.titolo, 'inizio', x.inizio, 'luogo', x.luogo, 'nota', x.nota, 'avviso', x.avviso_min);
$$;

-- eventi dagli ultimi 7 giorni in poi
create or replace function public.cal_list(p_token uuid) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare m profiles%rowtype;
begin
  select * into m from profiles where owner_token = p_token; if not found then return jsonb_build_object('errore','non_autorizzato'); end if;
  return coalesce((select jsonb_agg(cal_json(x) order by x.inizio) from calendario x where x.profile_id = m.id and x.inizio > now() - interval '7 days'), '[]'::jsonb);
end $$;

-- nuovo evento (senza id) o modifica (con id)
create or replace function public.cal_save(p_token uuid, p_data jsonb) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare m profiles%rowtype; t timestamptz; a int; r calendario%rowtype; n int;
begin
  select * into m from profiles where owner_token = p_token; if not found then return jsonb_build_object('errore','non_autorizzato'); end if;
  if length(trim(coalesce(p_data->>'titolo',''))) < 1 then return jsonb_build_object('errore','dati'); end if;
  begin t := (p_data->>'inizio')::timestamptz; exception when others then return jsonb_build_object('errore','dati'); end;
  if t is null then return jsonb_build_object('errore','dati'); end if;
  a := coalesce(nullif(p_data->>'avviso','')::int, 1440); if a < 0 or a > 20160 then a := 1440; end if;
  if p_data ? 'id' and nullif(p_data->>'id','') is not null then
    update calendario set titolo = left(trim(p_data->>'titolo'), 120), inizio = t, luogo = left(coalesce(p_data->>'luogo',''), 160),
      nota = left(coalesce(p_data->>'nota',''), 500), avviso_min = a, updated_at = now()
    where id = (p_data->>'id')::bigint and profile_id = m.id returning * into r;
    if not found then return jsonb_build_object('errore','non_trovato'); end if;
  else
    select count(*) into n from calendario where profile_id = m.id and created_at > now() - interval '1 day';
    if n >= 100 then return jsonb_build_object('errore','troppi'); end if;
    insert into calendario(profile_id, titolo, inizio, luogo, nota, avviso_min)
    values (m.id, left(trim(p_data->>'titolo'), 120), t, left(coalesce(p_data->>'luogo',''), 160), left(coalesce(p_data->>'nota',''), 500), a)
    returning * into r;
  end if;
  return jsonb_build_object('ok', true, 'evento', cal_json(r));
end $$;

create or replace function public.cal_del(p_token uuid, p_id bigint) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare m profiles%rowtype;
begin
  select * into m from profiles where owner_token = p_token; if not found then return jsonb_build_object('errore','non_autorizzato'); end if;
  delete from calendario where id = p_id and profile_id = m.id;
  return jsonb_build_object('ok', true);
end $$;

revoke all on function public.cal_list(uuid), public.cal_save(uuid, jsonb), public.cal_del(uuid, bigint) from public;
grant execute on function public.cal_list(uuid), public.cal_save(uuid, jsonb), public.cal_del(uuid, bigint) to anon, authenticated;
