# Edition runbook

How each run builds `data/today.json`. The page (`index.html`) only reads that file. Never change the page during a run.

Reader: Karan, in India (IST). English only. Finance and economy matter most.

## 1. Which edition

- **One edition a day, the morning edition** (run around 6:40 am IST): full rebuild for the new day. Replace the whole file. There is no 4 pm top-up any more; its share is folded into the morning.
- **Sunday morning:** also write the week in review (step 3j): 5 to 8 `review` stories plus the `week` block, on top of the counts below. Only on Sundays; the validator rejects `review` stories on other days.
- Read `data/today.json` first. Use the previous file only to avoid repeating yesterday's stories unless there is real news on them (then write the new development, same `id`, and fill `since`: one line on what is new since yesterday's edition; the page shows it as "Since yesterday" and tags the story "Developing"). The validator checks every repeated id against the previous archive file.
- Carry `explainers` forward from the previous file: keep the ones still running, add today's development as the newest timeline entry, drop ones that ended (step 3h).
- If a one-off afternoon run is ever asked for: keep the morning's stories, add 8 to 10 new ones, set `updatedNote` on stories that moved, refresh `markets`, `today` and `brief`.

## 2. Sections and story counts

58 to 65 core stories a day, at least 29 of them (about half) markets and economy, plus 5 to 8 `social` stories (not counted in the core).

| id | Section | Stories |
| --- | --- | --- |
| markets | Markets: Nifty, Sensex, Bank Nifty, US indices, bonds, rupee, crude, gold, big movers, FII/DII flows | 10 |
| econ-in | Economy and finance, India: RBI, inflation, GDP, budget, banks, SEBI, IPOs, earnings | 12 |
| econ-gl | Economy and finance, global: Fed, ECB, China, US data, trade, oil | 7 |
| india | India: national news, policy, courts, business, states | 7 |
| politics | Indian politics | 5 |
| world | World and geopolitics: US (incl. Trump administration), China, Russia–Ukraine, Middle East, India's foreign policy | 8 |
| tech | Tech and AI, India and global: launches, AI models, chips, policy | 5 |
| startups | Startups, India and global: big rounds, IPOs, shutdowns, layoffs, new funds (plus the `funding` block, step 3f) | 7 |
| social | Trending online: what India and the world are talking about on X, Reddit, YouTube, LinkedIn (step 3g) | 5 to 8 |
| deep | Deep dives: the best long reads of the week from The Ken, The Arc, ET Prime, Stratechery and similar, plus `trend` and `moves` (step 3i). Not counted in the core | 0 to 3 |

Mark exactly 10 stories with `"top": true` and `"rank"` 1 to 10. These are the **5-minute brief** (the first screen of the app), so give each a `must` line: one self-contained sentence of at most 16 words that tells the news with its key number in **bold** (e.g. "Bank of Japan to **raise rates to 1.5%** on Dec 18, Kyodo reports."). Pick the 10 for importance to Karan, not section balance; at least 4 should be markets or economy. Each story appears once, in its best section. Any story that leads two or more of the must-cover outlets (step 3a) belongs in the top 10. **No outlet bias (Karan, Dec 9):** the 10 are the best picks across *all* sources, not ET's (or any one outlet's) list. Rank candidates by (1) how many must-cover outlets lead with it, (2) real impact on India, markets, money or geopolitics, (3) freshness. A lead from only one outlet earns a top-10 slot only on its merits, and no more than 3 of the 10 may come from any one outlet's leads. Back each top story with a second independent outlet where one exists; at most 2 top stories may rest on one outlet alone (validator enforces). Aim for a spread: markets/economy (≥4), plus India/politics and world/geopolitics when they have a big story.

## 3. Research (keep credits low)

Order of work, cheapest first. Do not open a web page for something a connector already gave you.

### 3a. Must-cover check (do this first)

Goal: no story leading the big front pages is missed.

1. For each outlet, list its **top 5 lead stories right now** (headlines only): **ET** (economictimes.indiatimes.com), **Mint** (livemint.com), **Moneycontrol**, **Reuters** (India + world), **WSJ**, **Bloomberg**, and for India and geopolitics **The Hindu**, **Indian Express** and **BBC** (World + India pages).
2. How, cheapest first: Bigdata.com `bigdata_search` smart mode with the outlet named in `context` (e.g. "search in The Economic Times") and "top stories in the last 12 hours" as text; then one WebSearch per outlet (e.g. `site:livemint.com` latest); one WebFetch of the outlet's home page only if both fail. Never bypass a paywall: for WSJ and Bloomberg take headlines only.
2b. **Startups must-cover (daily):** top 3 startup stories of **ET Startups** (ET Rise / ETtech startups page), **Mint Startups**, **Moneycontrol Startups**, **Inc42**, **Entrackr** and **TechCrunch** (global). One WebSearch or Bigdata.com search each, headlines only. Log them in `coverage` like the others (outlet names exactly as written here). Each becomes a `startups` story or is dropped with a reason.
3. Also note trending items: one WebSearch for "top news India today" and one for "top world news today", to catch big breaking stories none of the six lead with.
2c. **Blocked outlets: use these Bigdata.com fast-mode routes first (tested live Dec 9).** WebFetch returns SITE_BLOCKED for ET, Mint, Moneycontrol, Reuters, WSJ, The Hindu, Indian Express and BBC, and RSS/Google News feeds are blocked too, so do not spend fetches on them. Instead call `bigdata_search` in **fast** mode with the outlet's source id and a timestamp window of the last ~30 hours (UTC). Leave out entity filters (smart mode adds an "India" entity that can empty the result):
   - Source ids: **Moneycontrol.com `C3ADEB`** (not `E695E5`, which is the Moneycontrol podcast), **Mint/Livemint `E24111`**, **ET `C307F2`**, BBC `A61D00` (thin: mostly UK and children's Newsround items, rarely world/India leads).
   - Front-page leads: a filters-only query with **no `text`** returns the outlet's newest items (adding text like "top news" cut it to 1 result): `{"search_mode":"fast","query":{"max_chunks":15,"filters":{"source":{"mode":"INCLUDE","values":["C3ADEB"]},"timestamp":{"start":"<now-30h>","end":"<now>"}}}}`. Skip stock tips and brokerage "Buy X; target" notes when picking the top 5.
   - Startup desks (Moneycontrol Startups, Mint Startups): same call with `"text":"startup raises funding, founders, layoffs, IPO"` and `"keyword":{"any_of":["startup","startups"]}`. Dec 9 test: Moneycontrol returned FirstClub $100M talks, Composio $50M from USV, Mela Ventures Fund II; Mint returned Mela Ventures Fund II.
   - If a window comes back empty, widen it to 48 hours once before logging the outlet as not reachable. Moneycontrol often publishes the bigger startup scoops on weekday mornings IST, so a quiet night is normal.
   - BBC: if `A61D00` has nothing relevant, log "dropped: BBC not indexed and site blocked" and rely on Reuters/AP/Al Jazeera for the same events. No working free route for bbc.com was found (search engine does not index it via `site:`; digg/newsnow mirrors are stale or lack BBC).
   - WebSearch: do **not** pass `allowed_domains` (the proxy rejects the call with HTTP 400); put `site:` in the query instead. `site:moneycontrol.com` and `site:bbc.com` return mostly unrelated pages, so prefer Bigdata.com for those two.
4. Merge duplicates across outlets. Each distinct lead must end up either as a story (same event) or consciously left out with a short reason (e.g. "opinion piece", "already covered yesterday, no new facts", "no open source to confirm"). Record every lead in `coverage` (format in step 5). The validator fails if any outlet is missing or a lead has no story and no reason.

### 3a-2. ET picks (`etpicks`)

Karan rates ET's selection highly, so log what ET leads with, make sure we cover it, and also bring in ET's best reads that are not market or economy news.

- ET's newsletters are email-only, and Karan chose (Dec 7) **not** to give Gmail access. Do not read email. ET's site is blocked for WebFetch from the sandbox, so use **Bigdata.com** `bigdata_search` smart mode with context "search in The Economic Times" (add "search the open web" if the indexed ET results come back empty), plus WebSearch. Headlines only from ET Prime (paywalled).
- **News fronts (as before):** ET home, ET Markets, ETtech, ET Startups (ET Rise), ET Industry, ET Prime. One search each.
- **Wider ET (new, Karan Dec 8):** also check ET Panache (people, lifestyle, trends), ET Magazine / Sunday ET (long reads), ET Opinion and ET Editorial, ET Wealth (personal finance ideas), ET Luxury and ET Sports. One or two searches in total, last 48 hours only. Pick what a curious, finance-minded reader would enjoy: a founder or family-business profile, a smart explainer, a sharp column, a culture or consumer trend, a big sports-business story. Skip horoscopes, sponsored "Spotlight"/"brand" content, listicles, and anything older than 48 hours.
- **Use the section name as `newsletter`** (e.g. "ET Markets", "ET Panache", "ET Opinion").
- Log every item in `etpicks` as `{newsletter, item, status: "covered", storyId}` or `{..., status: "dropped", reason}` (same rules as `coverage`). News items are written up in their natural section (markets, startups, tech…), never copied from ET. Aim for 12 to 18 items.
- **ET reads:** write 2 to 6 of the wider pieces as stories with `section: "etpicks"` (same card format; `more` 140 to 280 words; for an opinion column say whose view it is in `what`, e.g. "In an ET column, X argues…"). They show at the top of the ET picks tab and are not counted in the core story total. Every fact still follows section 4: write only from text you actually read (Bigdata.com chunks count). If nothing good turns up, write none rather than pad: the validator allows 0.

### 3b. Bigdata.com news (ranked finance and markets source)

Use Bigdata.com ([bigdata.com](https://bigdata.com)) `bigdata_search` (smart mode) as the main source for markets, econ-in and econ-gl. It returns ranked, timestamped chunks from Reuters wires, ET, Mint, Dow Jones and others, so it replaces most web fetches for finance. One focus per call, for example:

- "Top news on Indian stock markets in the last 24 hours"
- "Latest Reserve Bank of India and Indian banking news"
- "Indian corporate earnings, deals and IPO news in the last 24 hours"
- "SEBI regulatory news this week"
- "Federal Reserve and US economic data news in the last 24 hours"
- "China economy and trade news in the last 24 hours"
- "Oil and OPEC news in the last 24 hours"
- "Global markets wrap today"

About 8 to 12 calls in total. Chunk text you read in a result counts as an opened source for the accuracy rules. Cite it with the original outlet name as `name` (e.g. "Reuters via Bigdata.com") and the result URL. When the same story is open on a free site, prefer that free URL as the source link because Karan can open it without a Bigdata.com login.

### 3c. What's on today (`today`)

Build from connectors, no web pages needed:

- Bigdata.com `bigdata_events_calendar` with `calendar_type: economic_calendar`, countries `["IN","US","EMU","CN","JP","GB"]`, impacts `["HIGH","MEDIUM"]`, start and end date = today (IST). Times come back in UTC: convert to IST.
- Bigdata.com `bigdata_events_calendar` with `calendar_type: corporate_calendar`, countries `["IN"]`, today: Indian results, investor days, IPO listings.
- FMP `calendar` earnings-calendar (from/to today) for big US results; keep only household names (mega caps, big banks, Indian ADRs).
- India-specific items the calendars miss (IPO openings and closings and listings, SEBI rule start dates, government data, Parliament, court hearings) come from the Bigdata.com and WebSearch results above.

Keep 5 to 10 entries, most market-moving first, each `{time, where, what}` with `time` in IST ("10:00 am", "All day", "After market"), `where` one of India, Global, US, Europe, Asia, and `what` one plain line saying why it matters if not obvious ("US CPI for November: decides whether the Fed hikes again"). `calendar` stays the next 7 days, excluding today.

### 3f. Startup money (`funding`)

Karan wants to see who raised money and which sectors are getting it, India and global.

- India: the latest daily or weekly funding roundup from Entrackr, Inc42 or YourStory (one WebSearch, one WebFetch). **Check the year on the page**: Entrackr URLs carry no year and search often returns last year's report.
- Global: Crunchbase News "biggest funding rounds this week" (one WebFetch) or Bigdata.com search "largest venture funding rounds in the last week".
- Output `funding`: `{period: "Week to Dec 6", summary: "one or two lines with totals and change vs last week", sectors: [{sector, usdM, deals}] (4 to 8, India), deals: [{company, amount, where: "India"|"Global", sector, stage, investors, url}] (8 to 15, biggest first, about two-thirds India), sources: [{name, url}]}`. Amounts as the source gives them ("$45M", "₹212 crore ($24M)").
- Big individual rounds, new funds, shutdowns and layoffs also get normal `startups` stories.

### 3g. Trending online (`social` section)

What India and the world are talking about. Never log in or bypass anything; Reddit pages are blocked by the proxy.

- One WebFetch each of getdaytrends.com/india/ and getdaytrends.com/ (worldwide X trends). These are often cached copies, so check the date on the page and skip stale trends.
- One WebSearch for "trending on social media India today" and one for "viral today" world; news "trending" desks (Hindustan Times, Indian Express, BBC) explain what a trend is about.
- Pick 5 to 8 trends that are news, culture, business or tech, not fan-war hashtags or spam. Each becomes a `social` story with `platform` ("X, India", "Reddit, global", "YouTube"…), explaining what people are saying and why, from a news source that reported on it. Same accuracy rules: no claims from a trend name alone.

### 3h. Explainers (`explainers`)

3 to 6 short "how we got here" cards for long-running stories (e.g. RBI and inflation, Iran war and oil, India–US trade talks, women's quota). Carry them forward from the previous file and add today's step; only write a new one when a story has run three days or more. Format: `{id, title (max 6 words), dek (one line), storyIds: [today's related story ids], timeline: [{when, what}] (3 to 8 entries, oldest first), next (optional), sources: [{name, url}]}`. Every timeline fact must come from a source opened this run or one already cited in an earlier edition's explainer. A story linked in `storyIds` shows a "How we got here" button.

### 3i. Deep dives (`deep` section, `trend`, `moves`)

Karan asked (Dec 9) where The Ken and similar long reads are covered, and wants them in **their own section**, not inside Startups. Keep it small and high quality: skip rather than pad. Budget: about 3 WebFetches and 2 WebSearches a day (6 more on Mondays for the trend).

**Deep dives (stories with `section: "deep"`), 0 to 3 a day.** Business, economy, markets, tech and startup long reads, India first, global welcome.
- Where to look (all tested Dec 9; WebFetch works on each home page, most cards show headline + one-line dek but no date): **The Ken** (the-ken.com, paywalled; "Popular Free Reads" are free), **The Arc** (thearcweb.com, company reports and founder pivots), **The Morning Context** (themorningcontext.com, mostly paywalled), **Stratechery** (stratechery.com; weekly articles are free, "Daily Update" is subscriber-only), **Rest of World** (restofworld.org, free). Also **ET Prime** headlines (from the ET picks searches in step 3a-2, never repeat one already used as an ET read), and Mint long reads / Bloomberg Big Take / FT Big Read headlines when Bigdata.com surfaces them.
- Fetch 2 or 3 of these home pages a day (rotate; The Ken and one other every day). Because pages often show no date, use the previous 7 archives to skip anything already run (validator fails on a repeat id or link) and skip anything that reads older than about a week.
- Pick for: a non-obvious idea, real numbers, relevance to Karan (Indian business, markets, money, big tech shifts). Skip newsy pieces already covered elsewhere today, listicles, personal-finance "where to invest" pieces, and sponsored content.
- **Paywalls: never bypass.** For a paywalled piece set `paywall: true` and write only from what is free: the headline, the dek and any free preview text on the page or in search results. Then `what` says what the piece argues and that the full read is paid, `bullets` are 2 to 3 points from that free text, `why` says why it is worth reading, and leave `more` out unless the free preview is long. For a free piece set `paywall: false` and you may write `more` (up to 250 words) from the text you read. Every claim still follows section 4.
- `sources[0]` is the piece itself (name = the outlet, e.g. "The Ken"); the page shows "Read at The Ken ↗" and a "Paywalled" tag. Add `kind` if helpful ("Long read", "Company report", "Essay").

**Trend of the week (`trend`).** One theme explained with numbers, written on **Monday** (or on the first run of a week if missing) and carried forward unchanged Tuesday to Sunday. Pick the theme the week's news keeps circling (e.g. quick-commerce cash burn, AI capex, rupee and FII outflows). Format: `{week: "Week of Dec 7", title (max 8 words), dek (one line), numbers: [{label, value}] (3 to 5, each from a source opened that run), body: [2 to 4 paragraphs, 80 to 250 words, bold-led like read-mores], storyIds (optional, today's related stories), sources: [{name, url}] (2 or more)}`. Build it from Bigdata.com chunks already gathered where you can; about 4 to 6 extra calls on Monday.

**Big moves (`moves`), 0 to 6 a day.** One-line log of the day's startup turning points, India and global: `{kind: "IPO filing" | "Shutdown" | "Layoffs" | "Down round" | "Acquisition", where: "India" | "Global", what (max 20 words, key number in bold), storyId (if it is a story today) or url}`. These come from the startup research you already did (steps 3a 2b and 3f); no extra searches. Leave the list empty on a quiet day.

### 3j. Sunday: week in review (`review` stories + `week`)

Karan wants a Sunday recap of the week's big threads. Build it almost entirely from the **last six archive files** (`data/archive/`, Monday to Saturday): no new research beyond what the Sunday run already does, so it costs little.

1. Read the six archives (headline, `since`, `what`, `forYou` and `explainers` only). Pick the 5 to 8 threads that ran on several days or moved markets most: rate moves, rupee and FII flows, big policy or court calls, wars and trade deals, the biggest startup money.
2. For each, write one `review` story (normal card format) with `time: "Week to Dec 12"`, a `timeline` of 2 to 7 `{when: "Tue", what}` steps through the week (key number in bold), and the usual `what` (where it ended up), `bullets`, `why` and `more` (150 to 250 words: what happened, why it mattered, where it stands, what to watch). Facts come from the earlier editions' cards, which were checked when they ran; cite those cards' original `sources`. Anything new since Saturday follows section 4 as usual.
3. `week` block: `{title: "Week of Dec 7 to 13" (max 8 words), dek: one line on the week's story, numbers: [{label: "Nifty 50, week", value: "−1.4%"}] (3 to 6: Nifty, Sensex or Bank Nifty, ₹ per $, US 10Y or S&P 500, Brent, gold), next: [{when: "Mon Dec 14", what}] (2 to 6 dated items for the coming week)}`. Week numbers: compare Friday's close in Saturday's archive `markets` with the previous Friday's close (the Saturday archive of the week before); if either is missing, take it from the market-strip connectors and say "Fri close". `next` comes from `calendar`.
4. The page shows a "Week in review" banner under the Sunday brief and a Week in review tab: the `week` numbers, then the threads with their timelines, then Next week.

### 3d. Fill the rest and write

- Sections not covered by Bigdata.com (india, politics, world, tech, startups): one subagent on the cheapest model (Agent tool, `model: "haiku"`) for those five sections. Give it the must-cover list so it does not duplicate, cap it at **20 WebFetches**, and ask for a shortlist with URLs and key facts. Prefer WebSearch (`mode: "standard"`; `"extended"` only when results look stale) over WebFetch.
- **WebFetch budget is 100 per hour, shared with subagents.** Plan: about 20 for the subagent, up to 6 for front pages if needed, about 4 for funding, about 4 for trending, and keep at least 25 for fact checks. WebSearch and connector calls do not count against it. Bigdata.com and other connectors do not count against it.
- The stronger model (the run itself) picks the final stories, writes every card and does the fact check. The cheap model only triages.
- **Depth without extra spend:** the fuller "Read more" (step 5) must come from text already read for the story, not from extra page opens. Bigdata.com chunks are long and usually enough; ask for 2 to 3 chunks per story topic. Ask the Haiku subagent to return, per shortlisted story, 6 to 10 key facts with numbers, quotes and background lines copied from the article (not just one line), so the writer can build depth without reopening pages. Spend fact-check WebFetches on top-10 stories and any card whose depth rests on a single short source.
- **Paywalls:** use paywalled outlets only for their headlines. Write every summary from text you actually read: Bigdata.com chunks, free outlets (Reuters, AP, CNBC, Moneycontrol, Business Standard free stories, Mint, The Hindu, Indian Express, Inc42, Entrackr, TechCrunch, BBC, Al Jazeera) or primary sources (RBI, SEBI, PIB, BLS, Fed, company filings). Never bypass a paywall. When a story is only in a paywalled outlet, set `reportedBy` to that outlet and say in `what` that details are pending.
- Market numbers: take the strip from the connectors below, not from web pages (web pages are often stale and disagree). Use WebSearch/WebFetch only as a fallback or to cross-check. Write `marketsAsOf` exactly ("Friday Dec 4 close", "Today 3:30 pm close", "GIFT Nifty and gold: Monday 6:45 am").

### Market strip sources (tested 2026-12-07)

Order on the strip: Nifty 50, Sensex, Bank Nifty, GIFT Nifty, ₹ per $, S&P 500, Nasdaq, Dow, US 10Y, Nikkei, Brent $, Gold ₹/10g, Gold $/oz.

| Item | Connector call | Notes |
| --- | --- | --- |
| Nifty 50, Sensex, Bank Nifty | Zerodha Kite `market` mode=quote, `NSE:NIFTY 50`, `BSE:SENSEX`, `NSE:NIFTY BANK` | pct = (last_price − ohlc.close) / ohlc.close. Before 9:15 am last_price is the previous close. |
| GIFT Nifty | Kite `market` mode=quote, `NSEIX:GIFT NIFTY` | Trades from about 6:30 am IST, so the morning run gets a live pre-open read. pct vs ohlc.close. Use the quote `timestamp` as the as-of time. |
| ₹ per $ | Kite `CDS:USDINR<YY><MON>FUT` (near month, e.g. `CDS:USDINR26DECFUT`), or Alpha Vantage `CURRENCY_EXCHANGE_RATE` USD→INR before 9 am | Futures carry a small premium over spot; label "(fut)" if used. |
| Gold ₹/10g | Kite `MCX:GOLD<YY><MON>FUT`, the nearest active big contract (Feb, Apr, Jun, Aug, Oct, Dec; e.g. `MCX:GOLD27FEBFUT`). If missing, try the next one. | MCX opens 9 am IST, so the morning run shows Friday/previous close; say so in `marketsAsOf`. Do NOT use `NCO:GOLD` (stale, wrong circuit limits). |
| Gold $/oz | Alpha Vantage `GOLD_SILVER_SPOT` symbol=GOLD (live spot, has timestamp) | Cross-check with FMP `commodity` commodities-quote `GCUSD` (that is the futures price, a little above spot). Leave pct off unless both agree on the prior close. |
| Brent $ | FMP `commodity` commodities-quote `BZUSD` | Gives price, change %, timestamp. |
| S&P 500, Nasdaq, Dow, Nikkei | FMP `indexes` index-quote-short `^GSPC`, `^IXIC`, `^DJI`, `^N225` (one symbol per call; FMP `quote` batch is not on the plan) | pct = change / (price − change). |
| US 10Y | Alpha Vantage `TREASURY_YIELD` interval=daily maturity=10year | Daily close only. |

Note: MCX gold sits well above dollar spot × rupee rate (about $4,340/oz equivalent vs $3,764 spot on Dec 7) (likely import duty and local premium; not verified). Both feeds matched independent web quotes on Dec 7; that gap is why web sources looked like they conflicted. Do not "correct" one from the other.

## 4. Accuracy rules (non-negotiable)

1. Every number, name and date in a card must appear in a source you opened this run. If two sources disagree, use the primary source or say "reports differ".
2. No facts from memory. Background must also come from sources.
3. Before publishing, re-check each card against its sources line by line, and drop or fix anything unsupported.
4. Dates: write relative to IST. `time` is a short label like "Today, 2:15 pm", "Fri, Dec 4" or "Week".

## 5. Card format (each story object)

```
id: short-kebab-id (stable across runs for the same story)
section: one of the ids above
time, headline (max 12 words, plain, factual)
gist: one line for the headline list
what: two sentences; wrap the key number in **double asterisks**
bullets: exactly 3 one-line facts
why: one line on why it matters to an Indian reader interested in markets and economy
  (finance stories use forYou instead; why is then optional)
forYou (required for markets, econ-in, econ-gl): "Why it matters to you", 8 to 32
  words, written for Karan as an Indian investor and earner: what it does to
  interest rates and EMIs, the rupee, his stocks or a named sector, prices he
  pays, or his savings. Concrete and honest ("little direct effect for India"
  is fine). One **bold** phrase allowed. Same accuracy rules: say "could" or
  "analysts expect" unless a source states the effect. No extra research: write
  it from what you already read for the story.
hits (with forYou): 1 to 4 tags for what it moves: [{on: "Rupee", dir: "down"}],
  `on` max 3 words (Rates, EMIs, Rupee, Bank stocks, IT stocks, Fuel prices,
  Gold, Bond yields, FII flows…), `dir` up, down or mixed, or leave it out when
  the direction is unclear. Shown as chips on the card and as "Moves:" in lists.
more: 3 or 4 paragraphs, 150 to 250 words in total (validator: 140 to 280).
  This is the "Read more" text and must add what the collapsed card does not
  say. Start each paragraph with a bold lead-in and cover, in this order:
  "**The details.**" fuller account: who did what, exact figures, quotes;
  "**Background.**" how we got here: earlier decisions, trend, prior numbers;
  "**The numbers.**" key figures in context (vs last time, vs estimates,
  vs peers), skip only for non-numeric stories;
  "**What it means.**" impact on India, markets, sectors or the reader,
  and the view of named analysts or officials where sources give one.
  Do not repeat the bullets. Every fact still follows section 4.
  The collapsed card (headline, what, bullets, why) stays crisp and short.
  Stories with only one thin source: either find a second source or keep
  the story out; do not pad.
watch (optional): the next date or trigger
figures (optional, finance): "Nifty −1.2% · 10Y 6.42% · ₹/$ 84.9"
sources: [{name, url}] of pages opened. `name` is the real publication
  ("Reuters", "Mint", "The Economic Times"), taken from the Bigdata.com result's
  source name; add " via Bigdata.com" when the link is a Bigdata.com document.
  Never a generic name like "News report via Bigdata.com" (validator rejects it).
  One entry per distinct article; do not list the same outlet four times for four
  chunks of one article.
reportedBy (optional): paywalled outlet that broke it
top/rank (exactly 10 stories), must (top stories only: max 16 words, see section 2)
since (required when the same id was in yesterday's edition): what is new since then, one line
platform (social stories only): where it is trending, e.g. "X, India"
updatedNote (optional), addedAt: ISO time of this run in +05:30
```

Top level: `updated` (ISO +05:30), `edition` ("Morning edition"), `brief` (5 one-line bullets of the day), `marketsAsOf`, `markets` [{name, value, pct}], `watchlist` [], `today` [{time, where, what}] (step 3c), `calendar` [{when, what}] for the next 7 days after today, `glossary` {term: two-line plain explanation} for jargon used in today's cards (10 to 15 terms), `explainers` (step 3h), `funding` (step 3f), `etpicks` (step 3a-2), `trend` and `moves` (step 3i), `week` on Sundays only (step 3j), and `coverage` (step 3a). `brief` (5 lines) is now optional; the brief screen uses the `must` lines.

```
coverage: [
  {outlet: "ET" | "Mint" | "Moneycontrol" | "Reuters" | "WSJ" | "Bloomberg" | "The Hindu" | "Indian Express" | "BBC",
   lead: "the outlet's headline, shortened",
   status: "covered", storyId: "id-of-our-story"}
  or {..., status: "dropped", reason: "one short line"}
]
```

The page shows the 10 `must` lines as the 5-minute brief (first screen, "Brief" tab), then explainers, the market strip, `today` as "What's on today" (also on Markets and Economy tabs) and `coverage` as a tappable "Front-page check" line. `funding` shows at the top of Startups; `etpicks` builds the "ET picks" tab; `social` is the "Trending" tab. The "Deep dives" tab shows `trend` (Trend of the week), then today's `deep` stories, then `moves` (Big moves); it is hidden when all three are empty.

## 6. Publish

1. `python3 -I tools/validate.py data/today.json` must print OK. Fix until it does.
2. Copy to `data/archive/YYYY-MM-DD.json` (IST date), then run `python3 -I tools/build_index.py` to refresh `data/search.json` (the app's search across past editions). Commit both. Never delete archive files: they are Karan's searchable history.
3. Commit to `main` with message "Edition: <edition> <date>" and push.
4. If anything fails, leave the previous `today.json` in place; never publish a half-built file.
