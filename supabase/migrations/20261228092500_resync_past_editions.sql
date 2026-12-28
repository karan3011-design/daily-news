-- Once a day (9 am IST), pick up corrections made to past editions.
select cron.schedule('news-past-editions', '30 3 * * *',
  $$select private.sync_file(path, 'archive/' || path || '.json') from public.files where path ~ '^\d{4}-\d\d-\d\d$'$$);
