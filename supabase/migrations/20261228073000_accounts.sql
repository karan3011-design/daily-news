-- Accounts for the news app: editions readable only when signed in, one private state row per reader.
create extension if not exists http with schema extensions;
create extension if not exists pg_cron;

create schema if not exists private;
revoke all on schema private from public, anon, authenticated;

-- The JSON files the page reads: 'today', 'search', or an edition date such as '2026-12-28'.
-- json, not jsonb: keeps the file exactly as published.
create table public.files (
  path text primary key,
  data json not null,
  hash text not null,
  updated_at timestamptz not null default now()
);
alter table public.files enable row level security;
revoke all on public.files from anon, authenticated;
grant select on public.files to authenticated;
create policy "signed-in readers can read" on public.files for select to authenticated using (true);

-- What a reader has read, saved and hidden, so it follows them across devices.
create table public.user_state (
  user_id uuid primary key default auth.uid() references auth.users on delete cascade,
  data jsonb not null check (jsonb_typeof(data) = 'object' and octet_length(data::text) < 2000000),
  updated_at timestamptz not null default now()
);
alter table public.user_state enable row level security;
revoke all on public.user_state from anon, authenticated;
grant select, insert, update, delete on public.user_state to authenticated;
create policy "own row: read" on public.user_state for select to authenticated using ((select auth.uid()) = user_id);
create policy "own row: add" on public.user_state for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "own row: change" on public.user_state for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "own row: remove" on public.user_state for delete to authenticated using ((select auth.uid()) = user_id);

-- A reader deletes their own account; their state row goes with it.
create function public.delete_my_account() returns void
language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'not signed in'; end if;
  delete from auth.users where id = auth.uid();
end $$;
revoke execute on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;

-- Copy one published file from the repo. Keeps the old copy if the download is missing or broken.
create function private.sync_file(p_path text, p_file text) returns text
language plpgsql set search_path = '' as $$
declare r extensions.http_response; h text;
begin
  perform extensions.http_set_curlopt('CURLOPT_TIMEOUT_MS', '20000');
  r := extensions.http_get('https://raw.githubusercontent.com/karan3011-design/daily-news/main/data/' || p_file);
  if r.status <> 200 then return p_path || ': http ' || r.status; end if;
  if json_typeof(r.content::json) <> 'object' then return p_path || ': not an object'; end if;
  h := md5(r.content);
  insert into public.files as f (path, data, hash) values (p_path, r.content::json, h)
    on conflict (path) do update set data = excluded.data, hash = excluded.hash, updated_at = now()
    where f.hash <> excluded.hash;
  return p_path || ': ok';
exception when others then return p_path || ': ' || sqlerrm;
end $$;

create function private.sync_news() returns text[]
language sql set search_path = '' as $$
  select array[
    private.sync_file(to_char(now() at time zone 'Asia/Kolkata', 'YYYY-MM-DD'),
      'archive/' || to_char(now() at time zone 'Asia/Kolkata', 'YYYY-MM-DD') || '.json'),
    private.sync_file('search', 'search.json'),
    private.sync_file('today', 'today.json')]
$$;
revoke execute on all functions in schema private from public, anon, authenticated;

-- Every 5 minutes from 6:30 to 8:25 am IST (the edition lands around 7), then hourly for later fixes.
select cron.schedule('news-morning-a', '*/5 1-2 * * *', 'select private.sync_news()');
select cron.schedule('news-hourly', '7 * * * *', 'select private.sync_news()');
