-- País de cada usuário do Anki Leaderboard V2 (para o ranking do Brasil em anki-ranking.html).
-- Só a função da Vercel (service key) lê e grava; RLS ligado e sem policies bloqueia o resto.
create table if not exists public.anki_lb_country (
  username   text primary key,
  country    text not null default '',
  checked_at timestamptz not null default now()
);
alter table public.anki_lb_country enable row level security;
