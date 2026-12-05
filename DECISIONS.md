# Decision log (append-only)

Format and rules: constitution section 5. The prior run's decisions D-001 to D-017 are in `docs/context/prior-run-2026-11-22/DECISIONS.md`; this log continues from D-018.

### D-018 | 2026-11-28 | Setup
Decision: the research moves into this repository (`loick333/forecasting-model`, private), run by Loick with Claude Code, separate from his Obsidian vault.
Why: Loick wants to do the research himself and keep the git repository out of the vault.
Reversible: yes.
Loick review: no

### D-019 | 2026-11-28 | Setup / context
Decision: the brief v6, the methods primer, the company's platform document (converted from .docx to Markdown) and the prior run's shared outputs are copied into `docs/context/` as read-only background.
Why: agents need them, and Loick approved putting the company's platform document on GitHub (in this private repository).
Evidence: `docs/context/README.md` lists each file and where it came from.
Reversible: yes.
Loick review: no

### D-020 | 2026-11-28 | Setup / holdout
Decision: the prior run's holdout (the 12 weeks before 2026-11-22) is recorded as burned (HO-000). The new locked holdout is data arriving after the first development snapshot (HO-001).
Why: the prior run already reported results on that window, so it can no longer count as out of sample.
Reversible: no.
Loick review: recommended

### D-021 | 2026-11-28 | Constitution v1.1
Decision: added section 7 (engineering discipline). The Karpathy guidelines are installed verbatim as a skill (`.claude/skills/karpathy-guidelines/`, pinned to commit 2c60614). The loop-engineering article's principles are adapted into rules: cheap checks first, small verified steps, and an autonomy level per step.
Why: Loick asked for both, to reduce mistakes.
Departure (from the guidelines): their "if unclear, stop and ask" is replaced by "write the assumption down and continue", except for the stop conditions in section 6. This keeps autonomous runs possible while Loick reviews in batches.
Reversible: yes.
Loick review: recommended

### D-022 | 2026-11-29 | Research programme v1.0 (constitution v1.3)
Decision: the Research Unit follows `RESEARCH_PROGRAMME.md`. Loick's six stages (data pull, signal identification, hypothesis testing, feature engineering, in-sample, out-of-sample) are kept in his order. Five changes were made:
1. A Stage 0 pre-registers hypotheses before the data arrives.
2. A Stage 7 adds robustness checks and a prospective forward test.
3. Every signal is tested on two tracks, driver and forecast.
4. An exploration / confirmation split by artist, so that signals found in Stage 2 are tested on data that didn't produce them.
5. Multiple-testing standards (Benjamini-Hochberg for pre-specified hypotheses; |t| ≥ 3 plus replication for data-found signals).

Why: the problem statement asks for "statistically relevant" signals and "underlying reasons". Exploring and testing on the same data would make the first unprovable, and forecasting alone would miss the second. The process follows Quant Enthusiasts (2026) on hypothesis-first signal research, adapted to about one year of data.
Alternatives considered: a time-based exploration / confirmation split (rejected: it halves an already short history and leaves no seasonal cycle on either side).
Impact: signals the prior run already saw (mean reversion, supply, Spotify) can only be confirmed on the time holdout or in the forward test.
Reversible: yes, until the sample split is drawn in Stage 1. After that, only with a new holdout.
Loick review: required

### D-023 | 2026-11-29 | Data access (constitution v1.4)
Decision: data comes from a read-only connection to the company database over NordVPN Meshnet, through Python (`psycopg` 3.3.9 in `.venv`, Python 3.10.6). pgAdmin isn't needed for the research. Every session is forced read-only with a 5-minute statement cap. Only committed SQL files with explicit column lists are used, and only the Stage 1 pull connects. Analysis runs on dated snapshots.
Why: Loick confirmed the database as the data source. Snapshots keep results reproducible and the holdout meaningful. Explicit column lists keep personal data out even if the role can read it.
Alternatives considered: analysing on the live database (rejected: results change under you, and it loads the company's PC); `SELECT *` exports (rejected: they could pull encrypted personal columns).
Reversible: yes.
Loick review: recommended

### D-024 | 2026-11-29 | Data access via Cloudflare (constitution v1.5)
Decision: the database connection runs through a Cloudflare Access TCP tunnel (`db.bas-canada.ca` to `localhost:15432`) instead of NordVPN Meshnet. The pull rules in 8.2 are unchanged.
Evidence: `scripts/check_connection.py` on 2026-11-29 showed:
- connected as `research_loick_ro` to PostgreSQL 18.6, read-only session;
- 66 readable tables, granted column by column, including `aq_*` and `section_*` tables that aren't in the platform document of 2026-11-20;
- 6 flagged columns, all false positives (payment status and amounts of the company's own purchases, and a `has_buyer` yes/no flag). No buyer, billing, email or barcode column is readable.

The checker was fixed to count tables with column-level grants (`has_any_column_privilege`).
Impact: the `section_*` and `aq_*` tables may provide the section-level prices the prior run lacked (its D-004), which would make Model A0 and the AQ entry test possible. To be checked in Stage 1.
Reversible: yes.
Loick review: recommended

### D-025 | 2026-11-29 | Data preview before the sample split (exception, at Loick's request)
Decision: before G0 and before the sample split, Loick asked to see what the data looks like. `scripts/preview_tables.py` showed column names, types, estimated row counts and 3 unordered sample rows for: events, ticker_series_daily, ticker_sales, signals, section_snapshots, section_sales_daily, aq_listing_daily. Nothing was saved. Nothing was aggregated or charted: no averages, trends or relationships.
Why: understanding the layout is needed to write the Stage 1 queries. Three arbitrary rows carry no usable information about which signals move prices.
Rule waived: programme section 3, "the split is committed before anyone looks at the data", in this limited form only.
Seen, for the record (structure only):
- `section_snapshots` holds section-level asks (min, median, max, average; before-fee and all-in) per event per time slot;
- `ticker_sales` has `listed_at` and `price_changes`;
- `aq_listing_daily.price` looks like it's stored in cents (to be verified in Stage 1).
Reversible: n/a.
Loick review: recommended

### D-026 | 2026-11-29 | 002-data-pull / Stage 1 handling rules
Decision:
1. **Snapshot 2026-11-29** of 25 tables, taken in one read-only repeatable-read transaction. The owner's trading tables (Indy, Automatiq sync), operations tables and Trends task tables were not pulled: the question is about market prices, and the owner's book belongs to the backlog (risk).
2. **Free-text note columns** have email addresses and North American phone numbers removed on the server before transfer (2 AQ notes had an email address; 0 had a phone number).
3. **Cutoff C = 2026-11-29.** HO-001 holds every forecast origin after it.
4. **Past or future** is decided from `event_date` in venue local time, never from `status` (6,777 past events still say "onsale").
5. **AQ prices are divided by 100** (stored in cents; median ratio 100 to Ticker's AQ get-in on 4,933 event-days).
6. **Packages:** event names containing package, hotel, VIP, parking or upgrade are flagged, and the plain event is kept, from Stage 2 on (514 duplicate groups).
7. **Venue tier "unknown"** stays its own category (51% of priced events). Never imputed.
8. **Results are reported by collection mode**, backfill vs live. The zero-change share is 35% backfilled and 31% live, which contradicts prior-run D-006 (33% vs 6%). That contradiction stays open until more live data exists.

Why: each rule follows the constitution or the brief, or keeps personal data out.
Evidence: `research/002-data-pull/outputs/2026-11-29/qc_facts.json`; `papers/WP-1-data/paper.md` section 4.7.
Reversible: 1, 3 and 4 to 8, yes. 2 is applied to every pull.
Loick review: recommended (item 8: required, since it contradicts the prior run)

### D-027 | 2026-11-29 | 002-data-pull / corrections after referee report v0.1 (supersedes D-026 items 5, 6 and 8)
Decision:
1. **The Vivid price panel splices two tables** (`src/panel.py`). From 2026-11-18, `ticker_series_daily` covers only a few hundred events a day (18 to 335), while `ticker_snapshots` covers 1,393 to 1,464. For each (event, day), the series row is kept if one exists, else the last snapshot read of the day (Toronto date). `origin` records which. The panel has 2,028 events (529 priced only in snapshots), against 1,499 in WP-1 v0.1.
2. **The two origins measure the median differently.** At equal days to show, live snapshot medians are unchanged from the previous day far more often than live series medians (3 to 7 days out: 36% vs 15%; 7 to 14 days: 46% vs 27%). 80% of snapshot medians are whole dollars, against 55% in the series. Rule: **never compute a price change across an origin switch** (1,179 of 96,739 daily changes), and report results by origin.
3. **Collection mode:** "live" = dated 2026-11-18 or later; "backfill" = earlier. Prior-run D-006's 6% live figure is consistent with live *series* rows (14% here). The supposed contradiction came from mixing origins. This supersedes D-026 item 8.
4. **Split draw 2** (seed 20261130): the 51 performers priced only in snapshots, drawn before any Stage 2 code existed. The 205 draw-1 assignments were verified unchanged. The split is now 256 performers: X 132 (1,145 events), K 124 (883 events).
5. **Horizon feasibility has two readings, and both are reported.**
   - *Literal* (brief 3.3): at least 150 events, with realized targets spanning at least a seasonal cycle. 1 week: 1,733 events over 54 weeks. 1 month: 1,258 events over 56 weeks. So "estimable" for All and US.
   - *Effective:* 92% of 1-week pairs (87% of 1-month pairs) fall in the 15 (11) weeks that have at least 100 pairs, all in autumn 2026. So the seasonal span rests on a thin tail of a few events a week.
   - Headline verdict: **"estimable on the literal rule, effectively thin"**. Results must say which reading they rely on.
6. **AQ units:** divide by 100 only for `aq_listings.price`, `aq_listing_daily.price` and `retail_price`, and `aq_listing_changes.price` and `prev_price` (cents). `ticker_snapshots.aq_*` and `section_snapshots` rows with source `aq_b2b` are already in dollars. This supersedes D-026 item 5.
7. **Duplicates and packages:** 514 groups share artist, venue and start time. 120 contain a priced event, and in 8 of them more than one event is priced, each with its own Ticker event id. Rule: keep every priced event. Flag a name matching the add-on list (package, hotel, VIP, parking, upgrade, suite, reservation, pass, add-on) and exclude it from the main sample in Stage 2, with a robustness check that includes it. This supersedes D-026 item 6, whose list caught none of the priced duplicates.
8. **Register corrections:**
   - S05 (Google Trends) moves from parked to partial, with a missingness flag (brief 3.4).
   - S12 covers 2.1% of priced events, not 24.5%.
   - S25 to S27 were proposed after the data arrived (structure seen, no relationships), so they are treated as **data-found**: tested on K only, at |t| ≥ 3.
9. **Manifest:** full SHA-256 values are now recorded. `scripts/verify_snapshot.py` re-verifies every file (25 of 25 OK) and writes `docs/DATA_DICTIONARY.md`.

Why: the referee report v0.1 (`papers/WP-1-data/referee-v0.1.md`) found these problems, and each was verified independently before being fixed.
Evidence: `research/002-data-pull/outputs/2026-11-29/qc_facts.json`.
Reversible: 1, 2, 3 and 5 to 9, yes. 4 can't be undone without a new holdout.
Loick review: required (items 1, 2 and 5 change what the price target is and how strong the evidence can be)

### D-028 | 2026-11-29 | 002-data-pull / corrections after referee report v0.2 (refines D-027)
Decision:
1. **Horizon feasibility counts exclude pairs whose origin and target come from different sources**, as D-027 item 2 requires.
   - Counts: 1 week, 1,703 events and 11,936 pairs (1,018 excluded); 1 month, 1,147 events and 6,721 pairs (850 excluded).
   - Dense-week share: 91.5% (1 week) and 84.9% (1 month).
   - Sensitivity, weeks with at least 50 / 100 / 150 pairs: 26 / 15 / 10 (1 week) and 22 / 11 / 6 (1 month). The verdict "estimable on the literal rule, effectively thin" holds at every threshold.
   - **Under the embargo, only 11 dense weeks can test a 1-week forecast, and 3 can test a 1-month forecast** (a dense origin week with at least 4 earlier dense weeks whose targets had realized). So the 1-month forecast track can't be meaningfully tested out of sample in the development window. Its results stay exploratory until the history lengthens (Q-003).
2. **Add-on rule:**
   - The list is package, hotel, VIP, parking, upgrade, suite, reservation, "day pass", "N-day ticket", "N-day pass" and add-on. Plain "pass" is dropped: it flagged "DJ Cassidy's Pass The Mic Live!".
   - 8 priced events are flagged: a 2-day pass, 6 suite reservations and a 3-day ticket. This covers the add-on side of every priced duplicate group that has one.
   - Duplicate counts include groups with no show date: 524 groups, 1,066 rows.
3. **Panel:** the last snapshot read of a day is taken as a whole row (`drop_duplicates`), not column by column, and Vivid's as-of time is kept. 16% of retained snapshot rows carry an as-of time on the previous day.
4. **Columns stored in cents** (this supersedes D-027 item 6's list):
   - `aq_listings`: `price`, `retail_price`, `face_value`;
   - `aq_listing_daily`: `price`, `retail_price`;
   - `aq_listing_changes`: `price`, `retail_price`, `prev_price`.
5. **Bucket labels:** D-027 item 2's "3 to 7 days" and "7 to 14 days" mean 4 to 7 and 8 to 14 days.
6. **The live same-source stickiness comparison is restricted to consecutive days.** No share moved by more than 0.4 points.
7. **The pre-show archive rewrites rows.** 19,871 of the 19,872 stored rows of the 126 archived events carry a fetch time of Nov 23 or later. Stored values are not first-collected values, so fetch time can't tell collection mode for archived events. Mode stays date-based (D-027 item 3).
8. **Departures from the programme, logged:**
   - (a) Stage 1 ran before G0. Loick said "let's start the process" (2026-11-29), and Stage 1 tests nothing. This is also why S25 to S27 count as data-found.
   - (b) The pull streamed each table through a server-side cursor in 50,000-row chunks, not date chunks (constitution 8.2 rule 3). The whole pull took 1.6 minutes in one transaction.
9. **Owner-related columns inside pulled tables:** `section_universe.indy_event_id` and `from_inventory`, and `aq_listings.my_listing`. They are flags and ids, not personal data.
10. **Personal data:** `qc.py` now scans every text column of every table for email-like strings: 0 found. 2 notes were redacted on the server.
11. **Reproducibility:**
    - The manifest now holds full SHA-256 values for the data and the SQL. The data hashes were filled in after the pull, verified against the original 16-character prefixes.
    - `split.py --check` verifies both draws without writing: both reproduce, and no priced performer is unassigned.
Evidence: `research/002-data-pull/outputs/2026-11-29/qc_facts.json`; `papers/WP-1-data/referee-v0.2.md`.
Reversible: yes.
Loick review: required (item 1: the 1-month forecast track can't be tested in development)

### D-029 | 2026-11-29 | Horizons (Loick; constitution v1.6)
Decision: the forecasting horizons become **1 day and 1 week (both headline), with 2 weeks as a secondary check**. The 1-month horizon is dropped. This supersedes the horizon rule in constitution section 11 and brief section 3.3, and makes D-028 item 1 moot for 1 month.
Why: Loick's call, after seeing the fair-test evidence by horizon on snapshot 2026-11-29 (Monday origins for 1 week and longer, daily origins for 1 day; same-source pairs only). Dense origin weeks and embargo-testable weeks:
- 1 day: 34 and 29;
- 1 week: 15 and 10;
- 2 weeks: 13 and 7;
- 1 month: 11 and 2.

These week counts use calendar weeks, so they differ by one from D-028's Monday-week counts (11 and 3).
Caveats:
- At 1 day, many prices don't move (14% to 50% of daily changes are zero, depending on source), and the break-even hurdle (about 7.3%) is rarely reachable in a day. So the 1-day horizon serves mainly the driver track, and week-ahead is closer to a trading decision.
- The 2-week results will rest on the fewest test weeks and are reported as secondary.
Reversible: yes.
Loick review: n/a (Loick's decision)

### D-030 | 2026-11-29 | Price target confirmed (Loick)
Decision: Loick accepts D-027 items 1 to 3. The daily Vivid price splices the end-of-day series with the intraday snapshots (series first). Every row is tagged with its source; no price change is computed across a source switch; results are reported by source.
Why: it keeps all 2,028 priced shows without mixing two measurements in one change.
Reversible: yes. Revisit if the owner or Ticker explains how each product computes its median (Q-007).
Loick review: n/a (Loick's decision)

### D-031 | 2026-11-29 | G0 part a: materiality threshold (Loick)
Decision: a signal is material if a one-standard-deviation move shifts the expected log price change by **at least 0.25 percentage points**, or the probability of clearing break-even by at least 1 point. The same bar applies at 1 day, 1 week and 2 weeks. This replaces the proposed 0.5 points and 2 points (`RESEARCH_PROGRAMME.md`, section 5).
Why: Loick chose a looser bar, to favour understanding what moves prices. The probability bar was halved with it to stay consistent. Loick can restore 2 points if he prefers.
Reversible: yes, until Stage 3 results are seen. After that, only with a logged reason.
Loick review: n/a (Loick's decision)

### D-032 | 2026-11-29 | Gate G0 passed (Loick)
Decision: G0 is passed.
- **(b)** The 24 registered signals (S01 to S24), with their expected signs and base measures, are approved as listed and locked.
- **(c)** S25 (Spotify listeners in the show's city), S26 (time to sell) and S27 (seller price cuts) are added under the data-found standard: tested on K only, at |t| ≥ 3, and replicated.
- **(a)** The materiality bar is set by D-031.
- Horizons: 1 day and 1 week, with 2 weeks secondary (D-029).

Why: Loick reviewed each part in turn (4a, 4b, 4c) on 2026-11-29.
Impact: Stage 2 can start on the exploration set X. From here on, changing a registered signal or its base measure is a logged departure from pre-registration.
Reversible: only with a logged decision.
Loick review: n/a (Loick's decision)

### D-033 | 2026-11-30 | 003-signal-identification / Stage 2 choices
Decision:
1. **Sample:** Stage 2 ran on X only. 1,138 priced events and 132 artists; the 7 priced add-on events in X were excluded (D-028).
2. **Shared code:** targets and signals now live in shared code, covered by 5 leakage tests (`src/targets.py`, `src/signals.py`, `tests/`).
3. **Lifecycle adjustment:** each price change has the X mean subtracted for its horizon × days-to-show bucket × venue tier. For the venue-tier comparison itself, the adjustment uses days to show only.
4. **Correlations** between signals are reported only for pairs with at least 30 shared rows. The first run showed S21 at ±1.0 with S06 and S18 on 7 shared rows: an artefact, because AQ prices exist only from Nov 17.
5. **Driver-track caveat for listings (dS06):** the listings change in the same window is strongly negative against the median change (IC −0.13 to −0.23). It may be partly mechanical: new or removed listings shift the median (a composition effect). Stage 3 must report it separately from forecast results, and test it on the cheapest ask as well.
6. **Not run in Stage 2:**
   - S11 (status changes) and S21 (AQ discount): fewer than 3 usable weeks.
   - S25: needs a city mapping.
   - S27: 4 days of data.

   All four are reported as "not yet estimable".
7. **Count:** 78 exploration statistics are logged in `research/TRIALS.md`. 14 of the 54 with a t-ratio reach |t| ≥ 2, against about 3 expected by chance.
8. **G2:** no new data-found candidate is added. Every signal going to Stage 3 is already registered, with its mechanism, expected sign and base measure (D-032).

Evidence: `research/003-signal-identification/outputs/2026-11-29/explore_facts.json`.
Reversible: yes.
Loick review: recommended (item 5)

### D-034 | 2026-12-01 | 003-signal-identification / revisions after referee report v0.4 (refines D-033)
Decision:
1. **Artist dependence.** Every IC is also reported on artist-level cross-sections: one row per artist per date, at least 20 artists. This is now the more conservative reading, because the median artist has several events per cross-section. At 2 weeks, a Newey-West t (1 lag) is reported for the overlap of Monday origins.
2. **Effect size.** Each statistic reports the change, in points, per one-standard-deviation move of the signal, for comparison with the materiality bar of 0.25 points (D-031).
3. **One-day-earlier variants of S18 and S19** (`S18_skip`, `S19_skip`), so that the signal and the target don't share the day-t price.
4. **Listings driver.** dS06 is also tested against the change in the cheapest ask. Its IC is about as strong (−0.17 to −0.18), so the cheapest ask doesn't isolate the mechanical part. The remedy for Stage 3 is a listing-level split of AQ listing changes into new, removed and repriced, once enough AQ history exists. Until then dS06 is reported as "driver, possibly mechanical". This supersedes D-033 item 5's remedy.
5. **Lifecycle reference** is the day nearest 30, preferring 30 itself (401 of 424 events). The plateau's explanation is corrected: 12% to 22% of events sit exactly at the reference price on any given day between 19 and 43 days, with rises and falls balanced around them.
6. **Seat quality.** Rows are compared within the same section and day, as well as within the event-day.
7. **Ask-to-trade.** The ratio counts priced sales only, and it is read as **mostly selection** (which tickets sell), not as a discount on a given listing.
8. **Base measures fixed for G2** (completing D-032):
   - **S04:** the 4-week growth of 7-day Wikipedia sums. The 1-week version is a secondary variant only, and decay uses S04 4-week.
   - **S03:** the mean of the 4-week growths of Spotify followers, Instagram followers, YouTube subscribers and TikTok followers, requiring at least 2 of the 4. Spotify followers and YouTube subscribers correlate at 0.69. That gets checked before Stage 3 builds the index.
   - **S12:** the log of the Ticketmaster minimum face value.
   - **S13:** a US dummy.
   - **S14:** the GA share of the event-day's completed sales.
   - **S15:** the within-section row premium on completed sales.
   - **S24:** month-of-show dummies.
9. **Stage 3 list.** The register now carries `to-test` or `not estimable yet` for every signal (`research/SIGNAL_REGISTER.md`, "Stage 3 list").
10. **K handling, stated exactly.** K rows are read from disk with the full tables and dropped before any computation. The code asserts that the targets contain only X events. No K row enters any statistic.
11. **Trials.** 72 ledger rows (52 of them also with a raw-change IC) plus 12 extra decay statistics. The first run behind D-033 item 4 is logged as superseded: the only statistics that changed were the S21 correlations.
12. **Known limits, stated in the paper:**
    - S20, S26, S11 and S21 use everything dated on Toronto day t, which can overlap the 1-day target window;
    - S23 counts every event in the snapshot, including ones announced after the origin;
    - S20 has a structural break on Nov 6, when StubHub sales start.
Evidence: `research/003-signal-identification/outputs/2026-11-29/explore_facts.json`; `papers/WP-1-data/referee-v0.4.md`.
Reversible: yes.
Loick review: recommended

### D-035 | 2026-12-01 | Correction to D-034 item 5
Decision: the share of events sitting exactly at the reference price between 43 and 19 days before the show (day 30 excluded) is **12% to 37%**, not 12% to 22%. The median is exactly zero on every day from 43 to 12 days except 17, 18 and 21.
Evidence: `research/003-signal-identification/outputs/2026-11-29/lifecycle.csv`.
Reversible: n/a.
Loick review: no

### D-036 | 2026-12-01 | 003-signal-identification / revisions after referee report v0.5
Decision:
1. **Fair checks by signal level.** Show-level signals (S06, S07, S10, S13, S18 to S20, S23, S26) are checked **within artist**: signal and change demeaned within each artist that has at least 2 events on the date. Artist-level signals (S02 to S05) are checked at **artist level**.
   - S18 within artist: IC −0.139 (t −4.3) at 1 week, and −0.114 (t −3.1) measured a day earlier. That reverses D-034's reading that S18 "doesn't survive": the artist-level average removes the show-to-show variation S18 measures.
2. **Effect size for G3.** Materiality is judged on the **winsorized** effect: the signal z-score and the change are clipped at their 1st and 99th percentiles within each cross-section. It applies only where the effect's sign agrees with the IC. The raw effect is still reported.
3. **S04 enters Stage 3 with both registered measures** (1-week and 4-week), both in the Benjamini-Hochberg family. D-034 item 8 picked 4-week after seeing both on X, which is a selection, so this supersedes it. The 4-week measure stays the one used for decay.
4. **The S18 and S19 one-day-earlier variants** are robustness checks only, outside the multiple-testing family.
5. **Stage 3 tests for S14 and S15** (completed sales, near the show only):
   - **S15:** the within-section, same-day row-bucket premium, against zero, with event-clustered inference.
   - **S14:** the GA vs reserved premium within the event-day, against zero.
6. **Smaller changes:**
   - the dS06 vs cheapest-ask check uses the lifecycle-adjusted cheapest-ask change;
   - the sample check now compares artists against the split file;
   - the share of events at the lifecycle reference excludes events whose reference is that day (12% to 35%);
   - the front-row premium gets a 95% event-bootstrap interval (+3.9% to +13.8%).
Evidence: `research/003-signal-identification/outputs/2026-11-29/explore_facts.json`; `papers/WP-1-data/referee-v0.5.md`.
Reversible: yes.
Loick review: recommended (item 2 sets how G3 reads materiality)

### D-037 | 2026-12-04 | 004-hypothesis-tests / Stage 3 choices and departures
Decision:
1. **Design as pre-registered** in `research/004-hypothesis-tests/PLAN.md` (commit `01f6168`, before any result): one regression per signal × horizon × track on X+K (S26 on K only); controls for days-to-show bucket, venue tier and month; winsorized change and signal, the signal standardized; three SEs (artist, two-way artist and week, Driscoll-Kraay), the largest is the headline; Benjamini-Hochberg at q = 0.10 over the pre-specified family.
2. **Family size is 55, not the 56 planned.** S15 (front-row premium) has 27 artists, under the plan's 30-artist coverage rule, so it is "can't tell" and leaves the family. The first run applied the rule to S14 only, a coding error against the plan; it is fixed and the first run is logged as superseded (TRIALS).
3. **Added after the first run, robustness only, outside the family:** S14 on GA sales that are not floor or pit standing (`S14_nonfloor`). Reason: 75% of the GA sales in the S14 test are floor or pit sections, so S14 mostly measures location near the stage rather than the registered mechanism (GA tickets trade more easily).
4. **Shared code, no change in results:**
   - seat parsing moved from `explore.py` to `src/seats.py`, and the one-day-earlier variants of S18 and S19 to `src/signals.py` (`skip_variants`);
   - the S20/S26 sales window in `signal_frame` is now joined day by day instead of joining all of a show's sales and then filtering (the X+K run took 40 minutes);
   - `explore.py` rerun after each change: `explore_facts.json` byte-identical.
5. **Time profile disclosed:** origins run from 2025-10-27 to 2026-11-28, but about 90% of the rows date from September to November 2026, and about 83% come from backfilled rather than live collection. Mode wasn't a pre-specified robustness split.
6. **Verdicts are mechanical, from the headline test only.** Robustness results don't change a verdict. Where they disagree, the paper flags the signal and the G3 recommendation says so.
Evidence: `research/004-hypothesis-tests/outputs/2026-11-29/tests_facts.json`, `test_table.csv`.
Reversible: yes.
Loick review: required at G3 (items 3 and 6 feed the sign-off)

### D-038 | 2026-12-04 | 004-hypothesis-tests / revision plan after referee report v0.1 (committed before the revised results)
Decision:
1. **The headline tests and verdicts don't change.** Everything below is robustness or disclosure, outside the BH family, and every new statistic is a trial.
2. **New robustness checks**, decided after the referee report and before running them:
   - **Degrees of freedom:** for each family test, also a p-value with df = (number of origin weeks holding 90% of the test's rows) − 1, and BH over the family on those p-values. A pass that fails under it is flagged "knife-edge".
   - **Cheapest-ask target:** the forecast passers (S19, S18, S02, S20) against the change in the cheapest ask (`y_floor`), the price nearer to what a buyer pays.
   - **Origin-date fixed effects** in place of the month control, for every passing signal.
   - **Live collection only** at 1 day for the passers, reported even under the 4-week coverage rule (live rows start on 2026-11-18), labelled "thin".
   - **X only**, for every passing signal (the referee asked for it on dS02).
   - **S19:** with S19 and S19_skip on common rows; with S18 as an added control; and with the target measured from t + 1 (h = 7 and 14), so the target never starts at the day-t median.
   - **S20** at 2 weeks with sales in (t − 8, t − 1] (the value at origin t − 1).
   - **Driscoll-Kraay with 5 lags** at 1 day for the passers.
   - **S14:** floor GA against reserved floor seats, within the event-day.
3. **Drop rule, committed before seeing the results.** A signal that passes the headline rule is recommended for dropping at G3 if, in any of K only, the fair check or untrimmed, its estimate at the passing horizon has the opposite sign or is below one third of the headline. Applied to every passing signal alike. Loick decides.
4. **Prior-run label, rule stated.** A signal is "in development only, confirmation only in time" if the register lists `prior-run` as its source, or it is the driver version of such a signal. So S02, S03, S04, S06, S10, S13_us, S18 and the drivers dS02, dS03, dS04 and dS06. This adds dS02, dS03 and dS04 to the label (previously only dS06). K is not called "unseen" for them.
5. **Trial IDs.** The first run keeps E-247 to E-481. The current run is renumbered from E-482. Its outputs were overwritten, which is now stated in TRIALS.
6. **Corrections without new tests:**
   - the dS06 cheapest-ask sentence is removed: the cheapest ask is the price most exposed to a mechanical channel (D-034 item 4);
   - S14's mechanism is "not separable from location" rather than "not supported";
   - the pass count follows the mechanical rule, with recommendations given separately;
   - the break-even model results are reported for all 55 tests;
   - premia are given as ratios (43.4 log points is 54%);
   - break-even shares are on all rows;
   - backfill shares are given at every horizon.
7. **Stage 2 rerun record (referee question 6):** `explore_facts.json` SHA-256 after the code moves of D-037 item 4: recorded with the revised results.
8. **Environment:** `linearmodels` 7.1 installed (free, open source) for a Driscoll-Kraay reference test; `requirements.txt` regenerated from the environment (it lacked scipy, statsmodels and pytest).
Evidence: `papers/WP-2-tests/referee-v0.1.md`.
Reversible: yes.
Loick review: recommended (item 3 shapes the G3 recommendations)

### D-039 | 2026-12-04 | Autoregressive terms and the daily ranking (Loick)
Decision:
1. **Autoregressive benchmark in Stage 6:** forecast-track models must also beat a model of each show's own past median changes (1, 7 and 14 days) with the lifecycle buckets, on the same rows. This is a benchmark, not a hypothesis, so it doesn't enter any BH family.
2. **Autoregressive variants of S18 in Stage 4,** only if S18 passes G3: the 1-, 7- and 14-day own changes together, and the level against the trailing 4-week average. Each variant counts as a trial. Because the prior run saw price momentum, any gain from them can only be confirmed in time (HO-001 or the forward test).
3. **The operational goal is a daily ranking:** each morning, after the data delivery from the owner's agent, score every live show with the frozen model and commit the ranking before outcomes are known. It is the Stage 7 forward test, run daily, in shadow mode until G7.
4. **The ranking's target is still open (Q-011):** the median ask (D-030) is not what a buyer pays.
Evidence: Loick's request of 2026-12-04; Stage 3 robustness (S19 predicts the median down but the cheapest ask up).
Reversible: yes.
Loick review: given (items 1 to 3); item 4 open

### D-040 | 2026-12-04 | 004-hypothesis-tests / after referee report v0.2 (departures from D-038, logged before running)
Decision:
1. **Two more robustness checks, not in D-038:** the cheapest-ask reading of S19 gets the same shared-price checks as the median reading:
   - S19 and S19_skip against the cheapest-ask change on common rows;
   - the cheapest-ask change measured from t + 1 (h = 7 and 14).
   Until they're in, the cheapest-ask result is provisional.
2. **Logged after the fact:** S18 with the target from t + 1 was run in the D-038 revision but wasn't listed in D-038. It is a trial (E-482 onward) and is now recorded here.
3. **Trial IDs:** an intermediate run reused E-482 to E-802 with identical statistics except an empty df-sensitivity column. It stays counted. The order of runs against commits isn't provable from git: the D-038 commit time (15:48) and the run logs are the only record.
4. **S14 wording:** "passes the registered test; mechanism unresolved". The location reading is put to Loick as a question at G3, not adopted.
5. **Wording fixes:**
   - "live only" means the last 11 days of origins (2026-11-18 to 2026-11-28): backfill and live are split by date, so the Stage 7 collection-mode split stays confounded with time;
   - the knife-edge df is min(weeks holding 90% of rows, artists) − 1.
Evidence: `papers/WP-2-tests/referee-v0.2.md`.
Reversible: yes.
Loick review: no

### D-041 | 2026-12-04 | Gate G3, decision 1 of 4: the passing list (Loick), and a segmentation addendum
Decision:
1. **Signals that go forward to Stage 4** (Loick, at G3):
   - S19 (cheapest-to-median gap, forecast);
   - S02 (Spotify listener growth, forecast; provisional, prior-run);
   - dS06 (listing change, driver; provisional);
   - S18 (last week's move, forecast; provisional and knife-edge);
   - dS03 (follower change, driver; provisional and knife-edge);
   - S20 (completed-sales volume, forecast, 2 weeks only; inconsistent across the halves).

   Loick chose to keep S20, against the recommendation to leave it out.
2. **Segmentation addendum (Loick's request: genre subgroups, with Simpson's paradox in mind),** set before any segmented result is computed:
   - **Genre** from `performers.category` (one per artist), grouped so that each group has enough artists:
     - Rock (Rock, Metal, Alternative, Folk);
     - Country (Country, Rodeo);
     - Hip-Hop/R&B;
     - Pop/Dance (Pop, Dance/Electronic);
     - Other (every other value, including Undefined and missing).
   - **Artist size** as a second split: terciles of Spotify monthly listeners in `performer_tiers` (a snapshot value; used only to group artists, never as a signal).
   - **For each passing signal**, at its passing horizons:
     - (a) the headline regression with genre fixed effects added;
     - (b) the same regression within each group;
     - (c) a heterogeneity test across groups (Cochran's Q on the group estimates).
   - **A Simpson's-paradox flag:** the pooled sign differs from the sign in most groups holding most of the rows, or the genre-effects estimate reverses the pooled sign.
   - **Rules:** robustness only, outside the BH family, every statistic a trial. Groups with fewer than 15 artists are reported as "can't tell".
Evidence: WP-2 v0.3; Loick's answer at G3.
Reversible: yes.
Loick review: given (item 1); item 2 at Loick's request

### D-042 | 2026-12-04 | Gate G3, decision 2 of 4: dS02 dropped (Loick)
Decision: dS02 (Spotify listener change over the same window, driver) is **rejected at G3** under the drop rule of D-038: K only +0.04 (t 0.2) and one weight per artist −0.06 (t −0.2), against +0.37 on the headline. S02 (Spotify growth as a forecast) is unaffected.
Evidence: `research/004-hypothesis-tests/outputs/2026-11-29/tests_facts.json` key `d038_flags`.
Reversible: yes (it can be re-tested in time, at Stage 6).
Loick review: given

### D-043 | 2026-12-04 | Gate G3, decision 3 of 4: S14 carried, mechanism open (Loick)
Decision: S14 (GA vs reserved, within the event-day, completed sales) **passes G3 as registered, with its mechanism open.** Location near the stage (75% of the GA sales are floor or pit) and the registered mechanism (GA trades more easily) can't be separated on current data. Re-test when seat-level data arrives (Q-009). It is a level (hedonic) result, so it enters Stage 4 only for price-level models, not for price-change forecasts.
Evidence: WP-2 v0.3, section 7 (GA).
Reversible: yes.
Loick review: given

### D-044 | 2026-12-04 | Gate G3, decision 4 of 4: seat-premium bar, and G3 passed (Loick)
Decision:
1. **Materiality for seat premia** (price differences between seats of the same show): **1%** (1 point), the same 1-point figure as D-031. It changes no current verdict.
2. **Gate G3 passed** (Loick, 2026-12-04), with D-041 to D-044:
   - **pass:** S19, S02, dS06, S18, dS03, S20 (2 weeks only) and S14 (level; mechanism open);
   - **rejected at G3:** dS02 (drop rule), and the signals rejected by the pre-registered rule: S03, S04_1w, S04_4w, S05, S06, S07, S09, S10, S13_us, S23, dS04 and S26;
   - **can't tell:** S15;
   - **not estimable yet:** S11, S12, S21, S24, S25, S27.

   Prior-run signals (S02, S18, dS06, dS03) stay provisional until confirmed in time.
3. **Before Stage 4:** the segmentation addendum (D-041 item 2) runs on the passing signals.
Evidence: WP-2 v0.3; `research/004-hypothesis-tests/REPORT.md`.
Reversible: yes.
Loick review: given

### D-045 | 2026-12-04 | Segmentation results, and DataIQ assessed
Decision:
1. **Segmentation (D-041 item 2) changes no G3 verdict:**
   - no Simpson's-paradox flag;
   - genre fixed effects leave every passing signal's estimate essentially unchanged.
   - **Heterogeneity across genres:** S19 at 1 week (p 0.031) and dS03 (p 0.011), out of 24 Q tests.
   - **S02** is clearest for small and medium artists.

   Any genre or size interaction enters Stage 4 only with a written hypothesis (programme, Stage 4). WP-2 goes to v0.4 with section 7b.
2. **DataIQ (Automatiq)** was assessed from public pages only (`docs/handoff/2026-12-04-dataiq-assessment.md`):
   - **What it offers:** section-level live get-in across AQ and three retail exchanges, daily historical get-in per event (no AQ or Vivid history), and time-stamped broker sales by section.
   - **Unknowns:** rate limits, price and history depth.
   - **Rules until the provider answers Q-012:** no calls. When the key arrives, a one-off read-only sample before any bulk pull, and no paid calls without the owner's approval.
Evidence: `research/004-hypothesis-tests/outputs/2026-11-29/segmentation_facts.json`; the DataIQ OpenAPI spec (public).
Reversible: yes.
Loick review: recommended (item 2)

### D-046 | 2026-12-04 | DataIQ sample pull (Loick's request)
Decision: with the key in `.env` (never printed or committed), 11 read-only calls were made to see the data's shape: no bulk export, 3 seconds apart, an honest client name. A first attempt to fetch the public spec with a browser-like client name was blocked by the session's safety check and dropped; every call since identifies itself as a research script. The findings are in `docs/handoff/2026-12-04-dataiq-assessment.md` ("Sample pull"). No DataIQ data enters any analysis until the provider answers Q-012 (history depth, limits, terms) and a linking method to our shows is validated.
Evidence: `data/raw/dataiq-sample-2026-12-04/calls.json` (not committed).
Reversible: n/a.
Loick review: recommended

### D-047 | 2026-12-04 | 005-features / Stage 4 choices (before any result; Loick asked to proceed without decisions from him)
Decision:
1. **Normalize within days-to-show bucket × origin date**, not calendar week: a weekly cell uses later days of the same week for daily origins (look-ahead). This departs from the programme's wording.
2. **Neutralize by a cross-sectional regression at each origin date** on bucket and tier dummies. The per-date intercept absorbs the market factor, and only same-date data is used.
3. **The default feature set for Stage 5 is fixed by rule** in `research/005-features/PLAN.md`: the neutralized base measures plus the S18 autoregressive set (D-039) and S02 × small venue (H6). Variants are robustness only.
4. **The S02 × artist-size interaction** is labelled data-informed (from D-045). It is a flagged candidate only.
5. **The point-in-time test is a truncation test** on raw tables cut at three dates. Static tables are a documented exception.
Evidence: `research/005-features/PLAN.md`.
Reversible: yes.
Loick review: recommended (after the fact; G4 is unattended)

### D-048 | 2026-12-04 | 005-features / the combine rule fired
Decision: the plan's combine rule (|Spearman ρ| ≥ 0.7 between default features on the 1-week rows) fired for S18_r14_R and S18_lvl_R (ρ 0.842). They are replaced in the default forecast set by **S18_long_idx**, the mean of their z-scores within each origin date (point in time). No other pair reached 0.7. The VIF was already at most 7.97 before combining, so G4's VIF check passed either way; combining follows the rule, not a VIF failure.
Evidence: `research/005-features/outputs/2026-11-29/features_facts.json` key `combine_rule`.
Reversible: yes.
Loick review: no

### D-049 | 2026-12-04 | Look-ahead found by the G4 truncation test: S20 coverage and artist-size cutoffs (fix before rerunning)
Decision:
1. **S20 (completed-sales volume)** decided between 0 and missing by whether the event had **any** sale in the whole snapshot, including sales after the origin.
   - **The flaw:** an event whose first sale came later was scored 0 instead of missing. This look-ahead was present in Stages 2 and 3 (and so in S20's G3 pass at 2 weeks).
   - **The fix:** S20 exists from the event's first recorded sale on, using only sales dated on or before t.
   - **Rejected alternative:** "0 for every event after the sales feed starts", because the tracking table only goes back to 2026-11-17, so whether an event's sales were collected earlier is unknowable.
2. **Artist-size terciles** were computed over the artists in the sample, so they shifted with the sample.
   - **The fix:** they are now computed over the whole platform tier table, a fixed snapshot list documented as a static-table exception.
   - **Scope:** this changes the Stage 3 segmentation's size groups and the data-informed S02 × size feature.
3. **Reruns, in order:** Stage 2 (`explore.py`), Stage 3 (`hypothesis_tests.py` and `segmentation.py`), Stage 4 (`features.py`, `pit_check.py`). Every changed number is reported with an inline correction note in WP-1 and WP-2. Any G3 consequence for S20 goes to Loick.
Evidence: `research/005-features/outputs/2026-11-29/pit_check.json` (first run: S20 and size mismatches at all three cutoffs).
Reversible: n/a (a bug fix).
Loick review: required if S20's G3 verdict changes

### D-050 | 2026-12-04 | S20 rejected at G3 after the look-ahead fix (Loick)
Decision: with S20's coverage corrected (D-049), S20 at 2 weeks is +1.58 points (t 2.6) with a BH-adjusted p of 0.147 (was 0.013), on 1,679 rows (was 6,337). Under the pre-registered rule it is **rejected**. Loick confirms: S20 is **rejected at G3**, which revises D-041 and D-044, and leaves the Stage 5 default feature set. It can be re-tested with a longer sales history (e.g. DataIQ's sales feed, Q-012).
- **Rest of Stage 3:** no other verdict changed; BH-adjusted p-values on other signals moved by at most 0.019; 16 of 55 tests are significant (was 17).
Evidence: `research/004-hypothesis-tests/outputs/2026-11-29/tests_facts.json` (rerun after D-049).
Reversible: yes.
Loick review: given

### D-051 | 2026-12-04 | 005-features / revisions after referee report v0.1 (WP-3 Part A)
Decision:
1. **"Point in time" is qualified everywhere as "on observation dates".**
   - **The fact:** the backfilled archive was collected on or after 2026-11-17. The median daily-series row was fetched 19 days after its date (31 for the Vivid rows), and 100% of series and sales rows dated on or before 2026-11-10 were fetched on or after 2026-11-17.
   - **What the test proves:** the code uses no later-dated row. It doesn't prove that the values were knowable on their dates.
   - **In the live window,** 735 of 942 Vivid series rows dated 2026-11-18 to 2026-11-20 were fetched after 2026-11-20, and the panel prefers them to the same-day snapshot.
   - **What follows:** this is now stated in WP-3, REPORT and WP-2's limitations, with the numbers in `features_facts.json` (`fetch_vs_observation`). A fetch-time test inside the live window is a Stage 7 item.
2. **Catalogue wording:**
   - 27 features from passing signals, plus 5 S20 features kept for the record and marked `usable_in_models = False`;
   - the traceability check is stated as G4's rule: every feature usable in a model traces to a hypothesis that passed G3 (asserted in code).
3. **Corrections to the log:**
   - D-048's "at most 7.97 before combining" was the value before the D-049 fix; after it, 7.29;
   - the Stage 3 re-estimates after D-049 cover 24 rows, not 22;
   - the first Stage 4 diagnostics run (same IDs E-943 to E-1038, before D-049) is superseded.
4. **The S20 window logic** is moved into `sales_window_features` in `src/signals.py`, with no change in output: the diagnostics and the truncation-test results are byte-identical. A unit test now calls it with later-dated sales added.
5. **Questions for the owner** (added to Q-007's follow-up):
   - is `fetched_at` the first fetch or the last update?
   - is the backfill limited to shows still tracked on 2026-11-17 (survivors)?
Evidence: `papers/WP-3-models/referee-v0.1.md`.
Reversible: yes.
Loick review: no

### D-052 | 2026-12-04 | Publications: one research report, by stage (Loick)
Decision: at Loick's request, the working papers are replaced by **one report**, `papers/report/report.md`.
- **Structure:**
  - an abstract for the whole report;
  - one section per stage, each with its own abstract and lettered subsections;
  - descriptive data sources;
  - appendices with pictures of each data table, the table inventory, the register, decisions and trials, the review history and reproducibility.
- **Why:** WP-1 had grown a "Memo 2" above "Memo 1" and held Stages 1 and 2 under a name that said "data", which was confusing.
- **How it's built:** from section sources by `scripts/build_report.py`, with tables copied from verified outputs. The WPs stay as the review record. `RESEARCH_PROGRAMME.md` section 6 and the pi-memo skill are updated.
- **The example he gave** (an Imperial College MSc thesis) returned HTTP 403 to automated reading, so the structure follows his description and standard thesis conventions.
Evidence: Loick's messages of 2026-12-04.
Reversible: yes.
Loick review: given (the request); the report itself at v1.0

### D-053 | 2026-12-05 | DataIQ bulk pull: scope, rules and cap (Loick)
Decision: Loick approved a **capped bulk pull of DataIQ, up to 3,000 read calls**, to be run overnight on 2026-12-05 to 2026-12-06. The pull has three parts:
1. **The Eagles, P!NK and Ella Langley first** (events, history, sales, live listings), because tickets drop for them this week.
2. **The event catalogue** for concerts in the US and Canada dated after 2026-11-30, then **history and sales for as many long-dated shows as the cap allows**, shows we track first.
3. **Rules:** read-only calls only; the PUT "dump" endpoints are not used (size and metering unknown); at least 3.1 seconds between calls (the terms ban refreshing more than once per 3 seconds); an honest client name; every call logged (path, parameters, status, seconds, rows) without the key; stop on any 402, 403, 429 or a run of 5xx errors; resumable; raw pages saved unchanged under `data/raw/dataiq-2026-12-05/` (never edited, never on GitHub).
- **Why a cap:** DataIQ's price, rate limits and terms are still unknown (Q-012). The constitution (section 6) says to stop before any paid call; Loick's approval covers calls up to the cap.
- **Sharing:** the terms ban reselling the data. Sharing the folder with the team is Loick's call; whether internal sharing is allowed is part of Q-012 item 6.
Evidence: Loick's answer of 2026-12-05.
Reversible: yes (stop the job; nothing is written outside `data/`).
Loick review: given

### D-054 | 2026-12-05 | The holdout stays locked; the three artists are a forward test (Loick)
Decision: **HO-001 stays as registered** (origins after 2026-11-29). The rerun of Stages 1 to 4 uses only data up to and including 2026-11-29, now with the longer DataIQ history and the AQ tables. Formulas for the Eagles, P!NK and Ella Langley are applied to them as a **forward test**: predictions committed before the outcome, scored later on live prices.
- **Why:** this week's drops fall after the cutoff. Developing formulas on them would burn the only clean exam.
- **Limit:** three artists are too few for artist-level signals (Spotify, Wikipedia) to be estimated on them alone. Their formulas can use only show-level signals, or the coefficients from the all-artist panel.
Evidence: Loick's answer of 2026-12-05; `docs/HOLDOUT_LEDGER.md`; constitution 4.3.
Reversible: yes, by a new entry that supersedes it.
Loick review: given

### D-055 | 2026-12-05 | Selling price: the ask is not a sale (Loick, a co-worker's idea)
Decision: record, as a **question to settle in the Stage 2 rewrite**, that the price panel holds **asks**, not sales or bids. A co-worker's proposal: buy at the ask; value the later sale by applying the change in the median ask across the same tickets to the price we paid.
- **What is true in our data:** the panel is asks only; there are no bids; 45,386 completed Vivid and StubHub sales exist (9 Oct to 29 Nov); the median sale is 0.67 times the median ask and 1.41 times the cheapest ask (Section 2.D).
- **What the rewrite will test:** on shows with enough sales, does the change in the median ask, the 25th-percentile ask or the cheapest ask best track the change in the median sale price? Variants are labelled provisional until Loick chooses the mark (Q-015).
- **Fees as stated by Loick (2026-12-05):** AQ about 6.5% plus 1% interest, about 7.5% as the minimum hurdle. Exact break-even: a 6.5% fee on the sale price needs a 6.95% rise, about 8% with 1% interest (Q-014).
Evidence: Loick's message of 2026-12-05; report Section 2.D.
Reversible: yes.
Loick review: required (the mark price and the fee basis)

### D-056 | 2026-12-05 | Incident: two copies of the DataIQ pull ran at once for 19 minutes
What happened: a background runner I stopped through the tool kept running after the stop; a second, detached runner started 2 minutes later. Both ran the artist and catalogue phases from 23:16 to 23:35 UTC on 2026-12-04.
- **Effect:** 307 duplicate requests (of 712 so far), which used part of the 3,000-call cap; the combined rate averaged one call every 1.7 seconds, with up to 4 calls in 3 seconds, **faster than the 3-second rule of D-053**. DataIQ returned no error and no limit header.
- **Data:** no loss. Duplicate pages are identical requests; the loader removes duplicate rows by id (events, sales) and by show and date (history).
- **Fix:** the stray process was killed at 23:35 UTC; one process ran from then on. The pull script now takes an exclusive lock file, so a second copy refuses to start.
Evidence: `data/raw/dataiq-2026-12-05/calls.jsonl` (time stamps, duplicate keys).
Reversible: n/a.
Loick review: required (the rate breach should be mentioned if the owner talks to Automatiq)

### D-057 | 2026-12-05 | The target becomes the actual sale price, same seats (Loick)
Decision: a second study (007) predicts the change in **what tickets actually sell for**, from DataIQ's sales table, compared within the same seats (show x section x marketplace), instead of the Vivid median ask. Loick also asked for sections to enter the forecast "like real estate": which sections are in demand and which rise most.
- **Why:** asks are not sales (D-055); ask changes pass through to sale prices only about halfway (006 Part A). The sales table has 689,825 sales with section and zone up to the cutoff.
- **Correction recorded:** I first quoted 24 usable weeks for this target. With the fair rules (same section, only sales already reported at the origin, after-windows at least 18 days old at the cutoff) it is 14 at 1 week (all artists) and about 4 in the fresh confirmation half; 1,219 show-origin rows in K2 at 1 week.
- **Split:** draw 3 (seed 20261206); artists already studied go to X2 only; fresh artists are split into X2 and K2.
- **Plan:** `research/007-sales-target/PLAN.md`, committed before any test.
Evidence: Loick's messages of 2026-12-05.
Reversible: yes.
Loick review: given (the target and the section idea); the signal list awaits his look

### D-058 | 2026-12-05 | 007: 1 day and 1 week only; Stage 4 departures for point in time (Loick, Claude)
Decision:
1. **Horizons (Loick):** positions are held for a day or a week, never a month. Only 1 day and 1 week are modelled. The 1-day sale-price target compares sales on day t with the past week (at least 3 matched sales each side). The 14- and 28-day results stay in the record (PLAN amendment 2).
2. **Neutralizing on the universe (Claude, before any model result):** features are neutralized against every show that has the signal on that date, not only rows that later had a target. Which shows have a target depends on their future sales, so using only those rows would leak the future into the feature.
3. **Expanding standardization:** each feature is divided by its standard deviation over dates up to t, not over the whole sample, so it is point in time.
4. **Z3 enters raw** (log units): it is already a difference from comparables, and neutralizing it would need every section's comparables on every date.
5. **Section model:** shows with a single matched section are left out of the Stage 5 section model, because their "section minus show" is zero by construction (007 robustness, E-1141 to E-1144).
Evidence: Loick's message of 2026-12-05; `research/007-sales-target/PLAN.md` (commit a5b1c24).
Reversible: yes.
Loick review: given for item 1; items 2 to 5 for his information

### D-059 | 2026-12-05 | Refresh pull for the three artists; their data after the cutoff is for viewing only (Loick)
Decision: Loick approved a **refresh pull of DataIQ for the Eagles, P!NK and Ella Langley** (their events, daily history and sales; no live listings), **capped at 150 read calls**, in its own folder `data/raw/dataiq-refresh-2026-12-05/`, with the D-053 rules (read-only, at least 3.1 seconds between calls, an honest client name, every call logged, stop on 402/403/429, one runner at a time).
- **Use:** their sales and history after 2026-11-29 (Ella's on-sale started on 2026-12-04) may be **shown, to understand the pattern**, and are **never used for estimation**. The forward-test predictions were committed before this pull (commit 08d58bb). HO-001 is unaffected: no model is fitted or scored on these rows here.
- **Open:** the owner's Q-012 questions (price, limits, terms, sharing) are still unanswered. Loick takes the decision for this small pull.
Evidence: Loick's message of 2026-12-05.
Reversible: yes.
Loick review: given

### D-060 | 2026-12-05 | G5 signed; Stage 6 tests the parametric models plus one ML challenger (Loick)
Decision: Loick signed **gate G5** for the 007 in-sample models (every kept sign stable in 100% of expanding and rolling windows; at most 12 regressors). **Stage 6** runs on the six parametric models (show level at 1 day and 1 week, OLS and logit; section level at 1 day and 1 week) **plus one machine-learning challenger** (gradient-boosted trees) against the three programme benchmarks (no change, lifecycle curve, autoregressive). The challenger is pre-registered in the Stage 6 plan before any result; with more than 3 competing models, Hansen's test for superior predictive ability is run as the programme requires.
- **Why the challenger:** Loick wants to know whether ML adds anything, and the UI another agent is building may show both. It is judged on exactly the same walk-forward rows.
- **Holdout:** HO-001 stays locked until Loick opens it (G6).
Evidence: Loick's answer of 2026-12-05.
Reversible: yes.
Loick review: given

### D-061 | 2026-12-05 | Second read-only company snapshot (2026-12-05); holdout boundary unchanged (Loick)
Decision: Loick opened the Cloudflare tunnel and logged in; the read-only Stage 1 pull ran (`src.pull 2026-12-05`, session read-only, user `research_loick_ro`). `verify_snapshot`: 0 failures. Manifest `docs/snapshots/2026-12-05.md`; data dictionary regenerated.
- **What changed:** AQ listings 153,063 to 328,984; listing changes 257,068 to 1,028,316; AQ events 1,532 to 1,821; events 39,229 to 41,814. No coverage drop in `qc_facts.json`; email scan unchanged. Tests: 23 passed.
- **Split:** draws 1 and 2 reproduce. 24 newly priced performers stay unassigned: `split.py` has no seed for a draw 3 of the company-panel split (the name "draw 3" is already used by the DataIQ split of 007). They only have data after the cutoff, so they belong to HO-001 anyway; a seed is set if a later study needs them.
- **Holdout:** HO-001 boundary unchanged (2026-11-29). Rows after it in this snapshot are holdout data and are not used to estimate or score anything until Loick opens G6.
- **Noted for the next plan:** AQ listings carry `in_hand_date`, `stock_type` and `instant`. 92% of listings have an in-hand date after they were first seen, so `in_hand_date` alone is not a clean spec-selling flag.
Evidence: tunnel and login by Loick on 2026-12-05; verify output.
Reversible: yes (the snapshot is dated and immutable; nothing downstream changed).
Loick review: pending

### D-063 | 2026-12-05 | DataIQ business use; TRACK hides outcomes until G6; inventory read approved; paper book v1; buy edge gone at the ask (Loick)
(D-062 is the UI session's decision on branch `ui/app`, renumbered from its D-061.) Loick's answers, relayed by the UI session (obsidian-vault-c8), and results of this session:
- **Q-012 item 6:** DataIQ's terms allow business use, including a private ranking. The daily pull itself (standing approval, cap of 1,200 calls) is not yet decided.
- **TRACK screen (middle option):** shows each day's suggestions, committed before outcomes, plus run health (did the run happen, rows scored, link and data warnings). Realized outcomes, hit rates and P&L stay hidden until G6. HO-001 unchanged.
- **Inventory:** the scoring job may read `indy_inventories` read-only, with an explicit column list (no payment or buyer fields), stored under `data/` only, never on GitHub. It goes through the Stage 1 pull rules (`generate_pull_sql`, personal-data column check). Not yet pulled: it needs the tunnel and Loick's login.
- **Paper book v1 (`src/paper.py`, wired into `scripts/score_daily.py`):** the UI session's defaults are adopted, with two changes.
  - A held show with no prediction at a weekly check is **sold**. That is closest to the test, where a missing input gave a strongly negative prediction.
  - Every line records **both entry bases**: the past week's sale price (the tested basis) and the cheapest SeatGeek ask.
  - Otherwise as proposed: every 1w buy candidate opens one line, 1,000 notional, one open line per show, exits by `rules.exit_` (rule-v1), the three forward-test artists excluded.
  - Ledger `paper_trades.csv` (append-only, no owner data), open lines `paper_holdings.csv` in the holdings columns. Marks and P&L after 2026-11-29 are hidden until G6, pending Loick's confirmation.
- **008 amendment 2 (E-1203, E-1204):** paying the cheapest ask and selling at the cheap-seat sale level, the 77 positions lose at the median (-5.8% one week, -0.5% with the exit rule). So the formula is **not supported as a stand-alone buy signal**. It stays a tested forecast of sale prices, useful mainly for holdings already owned (when to sell). The paper book keeps running, because the section-level ask test (Part F) can only run forward.
Evidence: relayed answers of 2026-12-05; `research/008-walk-forward/REPORT.md`.
Reversible: yes.
Loick review: pending (relayed, to confirm)

### D-064 | 2026-12-05 | Paper-book P&L shown (looks at HO-001); mark bases (Loick, relayed)
Decision: Loick, told beforehand that it counts as looking at HO-001, chose to show the paper book's marks and P&L instead of hiding them until G6 (relayed by the UI session; ARCHITECTURE v0.6 section 11).
- **Paper book v2 (`src/paper.py`):** marks and P&L on two matching bases, both after the 6.8% seller fee and 1% a month financing on cost (pro rata):
  - **sale basis:** entry at the past week's sale level, mark at the show's past-week sale level (the tested basis);
  - **ask basis:** entry at the show's cheapest SeatGeek ask, mark at the past week's 10th-percentile sale (the cheap-seat level, as in E-1203).
  A show with fewer than 5 sales last week has no mark that day. Closes record realized P&L on both bases.
- **Holdout:** HO-001 becomes "watched" (`docs/HOLDOUT_LEDGER.md`). It stays a fair forward test only while frozen-v1, rule-v1 and paper-v2 are unchanged; any change after seeing P&L is logged and restarts the clock.
- **Open:** whether TRACK also shows realized hit rates now (the UI session is asking Loick).
Evidence: relayed answer of 2026-12-05.
Reversible: the display yes; the look at HO-001 no.
Loick review: pending direct confirmation

### D-065 | 2026-12-05 | TRACK shows realized hit rates now (Loick, relayed); supersedes the TRACK part of D-063
Decision: following D-064 (HO-001 already watched through the paper P&L), Loick chose to show realized outcomes and hit rates on TRACK, not only health checks (relayed by the UI session).
- **`scripts/outcomes.py`** writes `outcomes.csv` per run: `realized_change_pct` with the same definition as the target and `pred_change_pct`, `realizable` (enough matched sales), `n_sales_after`, window dates, and `status`.
- **Timing:** written only once the window has closed in the data. It stays "provisional" for 21 days, because about 10% of DataIQ sales arrive more than 18 days late (90th percentile of the recording lag: 18 days; median: 45 minutes). After that, "final".
- **Labels:** 1w "forward test, frozen-v1 / rule-v1"; 1d "informational".
- **Holdout:** unchanged from D-064. Nothing in `outcomes.py` feeds an estimate. Any change to frozen-v1, rule-v1 or paper-v2 after seeing outcomes is logged and restarts the forward-test clock.
Evidence: relayed answer of 2026-12-05.
Reversible: the display yes; the look no.
Loick review: pending direct confirmation

### D-066 | 2026-12-06 | Loick confirms D-064 and D-065 directly; DataIQ sales pull (cap 300) for the section test; inventory pulled
Decision (Loick, in this session):
1. **DataIQ pull for 008 amendment 3:** sales only (`/v1/sales`) for the 1,303 linked shows with section asks on 26 to 28 November. Folder `data/raw/dataiq-2026-12-05-sections/`, cap 300 calls, one runner (no other lock held), new phase `sales_ids` in `scripts/dataiq_pull.py`. Plan committed first (64218c2).
2. **D-064 and D-065 confirmed directly:** paper P&L and TRACK outcomes are shown, HO-001 watched. Their "Loick review" is now given.
3. **Inventory read approved directly:**
   - Snapshot `2026-12-05-pm` (verify: 0 failures) adds `indy_inventories`: 145 lines, 96 active, 23 columns, none with payment, buyer or note data.
   - `sql/indy_inventories.sql` is generated from column grants.
   - Link: `pos_event_id` is AQ's event id, which equals DataIQ `b2b_id`: 94 of 96 active lines link.
   - `scripts/holdings.py` writes `holdings.csv` under `data/` only (git-ignored).
Evidence: Loick's message of 2026-12-06 ("Yes to 1, 2 and 3").
Reversible: yes (snapshots immutable; nothing estimated on post-cutoff data).
Loick review: given

### D-067 | 2026-12-06 | Standing daily DataIQ pull approved, cap 1,200 calls a day (Loick, relayed)
Decision: Loick approved a standing daily DataIQ pull for paper trading and the UI (shadow), on these terms:
- read-only calls only, at least 3.1 seconds apart, honest client name, every call logged without the key;
- stop on 401, 402, 403 or 429, or a run of 5xx errors;
- at most **1,200 calls a day**;
- **one runner**, owned by the research session, with the lock file; never alongside another pull, such as the 008 amendment 3 sales pull;
- run outside 06:45 to 07:30 Toronto time and away from 03:00.
The output feeds the scoring job, the paper book and outcomes only; no model is refitted on it (HO-001 watched, D-064).
- **Before the first live run:** a live loader (sales and history from the daily folders, no cutoff, for scoring and outcomes only) and a per-day signal universe after 2026-11-29, so the inputs keep their point-in-time ranking.
- Daily folders: `data/raw/dataiq-daily/<date>/`.
Evidence: relayed answer of 2026-12-06 (Q-012 item 6 answered earlier, D-063).
Reversible: yes.
Loick review: given (relayed)
