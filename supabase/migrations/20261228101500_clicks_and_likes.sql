-- Finer clicks (read more, source, named buttons) and a report of what works. Thumbs up live in user_state.data->'liked'.
alter table public.events drop constraint events_kind_check;
alter table public.events add constraint events_kind_check
  check (kind in ('visit','section','story','more','source','save','share','search','edition','tap'));

create or replace function public.track(p_events jsonb) returns void
language plpgsql security definer set search_path = '' as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not signed in'; end if;
  if jsonb_typeof(p_events) <> 'array' or jsonb_array_length(p_events) > 50 then raise exception 'bad events'; end if;
  if (select count(*) from public.events where user_id = me and at > now() - interval '1 day') > 2000 then return; end if;
  insert into public.events (user_id, kind, section, story)
    select me, e->>'kind', left(e->>'section', 40), left(e->>'story', 120) from jsonb_array_elements(p_events) e
    where e->>'kind' in ('visit','section','story','more','source','save','share','search','edition','tap');
end $$;

create or replace function public.usage_report() returns json
language plpgsql stable security definer set search_path = '' as $$
declare today date := (now() at time zone 'Asia/Kolkata')::date; since timestamptz := now() - interval '7 days';
begin
  if not public.is_owner() then raise exception 'not allowed'; end if;
  return json_build_object(
    'people', (select count(*) from auth.users),
    'new7', (select count(*) from auth.users where created_at > since),
    'active1', (select count(distinct user_id) from public.events where (at at time zone 'Asia/Kolkata')::date = today),
    'active7', (select count(distinct user_id) from public.events where at > since),
    'days', (select json_agg(json_build_object('d', d::date, 'readers', r, 'stories', s) order by d) from (
        select d, count(distinct e.user_id) r, count(e.id) filter (where e.kind = 'story') s
        from generate_series(today - 13, today, interval '1 day') d
        left join public.events e on e.at >= (d::date)::timestamp at time zone 'Asia/Kolkata'
          and e.at < (d::date + 1)::timestamp at time zone 'Asia/Kolkata' group by d) x),
    'sections', (select coalesce(json_agg(json_build_object('id', section, 'opens', o, 'stories', s) order by s desc, o desc), '[]') from (
        select section, count(*) filter (where kind = 'section') o, count(*) filter (where kind = 'story') s
        from public.events where kind in ('section','story') and section is not null and at > since group by 1 order by 3 desc limit 15) x),
    'stories', (with l as (
          select x.id, count(distinct u.user_id) n from public.user_state u
          cross join lateral jsonb_array_elements_text(case when jsonb_typeof(u.data->'liked') = 'array' then u.data->'liked' else '[]' end) x(id) group by 1),
        e as (
          select story, count(distinct user_id) filter (where kind = 'story') opens, count(distinct user_id) filter (where kind = 'more') more,
            count(distinct user_id) filter (where kind = 'source') source, count(distinct user_id) filter (where kind = 'save') saves,
            count(distinct user_id) filter (where kind = 'share') shares
          from public.events where story is not null and at > since group by 1)
        select coalesce(json_agg(json_build_object('id', story, 'opens', opens, 'more', more, 'source', source, 'saves', saves, 'shares', shares, 'likes', likes)
          order by opens desc, likes desc), '[]')
        from (select e.*, coalesce(l.n, 0) likes from e left join l on l.id = e.story order by opens desc, likes desc limit 40) x),
    'taps', (select coalesce(json_agg(json_build_object('name', name, 'n', n) order by n desc), '[]') from (
        select case kind when 'tap' then section when 'search' then 'Search' else 'Past edition' end name, count(*) n
        from public.events where kind in ('tap','search','edition') and at > since group by 1 order by 2 desc limit 15) x),
    'readers', (select coalesce(json_agg(json_build_object('name', name, 'email', email, 'joined', created_at, 'last', last, 'stories', stories) order by last desc nulls last), '[]') from (
        select coalesce(u.raw_user_meta_data->>'display_name', u.raw_user_meta_data->>'full_name') name, u.email, u.created_at,
          (select max(at) from public.events e where e.user_id = u.id) last,
          (select count(*) from public.events e where e.user_id = u.id and e.kind = 'story') stories
        from auth.users u order by 4 desc nulls last limit 200) x),
    'feedback', (select coalesce(json_agg(json_build_object('name', name, 'email', email, 'message', message, 'at', at) order by at desc), '[]') from (
        select coalesce(u.raw_user_meta_data->>'display_name', u.raw_user_meta_data->>'full_name') name, u.email, f.message, f.at
        from public.feedback f join auth.users u on u.id = f.user_id order by f.at desc limit 100) x));
end $$;
