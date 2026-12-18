-- Słowo dnia: база даних і сховище для Supabase.
-- Запустіть увесь файл один раз: Supabase → SQL Editor → New query → вставити → Run.
-- Потім додайте себе як учителя (останній рядок файлу).

-- Учителі: хто бачить статистику всіх учнів і записує вимову.
create table if not exists public.teachers (
  email text primary key
);
alter table public.teachers enable row level security;

create or replace function public.is_teacher() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.teachers where lower(email) = lower(auth.jwt() ->> 'email'));
$$;

-- Учні: ім'я, яке учень вводить при першому вході.
create table if not exists public.profiles (
  id uuid primary key references auth.users on delete cascade,
  name text not null check (char_length(name) between 1 and 80),
  created_at timestamptz not null default now()
);
alter table public.profiles enable row level security;
drop policy if exists "profiles read" on public.profiles;
create policy "profiles read" on public.profiles for select using (id = auth.uid() or public.is_teacher());
drop policy if exists "profiles insert" on public.profiles;
create policy "profiles insert" on public.profiles for insert with check (id = auth.uid());
drop policy if exists "profiles update" on public.profiles;
create policy "profiles update" on public.profiles for update using (id = auth.uid()) with check (id = auth.uid());

-- Відповіді учня за день.
create table if not exists public.results (
  user_id uuid not null references auth.users on delete cascade default auth.uid(),
  day date not null,
  word text not null,
  r jsonb not null default '[null,null,null,null]',
  a jsonb not null default '["","","",""]',
  rec_path text,
  updated_at timestamptz not null default now(),
  primary key (user_id, day)
);
alter table public.results enable row level security;
drop policy if exists "results read" on public.results;
create policy "results read" on public.results for select using (user_id = auth.uid() or public.is_teacher());
drop policy if exists "results insert" on public.results;
create policy "results insert" on public.results for insert with check (user_id = auth.uid());
drop policy if exists "results update" on public.results;
create policy "results update" on public.results for update using (user_id = auth.uid()) with check (user_id = auth.uid());

-- Коментарі вчителя до дня учня.
create table if not exists public.notes (
  user_id uuid not null references auth.users on delete cascade,
  day date not null,
  text text not null default '' check (char_length(text) <= 1000),
  updated_at timestamptz not null default now(),
  primary key (user_id, day)
);
alter table public.notes enable row level security;
drop policy if exists "notes read" on public.notes;
create policy "notes read" on public.notes for select using (user_id = auth.uid() or public.is_teacher());
drop policy if exists "notes write" on public.notes;
create policy "notes write" on public.notes for all using (public.is_teacher()) with check (public.is_teacher());

-- Вимова вчителя: ключ — слово або слово-e0/e1/e2 для прикладів.
create table if not exists public.teacher_audio (
  key text primary key,
  path text not null,
  updated_at timestamptz not null default now()
);
alter table public.teacher_audio enable row level security;
drop policy if exists "audio read" on public.teacher_audio;
create policy "audio read" on public.teacher_audio for select using (true);
drop policy if exists "audio write" on public.teacher_audio;
create policy "audio write" on public.teacher_audio for all using (public.is_teacher()) with check (public.is_teacher());

-- Сховище: voice — вимова вчителя (публічне), recordings — записи учнів (приватне).
insert into storage.buckets (id, name, public, file_size_limit)
values ('voice', 'voice', true, 10485760), ('recordings', 'recordings', false, 10485760)
on conflict (id) do nothing;

drop policy if exists "voice teacher write" on storage.objects;
create policy "voice teacher write" on storage.objects for all
  using (bucket_id = 'voice' and public.is_teacher())
  with check (bucket_id = 'voice' and public.is_teacher());

-- Учень пише лише у свою папку recordings/<його id>/…, читає своє; учитель читає все.
drop policy if exists "rec own write" on storage.objects;
create policy "rec own write" on storage.objects for insert
  with check (bucket_id = 'recordings' and (storage.foldername(name))[1] = auth.uid()::text);
drop policy if exists "rec own update" on storage.objects;
create policy "rec own update" on storage.objects for update
  using (bucket_id = 'recordings' and (storage.foldername(name))[1] = auth.uid()::text);
drop policy if exists "rec read" on storage.objects;
create policy "rec read" on storage.objects for select
  using (bucket_id = 'recordings' and ((storage.foldername(name))[1] = auth.uid()::text or public.is_teacher()));

-- ↓ Замініть адресу на свою пошту, з якою ви входитимете як учитель, і запустіть цей рядок.
-- insert into public.teachers (email) values ('ваша@пошта.com');
