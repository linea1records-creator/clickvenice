-- ClickNews: notizie lette dai feed (funzione Edge `notizie`); nessun accesso diretto dal telefono
create table if not exists public.notizie (
  link text primary key, fonte text not null, titolo text not null, estratto text, at timestamptz not null,
  t text, x text, cat text, ok boolean, visto timestamptz not null default now());
create index if not exists notizie_at on public.notizie (at desc);
create table if not exists public.notizie_stato (id int primary key check (id = 1), at timestamptz not null default 'epoch', err text);
insert into public.notizie_stato (id) values (1) on conflict do nothing;
alter table public.notizie enable row level security;
alter table public.notizie_stato enable row level security;
revoke all on public.notizie, public.notizie_stato from anon, authenticated;
grant all on public.notizie, public.notizie_stato to service_role;
