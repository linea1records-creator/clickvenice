-- San Marco Ristorazione (ClickBusiness): profili con ruolo, clienti, voci e quantità giorno per giorno.
-- Tabelle chiuse: si leggono e si scrivono solo con le funzioni smr_*, che controllano il ruolo.
create table if not exists public.smr_profili (
  clickname text primary key check (clickname = lower(clickname)),
  ruolo text not null check (ruolo ~ '^[a-z]{3,20}$'), attivo boolean not null default true, created_at timestamptz not null default now());
create table if not exists public.smr_clienti (
  id bigint generated always as identity primary key, nome text not null check (char_length(nome) between 1 and 80),
  attivo boolean not null default true, created_at timestamptz not null default now());
create unique index if not exists smr_clienti_nome on public.smr_clienti (lower(nome));
create table if not exists public.smr_voci (
  id bigint generated always as identity primary key, nome text not null check (char_length(nome) between 1 and 40),
  attivo boolean not null default true, created_at timestamptz not null default now());
create unique index if not exists smr_voci_nome on public.smr_voci (lower(nome));
create table if not exists public.smr_quantita (
  giorno date not null, cliente bigint not null references public.smr_clienti(id), voce bigint not null references public.smr_voci(id),
  q numeric(9,2) not null check (q >= 0), da text not null, at timestamptz not null default now(), primary key (giorno, cliente, voce));
create index if not exists smr_quantita_cliente on public.smr_quantita (cliente);
create index if not exists smr_quantita_voce on public.smr_quantita (voce);
create table if not exists public.smr_note (
  giorno date not null, cliente bigint not null references public.smr_clienti(id), nota text not null check (char_length(nota) <= 300),
  da text not null, at timestamptz not null default now(), primary key (giorno, cliente));
create index if not exists smr_note_cliente on public.smr_note (cliente);

alter table public.smr_profili enable row level security;
alter table public.smr_clienti enable row level security;
alter table public.smr_voci enable row level security;
alter table public.smr_quantita enable row level security;
alter table public.smr_note enable row level security;
revoke all on public.smr_profili, public.smr_clienti, public.smr_voci, public.smr_quantita, public.smr_note from anon, authenticated;

insert into public.smr_profili (clickname, ruolo) values ('tropss', 'admin') on conflict do nothing;
insert into public.smr_voci (nome) select 'Pasti' where not exists (select 1 from public.smr_voci);

-- cosa può fare ogni ruolo: una funzione nuova o un ruolo nuovo si aggiungono qui
create or replace function public.smr_funzioni(p_ruolo text) returns text[] language sql immutable set search_path to 'public' as $$
  select case p_ruolo when 'admin' then array['giro','quantita','elenchi'] when 'segreteria' then array['quantita','elenchi'] else array[]::text[] end $$;

-- clickname di chi ha la chiave, solo se il suo ruolo ha quella funzione; altrimenti null
create or replace function public.smr_chi(p_token uuid, p_funzione text) returns text language sql stable security definer set search_path to 'public' as $$
  select m.clickname from profiles m join smr_profili s on s.clickname = lower(m.clickname)
  where m.owner_token = p_token and m.pass_hash is not null and s.attivo and p_funzione = any(smr_funzioni(s.ruolo)) $$;

create or replace function public.smr_io(p_token uuid) returns jsonb language plpgsql stable security definer set search_path to 'public' as $$
declare n text; r text;
begin
  select m.clickname, s.ruolo into n, r from profiles m join smr_profili s on s.clickname = lower(m.clickname)
    where m.owner_token = p_token and m.pass_hash is not null and s.attivo;
  if n is null then return jsonb_build_object('errore', 'non_autorizzato'); end if;
  return jsonb_build_object('ok', true, 'nome', n, 'ruolo', r, 'funzioni', to_jsonb(smr_funzioni(r)));
end $$;

create or replace function public.smr_login(p_clickname text, p_password text) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare j jsonb; io jsonb;
begin
  j := account_login(p_clickname, p_password);
  if j->>'ok' is null then return j; end if;
  io := smr_io((j->>'token')::uuid);
  if io->>'ok' is null then return jsonb_build_object('errore', 'senza_profilo'); end if;
  return io || jsonb_build_object('token', j->>'token');
end $$;

create or replace function public.smr_giorno(p_token uuid, p_giorno date) returns jsonb language plpgsql stable security definer set search_path to 'public' as $$
declare prec date;
begin
  if smr_chi(p_token, 'quantita') is null then return jsonb_build_object('errore', 'non_autorizzato'); end if;
  if p_giorno is null then return jsonb_build_object('errore', 'dati'); end if;
  select max(giorno) into prec from smr_quantita where giorno < p_giorno;
  return jsonb_build_object('ok', true, 'giorno', p_giorno, 'prec', prec,
    'voci', coalesce((select jsonb_agg(jsonb_build_object('id', id, 'n', nome, 'on', attivo) order by id) from smr_voci v
      where attivo or exists (select 1 from smr_quantita q where q.voce = v.id and q.giorno = p_giorno)), '[]'),
    'clienti', coalesce((select jsonb_agg(jsonb_build_object('id', id, 'n', nome, 'on', attivo) order by lower(nome)) from smr_clienti c
      where attivo or exists (select 1 from smr_quantita q where q.cliente = c.id and q.giorno = p_giorno)), '[]'),
    'q', coalesce((select jsonb_agg(jsonb_build_object('c', cliente, 'v', voce, 'q', q, 'da', da, 'at', at)) from smr_quantita where giorno = p_giorno), '[]'),
    'pq', coalesce((select jsonb_agg(jsonb_build_object('c', cliente, 'v', voce, 'q', q)) from smr_quantita where giorno = prec), '[]'),
    'note', coalesce((select jsonb_agg(jsonb_build_object('c', cliente, 't', nota)) from smr_note where giorno = p_giorno), '[]'));
end $$;

-- p_righe: [{g, c, v, q}] quantità (q null = da scrivere) oppure [{g, c, nota}]
create or replace function public.smr_salva(p_token uuid, p_righe jsonb) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare chi text; r jsonb; n int := 0; g date; c bigint; v bigint;
begin
  chi := smr_chi(p_token, 'quantita'); if chi is null then return jsonb_build_object('errore', 'non_autorizzato'); end if;
  if jsonb_typeof(p_righe) is distinct from 'array' or jsonb_array_length(p_righe) > 1000 then return jsonb_build_object('errore', 'dati'); end if;
  for r in select value from jsonb_array_elements(p_righe) loop
    g := (r->>'g')::date; c := (r->>'c')::bigint;
    if r ? 'nota' then
      if btrim(coalesce(r->>'nota', '')) = '' then delete from smr_note where giorno = g and cliente = c;
      else insert into smr_note (giorno, cliente, nota, da) values (g, c, left(btrim(r->>'nota'), 300), chi)
        on conflict (giorno, cliente) do update set nota = excluded.nota, da = excluded.da, at = now(); end if;
    else
      v := (r->>'v')::bigint;
      if r->>'q' is null then delete from smr_quantita where giorno = g and cliente = c and voce = v;
      else insert into smr_quantita (giorno, cliente, voce, q, da) values (g, c, v, (r->>'q')::numeric, chi)
        on conflict (giorno, cliente, voce) do update set q = excluded.q, da = excluded.da, at = now(); end if;
    end if;
    n := n + 1;
  end loop;
  return jsonb_build_object('ok', true, 'n', n);
exception when others then return jsonb_build_object('errore', 'dati');
end $$;

-- clienti e voci: p_id null = nuovo; p_attivo false = tolto dall'elenco (i giorni già scritti restano). Un nome tolto e riscritto torna attivo.
create or replace function public.smr_elenco_set(p_token uuid, p_tipo text, p_id bigint, p_nome text, p_attivo boolean) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare n text := btrim(regexp_replace(coalesce(p_nome, ''), '\s+', ' ', 'g')); t text; k bigint; a boolean;
begin
  if smr_chi(p_token, 'elenchi') is null then return jsonb_build_object('errore', 'non_autorizzato'); end if;
  t := case p_tipo when 'cliente' then 'smr_clienti' when 'voce' then 'smr_voci' end;
  if t is null or n = '' or char_length(n) > (case p_tipo when 'voce' then 40 else 80 end) then return jsonb_build_object('errore', 'dati'); end if;
  execute format('select id, attivo from %I where lower(nome) = lower($1) and id is distinct from $2', t) into k, a using n, p_id;
  if k is not null then
    if p_id is not null or a then return jsonb_build_object('errore', 'doppio'); end if;
    p_id := k;
  end if;
  if p_tipo = 'voce' and p_attivo is false and not exists (select 1 from smr_voci where attivo and id <> p_id) then return jsonb_build_object('errore', 'ultima'); end if;
  if p_id is null then execute format('insert into %I (nome) values ($1) returning id', t) into k using n;
  else execute format('update %I set nome = $1, attivo = $2 where id = $3 returning id', t) into k using n, coalesce(p_attivo, true), p_id; end if;
  if k is null then return jsonb_build_object('errore', 'dati'); end if;
  return jsonb_build_object('ok', true, 'id', k);
end $$;

revoke all on function public.smr_chi(uuid, text), public.smr_funzioni(text) from public, anon, authenticated;
grant execute on function public.smr_io(uuid), public.smr_login(text, text), public.smr_giorno(uuid, date), public.smr_salva(uuid, jsonb), public.smr_elenco_set(uuid, text, bigint, text, boolean) to anon, authenticated;

-- giri dei trasportatori (giro.js): un solo documento col programma in uso. I dati NON stanno nel repo, che è pubblico: si inseriscono a mano nel database.
create table if not exists public.smr_giri_dati (
  id int primary key default 1 check (id = 1), d jsonb not null check (d->>'tipo' = 'giri-clickbusiness'), at timestamptz not null default now());
alter table public.smr_giri_dati enable row level security;
revoke all on public.smr_giri_dati from anon, authenticated;
create or replace function public.smr_giri(p_token uuid) returns jsonb language plpgsql stable security definer set search_path to 'public' as $$
begin
  if smr_chi(p_token, 'giro') is null then return jsonb_build_object('errore', 'non_autorizzato'); end if;
  return coalesce((select jsonb_build_object('ok', true, 'd', d, 'at', at) from smr_giri_dati where id = 1), jsonb_build_object('errore', 'vuoto'));
end $$;
revoke all on function public.smr_giri(uuid) from public;
grant execute on function public.smr_giri(uuid) to anon, authenticated;
