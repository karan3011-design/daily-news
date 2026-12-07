# Edition runbook

How each run builds `data/today.json`. The page (`index.html`) only reads that file. Never change the page during a run.

Reader: Karan, in India (IST). English only. Finance and economy matter most.

## 1. Which edition

- **One edition a day, the morning edition** (run around 6:40 am IST): full rebuild for the new day. Replace the whole file. There is no 4 pm top-up any more; its share is folded into the morning.
- **Sunday morning:** also add 6 to 8 `review` section stories covering the week's most important events and what changed (on top of the counts below).
- Read `data/today.json` first. Use the previous file only to avoid repeating yesterday's stories unless there is real news on them (then write the new development, same `id`).
- If a one-off afternoon run is ever asked for: keep the morning's stories, add 8 to 10 new ones, set `updatedNote` on stories that moved, refresh `markets`, `today` and `brief`.

## 2. Sections and story counts

55 to 60 stories a day, at least 28 of them (about half) markets and economy.

| id | Section | Stories |
| --- | --- | --- |
| markets | Markets: Nifty, Sensex, Bank Nifty, US indices, bonds, rupee, crude, gold, big movers, FII/DII flows | 10 |
| econ-in | Economy and finance, India: RBI, inflation, GDP, budget, banks, SEBI, IPOs, earnings | 12 |
| econ-gl | Economy and finance, global: Fed, ECB, China, US data, trade, oil | 7 |
| india | India: national news, policy, courts, business | 6 |
| politics | Indian politics | 5 |
| world | World and geopolitics: US (incl. Trump administration), China, Russia–Ukraine, Middle East, India's foreign policy | 7 |
| tech | Tech and AI | 5 |
| startups | Startups, India and global (funding, IPOs, shutdowns) | 5 |

Mark the 8 to 10 most important stories with `"top": true` and `"rank"` 1 to 10. Each story appears once, in its best section. Any story that leads two or more of the must-cover outlets (step 3a) belongs in the top 10.

## 3. Research (keep credits low)

Order of work, cheapest first. Do not open a web page for something a connector already gave you.

### 3a. Must-cover check (do this first)

Goal: no story leading the big front pages is missed.

1. For each outlet, list its **top 5 lead stories right now** (headlines only): **ET** (economictimes.indiatimes.com), **Mint** (livemint.com), **Moneycontrol**, **Reuters** (India + world), **WSJ**, **Bloomberg**.
2. How, cheapest first: Bigdata.com `bigdata_search` smart mode with the outlet named in `context` (e.g. "search in The Economic Times") and "top stories in the last 12 hours" as text; then one WebSearch per outlet (e.g. `site:livemint.com` latest); one WebFetch of the outlet's home page only if both fail. Never bypass a paywall: for WSJ and Bloomberg take headlines only.
3. Also note trending items: one WebSearch for "top news India today" and one for "top world news today", to catch big breaking stories none of the six lead with.
4. Merge duplicates across outlets. Each distinct lead must end up either as a story (same event) or consciously left out with a short reason (e.g. "opinion piece", "already covered yesterday, no new facts", "no open source to confirm"). Record every lead in `coverage` (format in step 5). The validator fails if any outlet is missing or a lead has no story and no reason.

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

### 3d. Fill the rest and write

- Sections not covered by Bigdata.com (india, politics, world, tech, startups): one subagent on the cheapest model (Agent tool, `model: "haiku"`) for those five sections. Give it the must-cover list so it does not duplicate, cap it at **20 WebFetches**, and ask for a shortlist with URLs and key facts. Prefer WebSearch (`mode: "standard"`; `"extended"` only when results look stale) over WebFetch.
- **WebFetch budget is 100 per hour, shared with subagents.** Plan: about 20 for the subagent, up to 6 for front pages if needed, and keep at least 25 for fact checks. Bigdata.com and other connectors do not count against it.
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
sources: [{name, url}] of pages opened
reportedBy (optional): paywalled outlet that broke it
top/rank (optional), updatedNote (optional), addedAt: ISO time of this run in +05:30
```

Top level: `updated` (ISO +05:30), `edition` ("Morning edition"), `brief` (5 one-line bullets of the day), `marketsAsOf`, `markets` [{name, value, pct}], `watchlist` [], `today` [{time, where, what}] (step 3c), `calendar` [{when, what}] for the next 7 days after today, `glossary` {term: two-line plain explanation} for jargon used in today's cards (10 to 15 terms), and `coverage` (step 3a):

```
coverage: [
  {outlet: "ET" | "Mint" | "Moneycontrol" | "Reuters" | "WSJ" | "Bloomberg",
   lead: "the outlet's headline, shortened",
   status: "covered", storyId: "id-of-our-story"}
  or {..., status: "dropped", reason: "one short line"}
]
```

The page shows `today` as "What's on today" (Top, Markets, Economy tabs) and `coverage` as a tappable "Front-page check" line at the bottom of Top.

## 6. Publish

1. `python3 -I tools/validate.py data/today.json` must print OK. Fix until it does.
2. Copy to `data/archive/YYYY-MM-DD.json` (IST date).
3. Commit to `main` with message "Edition: <edition> <date>" and push.
4. If anything fails, leave the previous `today.json` in place; never publish a half-built file.
