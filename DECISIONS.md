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
