-- What readers use, what they tell us, and a private report for the owner.
create table public.events (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users on delete cascade,
  kind text not null check (kind in ('visit','section','story','save','share','search','edition')),
  section text check (length(section) <= 40),
  story text check (length(story) <= 120),
  at timestamptz not null default now()
);
create index events_user_at on public.events (user_id, at desc);
create index events_at on public.events (at);
alter table public.events enable row level security;
revoke all on public.events from anon, authenticated;

create table public.feedback (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users on delete cascade,
  message text not null check (length(message) between 1 and 2000),
  at timestamptz not null default now()
);
create index feedback_user on public.feedback (user_id, at desc);
alter table public.feedback enable row level security;
revoke all on public.feedback from anon, authenticated;

-- Who may open the report. Rows are added by hand.
create table private.owners (user_id uuid primary key references auth.users on delete cascade);

-- Readers can only add, through these two functions, and only a sensible amount a day.
create function public.track(p_events jsonb) returns void
language plpgsql security definer set search_path = '' as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not signed in'; end if;
  if jsonb_typeof(p_events) <> 'array' or jsonb_array_length(p_events) > 50 then raise exception 'bad events'; end if;
  if (select count(*) from public.events where user_id = me and at > now() - interval '1 day') > 2000 then return; end if;
  insert into public.events (user_id, kind, section, story)
    select me, e->>'kind', left(e->>'section', 40), left(e->>'story', 120) from jsonb_array_elements(p_events) e
    where e->>'kind' in ('visit','section','story','save','share','search','edition');
end $$;

create function public.send_feedback(p_message text) returns void
language plpgsql security definer set search_path = '' as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not signed in'; end if;
  if (select count(*) from public.feedback where user_id = me and at > now() - interval '1 day') >= 20 then raise exception 'too many'; end if;
  insert into public.feedback (user_id, message) values (me, btrim(p_message));
end $$;

create function public.is_owner() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from private.owners where user_id = auth.uid())
$$;

create function public.usage_report() returns json
language plpgsql stable security definer set search_path = '' as $$
declare today date := (now() at time zone 'Asia/Kolkata')::date;
begin
  if not public.is_owner() then raise exception 'not allowed'; end if;
  return json_build_object(
    'people', (select count(*) from auth.users),
    'new7', (select count(*) from auth.users where created_at > now() - interval '7 days'),
    'active1', (select count(distinct user_id) from public.events where (at at time zone 'Asia/Kolkata')::date = today),
    'active7', (select count(distinct user_id) from public.events where at > now() - interval '7 days'),
    'days', (select json_agg(json_build_object('d', d::date, 'readers', r, 'stories', s) order by d) from (
        select d, count(distinct e.user_id) r, count(e.id) filter (where e.kind = 'story') s
        from generate_series(today - 13, today, interval '1 day') d
        left join public.events e on e.at >= (d::date)::timestamp at time zone 'Asia/Kolkata'
          and e.at < (d::date + 1)::timestamp at time zone 'Asia/Kolkata' group by d) x),
    'sections', (select coalesce(json_agg(json_build_object('id', section, 'n', n) order by n desc), '[]') from (
        select section, count(*) n from public.events where kind = 'section' and section is not null and at > now() - interval '7 days' group by 1 order by 2 desc limit 12) x),
    'stories', (select coalesce(json_agg(json_build_object('id', story, 'n', n) order by n desc), '[]') from (
        select story, count(distinct user_id) n from public.events where kind = 'story' and story is not null and at > now() - interval '7 days' group by 1 order by 2 desc limit 10) x),
    'other', (select coalesce(json_object_agg(kind, n), '{}') from (
        select kind, count(*) n from public.events where kind in ('save','share','search','edition') and at > now() - interval '7 days' group by 1) x),
    'readers', (select coalesce(json_agg(json_build_object('name', name, 'email', email, 'joined', created_at, 'last', last, 'stories', stories) order by last desc nulls last), '[]') from (
        select coalesce(u.raw_user_meta_data->>'display_name', u.raw_user_meta_data->>'full_name') name, u.email, u.created_at,
          (select max(at) from public.events e where e.user_id = u.id) last,
          (select count(*) from public.events e where e.user_id = u.id and e.kind = 'story') stories
        from auth.users u order by 4 desc nulls last limit 200) x),
    'feedback', (select coalesce(json_agg(json_build_object('name', name, 'email', email, 'message', message, 'at', at) order by at desc), '[]') from (
        select coalesce(u.raw_user_meta_data->>'display_name', u.raw_user_meta_data->>'full_name') name, u.email, f.message, f.at
        from public.feedback f join auth.users u on u.id = f.user_id order by f.at desc limit 100) x));
end $$;

revoke execute on function public.track(jsonb), public.send_feedback(text), public.is_owner(), public.usage_report() from public, anon;
grant execute on function public.track(jsonb), public.send_feedback(text), public.is_owner(), public.usage_report() to authenticated;

-- Usage is kept for 12 months.
select cron.schedule('usage-expiry', '15 21 * * *', $$delete from public.events where at < now() - interval '12 months'$$);
