-- PREPARED, NOT RUN: needs ilkem's yes before it touches the shared Supabase project.
-- ShiHangul accounts and sync. The same Supabase project and accounts as ShiHanzi (one login for all of ilkem's apps),
-- but ShiHangul's saves live in their own table, saves_hangul, so the apps never overwrite each other. Run once in the SQL editor.
-- One row per account: the app's whole save (db) as JSON. rev counts uploads; the app only
-- updates a row whose rev is the one it last saw, so two devices never overwrite each other blind.

create table if not exists public.saves_hangul (
  user_id    uuid primary key references auth.users (id) on delete cascade,
  data       jsonb not null,
  rev        bigint not null default 1,
  device     text,
  updated_at timestamptz not null default now()
);

-- keep updated_at true, whatever the app sends
create or replace function public.saves_hangul_touch() returns trigger language plpgsql set search_path = '' as $$
begin new.updated_at := now(); return new; end $$;
drop trigger if exists saves_hangul_touch on public.saves_hangul;
create trigger saves_hangul_touch before insert or update on public.saves_hangul for each row execute function public.saves_hangul_touch();

-- every account sees and changes only its own row
alter table public.saves_hangul enable row level security;
drop policy if exists "read own save" on public.saves_hangul;
drop policy if exists "add own save" on public.saves_hangul;
drop policy if exists "change own save" on public.saves_hangul;
create policy "read own save"   on public.saves_hangul for select to authenticated using ((select auth.uid()) = user_id);
create policy "add own save"    on public.saves_hangul for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "change own save" on public.saves_hangul for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
revoke all on public.saves_hangul from anon;
revoke all on public.saves_hangul from authenticated;   -- Supabase's default also gives truncate, which row rules don't cover
grant select, insert, update on public.saves_hangul to authenticated;

-- "Delete account" uses ShiHanzi's delete_me() (already there); deleting the account removes this row too (on delete cascade)

-- a save may be at most 1 MB stored (was 5 MB until 2026-12-12), so a few fake accounts can't fill the free plan's 500 MB.
-- The biggest real ShiHanzi save then was 68 KB stored. Raise it here and in the live database if a real save nears it.
alter table public.saves_hangul drop constraint if exists saves_hangul_size;
alter table public.saves_hangul add constraint saves_hangul_size check (pg_column_size(data) < 1000000);
