# Edition runbook

How each scheduled run builds `data/today.json`. The page (`index.html`) only reads that file. Never change the page during a run.

Reader: Karan, in India (IST). English only. Finance and economy matter most.

## 1. Which edition

- **Morning edition** (run around 6:40 am IST): full rebuild for the new day. 32 to 36 stories (about 16 of them markets and economy). Replace the whole file.
- **4 pm edition** (run around 4:07 pm IST): a top-up. Keep the morning's stories, add 10 to 12 new ones (at least 5 in markets and economy), update stories that moved on (edit the text and set `updatedNote` such as "Updated 4:10 pm"), refresh `markets` with the India close, and refresh `brief`. Do not re-add stories already in the file.
- **Sunday morning:** also add 6 to 8 `review` section stories covering the week's most important events and what changed.
- Read `data/today.json` first. On a morning run, use the previous file only to avoid repeating yesterday's stories unless there is real news on them.

## 2. Sections and story counts (morning)

| id | Section | Stories |
| --- | --- | --- |
| markets | Markets: Nifty, Sensex, Bank Nifty, US indices, bonds, rupee, crude, gold, big movers | 6 |
| econ-in | Economy and finance, India: RBI, inflation, GDP, budget, banks, SEBI, IPOs, earnings | 6 |
| econ-gl | Economy and finance, global: Fed, ECB, China, US data, trade, oil | 4 |
| india | India: national news, policy, courts, business | 4 |
| politics | Indian politics | 4 |
| world | World and geopolitics: US (incl. Trump administration), China, Russia–Ukraine, Middle East, India's foreign policy | 4 |
| tech | Tech and AI | 3 |
| startups | Startups, India and global (funding, IPOs, shutdowns) | 3 |

Mark the 8 to 10 most important stories with `"top": true` and `"rank"` 1 to 10. Each story appears once, in its best section.

## 3. Research

- Keep cost low: hand bulk reading and shortlisting to a subagent on the cheapest model (Agent tool, `model: "haiku"`), one per two or three sections, asking each to return a shortlist with URLs and key facts. Write the final cards yourself.
- Find what the top papers are leading with: Economic Times, Mint, Business Standard, WSJ, FT, Bloomberg, Reuters headlines, via WebSearch (`mode: "extended"` for fresh news).
- **Paywalls:** use paywalled outlets only for their headlines. Write every summary from pages you actually opened with WebFetch: free outlets (Reuters, AP, CNBC, Moneycontrol, Business Standard free stories, Mint, The Hindu, Indian Express, Inc42, Entrackr, TechCrunch, BBC, Al Jazeera) or primary sources (RBI, SEBI, PIB, BLS, Fed, company filings). Never bypass a paywall. When a story is only in a paywalled outlet, set `reportedBy` to that outlet and say in `what` that details are pending.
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
more: 1–3 short paragraphs of background (about 150 words total)
watch (optional): the next date or trigger
figures (optional, finance): "Nifty −1.2% · 10Y 6.42% · ₹/$ 84.9"
sources: [{name, url}] of pages opened
reportedBy (optional): paywalled outlet that broke it
top/rank (optional), updatedNote (optional), addedAt: ISO time of this run in +05:30
```

Top level: `updated` (ISO +05:30), `edition`, `brief` (5 one-line bullets of the day), `marketsAsOf`, `markets` [{name, value, pct}], `watchlist` [] , `calendar` [{when, what}] for the next 7 days, `glossary` {term: two-line plain explanation} for jargon used in today's cards (10 to 15 terms).

## 6. Publish

1. `python3 -I tools/validate.py data/today.json` must print OK. Fix until it does.
2. Copy to `data/archive/YYYY-MM-DD.json` (IST date).
3. Commit to `main` with message "Edition: <edition> <date>" and push.
4. If anything fails, leave the previous `today.json` in place; never publish a half-built file.
