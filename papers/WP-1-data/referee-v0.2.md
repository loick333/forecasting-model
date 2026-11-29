# Referee report: WP-1, version 0.2

**Referee:** fresh Claude Code referee session, the same referee as v0.1 (did not write or edit the work) · **Date:** 2026-11-29 · **Gate:** G1 (with the G0 materials the memo submits)

## Recommendation
**Minor revision.** The revision answers the v0.1 report seriously, and on the main points it is right. The two-source panel is the correct fix, and the new finding that snapshot medians are stickier and rounder than series medians holds under every check the referee tried, including a same-event, same-day comparison. The stickiness contradiction with D-006 is gone. The horizon verdict now gives both readings and is logged for review, the AQ unit rule names its tables, S12 and S05 are corrected, S25 to S27 are held to the data-found standard, and the data dictionary and snapshot verifier exist. Split draw 2 left every draw-1 assignment unchanged and reproduces exactly. `qc.py` reruns byte-identically to the committed `qc_facts.json`.

Two problems remain that the authors should fix before G0, but neither needs another full review round. First, the horizon table counts forecast pairs that cross a source switch, which the paper's own D-027 rule forbids; the verdicts don't change. Second, the widened add-on keyword list now excludes a real show and still misses a multi-day ticket. There are also a handful of small numerical and wording errors, one of which (the duplicate counts) the response says was fixed but was not.

## Summary of the work
The paper describes a consistent read-only snapshot of 25 tables taken on 2026-11-29. The daily Vivid Seats price target is now spliced from the end-of-day series (`ticker_series_daily`) and intraday reads (`ticker_snapshots`), giving 98,803 event-days for 2,028 events and 256 headliners. The two sources measure the median differently (snapshots are unchanged day to day more often at equal days to show, and are 80% whole dollars), so changes are never computed across a source switch. The panel is wide but short in time, and both horizons are called "estimable on the literal rule, effectively thin". The paper also documents section-level and AQ data with corrected units, handling rules (D-026 revised by D-027), a 7 / 13 / 4 register classification, and an append-only second split draw for the 51 performers priced only in snapshots.

## Checklist (pass / fail / not applicable, each with evidence)
| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | No look-ahead: point-in-time and embargo tests pass and cover the features used | n/a | No features or forecasts in Stage 1. |
| 2 | Same-rows scoring for every comparison | n/a | No model comparisons. |
| 3 | Right sample: pre-specified hypotheses on X+K, data-found on K, prior-run signals only on time-based data; holdout untouched unless G6 | pass | Draw 1 (`git show 02bddfc:research/002-data-pull/sample_split.csv`, 205 rows) is unchanged in the current file: same units, same sample, same stratum, same row order, all labelled draw 1. Draw 2 adds 51 new units, none overlapping draw 1, with no duplicate ids. The referee reproduced draw 2 in memory with seed 20261130 (51 of 51 identical in sample and stratum; nothing written). It was committed in `02a25d7` (21:30:23), and no Stage 2 code exists (`research/` holds only `002-data-pull`). S25 to S27 are now data-found (K only, abs t at least 3). HO-001 untouched. |
| 4 | Every trial logged in `research/TRIALS.md`; multiple-testing adjustment uses the full count | n/a | No trials; `TRIALS.md` has only its header. |
| 5 | Standard errors suit the dependence | n/a | No estimates. |
| 6 | Claims match the numbers: every sentence in the summary and abstract is supported by a table | **fail** (small) | Almost every number matches `qc_facts.json`. Exceptions: the horizon table includes cross-source pairs (major 1); "514 groups (1,066 rows)" is still mixed (minor 1); "1,393 to 1,464" (minor 2); "55% to 57%" (minor 4). |
| 7 | Every coefficient has a correct plain-English reading, with its base and units | n/a | No coefficients. |
| 8 | Track labelled (driver vs forecast); no driver result presented as tradable | n/a | No results. |
| 9 | Materiality reported next to significance | n/a | No tests. |
| 10 | The rerun command reproduces the reported numbers (the referee ran it) | pass | `qc.py 2026-11-29`, with its output redirected to the scratchpad, is byte-identical to the committed `qc_facts.json`. The referee recomputed all 25 full Parquet SHA-256 values against the revised manifest (0 mismatches) without running `verify_snapshot.py`, because it rewrites committed files. A few quoted numbers are still not in `qc_facts.json` (minor 2). |
| 11 | Asks vs trades and the price basis stated | pass | Section 3 "Price basis"; units per table in 4.4 and 4.8. |
| 12 | Limitations are honest and complete | pass, with one gap | Section 7 now names the two-source target. Still missing: the feasibility counts' treatment of source switches, and the 1-month horizon's out-of-sample testability under the embargo (raised in v0.1 major 3, not addressed). |

## Status of the v0.1 comments
**Major comments**
1. Stickiness artefact: **resolved.** Live is now dated from 2026-11-18, and source is a separate dimension. The D-006 reconciliation (live series rows 14.25%) is supported.
2. Snapshots carry the live Vivid price: **resolved.** See the splice check below.
3. Horizon verdict: **mostly resolved.** Both readings are reported, logged in D-027 item 5 with "Loick review: required", and the threshold of 100 pairs has a stated reason. Not addressed: the 1-month embargo testability, and the sensitivity of the verdict at 50 or 150 pairs (v0.1 question 4). New issue: major 1.
4. AQ units: **resolved**, apart from the incomplete column list (minor 9).
5. Packages: **partly resolved.** Every priced event is kept and the list is widened, but see major 2 and minor 1.
6. Register: **resolved** (S12 2.1%, S05 partial with a missingness flag, S13 167 / 119, S25 to S27 data-found, S18 and S19 on the panel).
7. Reproducibility: **mostly resolved.** The data dictionary and verifier exist, and the Parquet hashes are full. SQL hashes are still 16-character prefixes, and a few numbers are outside `qc_facts.json` (minors 2 and 3).

**Factual errors (14)**
- **Resolved (11):** 1 (Canada), 2 (live 31%), 3 (packages claim in the memo), 5 (S12), 7 (archive start), 8 (`aq_listings` count), 9 (price vs quantity changes), 10 (live days, removed), 11 (started events, 334), 13 (row field), 14 (Eurostat title).
- **Partly resolved (2):** 6 (dates now local, but "shows that played" still covers shows that had not played; minor 7) and 12 (full SHA-256 for Parquet, not for SQL; minor 3).
- **Not resolved (1):** 4 (duplicate counts; minor 1).

A correction to my own v0.1 report: minor 4 there said the quantity was unchanged in every `changed` row. In fact 68 rows changed quantity (my rounding to three decimals hid them), so the paper's "162,914 price changes, 68 quantity changes" is right.

## Check of the two-source finding and the splice (coordinator item c)
- **Splice rule.** `src/panel.py` does what section 4.1 says:
  - series rows are kept and snapshot rows fill only the missing (event, day) keys, with 0 snapshot rows on an event-day that has a series row;
  - 83,328 + 15,475 = 98,803 rows, for 2,028 events;
  - snapshots are dated by their Toronto fetch date, and the last read of the day is used, with one small exception (minor 6);
  - 1,147 events switch origin at least once, and 10 switch twice or more.
- **Stickiness at equal days to show.** The bucket table reproduces exactly. Restricting to consecutive days, which the text claims but `qc.py` does not impose, moves no share by more than 0.2 points.
- **Same events, same days.** The cleanest test uses event-days where both sources exist on two consecutive days: 1,359 changes on 312 events, a median 4 days to show. The zero-change share is 15.2% for the series and 31.5% for the snapshots. The gap is smaller than in the bucket table (where the two sources cover partly different events), but it has the same sign. The finding holds.
- **Not staleness.** `vs_asof_at` advances in 97.9% of consecutive snapshot pairs, and the zero-change share is still 47.8% when it advances. Repeated reads of a stale value do not explain the stickiness.
- **Whole dollars.** 80.2% of snapshot medians against 54.7% of series medians, confirmed (82.2% against 51.5% on the overlap). The series figure is driven by backfill rows (55.2%); live series rows are 38.9% whole dollars. Worth one clause in 4.1.

## Major comments

1. **The horizon table counts forecast pairs that cross a source switch, which D-027 forbids.** Section 4.3 builds the scoreable set from the spliced panel regardless of origin. But D-027 item 2 and section 4.1 say "never compute a price change across an origin switch", and a 1-week or 1-month target is a price change.
   - 1 week: 1,018 of the 12,954 pairs (7.9%) have origin and target from different sources.
   - 1 month: 850 of the 7,571 pairs (11.2%) do.

   On same-source pairs only, the 1-week horizon has **1,703 events and 11,936 pairs**, 15 dense weeks holding 91.5% of pairs and a span of 53 weeks. The 1-month horizon has **1,147 events and 6,721 pairs**, 11 dense weeks holding 84.9% and a span of 52 weeks. (The 1-month figures equal v0.1's series-only figures: the snapshots add no usable 1-month pairs yet.) The verdicts do not change. **Fix:** require origin and target to share an origin in `qc.py`, or report both counts. Update the table, the memo ("92% of scoreable 1-week forecasts sit in just 15 weeks, and 87% of 1-month forecasts in 11 weeks"), the abstract and D-027 item 5 (via a new entry, since the log is append-only). While there, address the 1-month embargo testability left over from v0.1.

2. **The widened add-on list excludes a real show and misses a multi-day ticket.** The rule in section 4.8 excludes names matching the add-on list from the main Stage 2 sample. On the 2,028 priced events it flags 9:
   - 6 Metallica "Suite Reservation" (correct);
   - 1 Blue October "2-DAY PASS" (correct);
   - **2 "DJ Cassidy's Pass The Mic Live! Into The New Year"**, a normal show caught by `\bpass\b`.

   It misses "Widespread Panic - 3 Day Ticket - Cannot Be S...", one of the 8 groups with more than one priced event. **Fix:** report the flagged priced events (9, with names) in `qc_facts.json` and section 4.8. Then anchor the pass pattern to add-on usage (e.g. "day pass", "n-day pass", "pass:" at the start of the name), add "day ticket", and recheck. A list this short is better reviewed by eye and frozen as an id list in the decision log.

## Minor comments

1. **Duplicate counts are still mixed (v0.1 error 4, reported as fixed).** `qc.py` counts groups with `groupby(dup_key)`, which drops the 10 groups whose `event_date` is missing, and rows with `duplicated(keep=False)`, which keeps them (33 rows). "514 groups (1,066 rows)" therefore combines the two definitions. The correct pair is **524 groups and 1,066 rows**, or 514 groups and 1,033 rows. Pass `dropna=False` to the groupby, or drop the null-date rows before both counts. The response's "514 groups and 1,066 rows, with the groups definition used consistently" should be corrected.
2. **"Every number in this paper is in `qc_facts.json`" is not quite true, and one range is wrong.**
   - Memo item 1 and D-027 item 1 say that from Nov 18, `ticker_series_daily` "holds 18 to 335 shows a day". The referee confirms 18 to 335, but the figure is not in `qc_facts.json`.
   - "2 notes affected" (section 3) is not in it either.
   - "25 of 25 match" comes from `verify_snapshot.py`, which is fine but is not the cited file.
   - The snapshot range "1,393 to 1,464" from Nov 18 is wrong: 1,464 is Nov 17. From Nov 18 it is **1,393 to 1,459**.

   Add the series events per day, and the redaction count, to `qc.py`.
3. **Manifest hashes.** The SQL SHA-256 column is still the 16-character prefix, so section 3's "The full SHA-256 of every file is in the manifest" holds for the Parquet files only. Also, the full Parquet hashes were filled in afterwards by `verify_snapshot.py` from the files as they are now (checked against the prefixes taken at pull time), not recorded at pull time. Say so in the manifest. `verify_snapshot.py` rewrites the manifest and `docs/DATA_DICTIONARY.md` every time it runs. A verifier should not edit committed files by default: add a `--write` flag.
4. **Stickiness table and labels.**
   - The "over 60" row reads "55% to 57%"; the three buckets are 55.8%, 53.7% and 57.3%, so it is **54% to 57%**.
   - The memo's "(3 to 7 days out)" and D-027's "3 to 7 days" and "7 to 14 days" are the buckets (3, 7] and (7, 14], i.e. **4 to 7** and **8 to 14** days, as the table in 4.1 correctly says.
   - "Comparing live rows with the same source on consecutive days": `qc.py` does not filter on a one-day gap. The effect is at most 0.2 points, so either add the filter or drop "consecutive".
5. **"1% exceed 19%"** (memo item 1). The 99th percentile is an absolute log difference of 0.19, which is about 21% as a percentage. Say "a log difference above 0.19" or "above 21%". Likewise, "90% of differences are under 4%" is a log difference of 0.04, which is fine.
6. **Two details in `src/panel.py`.**
   - `groupby(...).last()` takes the last non-null value of each column separately, not the last read. On 12 of the 622 event-days with more than one read, the quartiles (`p25`, `p75` and their all-in versions) come from an earlier read than the median. Use `drop_duplicates(["event_id", "day"], keep="last")` after sorting.
   - Snapshots are dated by fetch time, but on 14.2% of reads `vs_asof_at` falls on the previous Toronto day (median lag 0.6 hours, 90th percentile 7.5 hours). Either date by `vs_asof_at` or state the rule.
   - The 88 snapshot rows dated Nov 17 are labelled "backfill" under the date rule, although they were collected live (they are the "backfill/snapshot" cell, 88.6% zero changes). Harmless, but worth a line.
7. **Pre-show archive tense.** "126 shows that played Nov 23 to 30" and "137 of the 163 shows that played Nov 23 to 29": at the snapshot (13:02 Toronto, Nov 29) the Nov 30 shows and the evening shows of Nov 29 had not played. Say "shows dated".
8. **The 212-concert estimate** is now properly labelled as rough, but "about 120 concerts alive in a typical week" assumes every concert carries the 233-day maximum. D-017 gives 31,253 rows for 212 concerts, about 147 days each, which spread over 56 weeks is about **80** concerts alive on a typical day. The prior run's own counts give a better guide: its merge raised 1-week pairs from 9,903 to 14,480, about 86 more a week over 53 weeks. Adding today's thin tail (about 28 pairs a week outside the dense weeks) gives roughly 110. So "around 100" is plausible, but "most weeks" is not assured. Replace the 120 with this arithmetic.
9. **AQ column list.** D-027 item 6 lists `aq_listings.price` only. `aq_listings.retail_price` and `face_value` (median raw face value 12,672) and `aq_listing_changes.retail_price` are also at cent magnitude, and section 4.8's wording ("the `aq_listings`, `aq_listing_daily` and `aq_listing_changes` prices") is broader than D-027's list. Align the two in the next decision entry.
10. **Split documentation.**
    - Five draw-1 performers would get a different modal stratum on the 2,028-event panel. Keeping their draw-1 stratum is correct append-only behaviour, but `SAMPLE_SPLIT.md` should say strata are as of the draw.
    - Appendix C's split command still lacks `.venv\Scripts\python`.
    - "A rerun adds nothing" is true of the CSV, but a rerun still rewrites `SAMPLE_SPLIT.md`.
11. **v0.1 minor comments not taken up.**
    - The owner-book linkage columns (`section_universe.indy_event_id` on 27 events, `from_inventory`); section 3 still says only that the owner's tables were not pulled.
    - The email scan in `qc.py`.
    - Logging the departure from date-chunked pulls (constitution 8.2 rule 3).
    - Logging that Stage 1 ran before G0.

    None is blocking; say in the response whether each was accepted or declined.
12. **v0.1 questions unanswered.** The response does not answer them:
    - Is the post-Nov-17 series drop intended?
    - Are `ticker_backfill_log` and `ticker_archive_log` readable?
    - Was `qc.py` run before the split commit?
    - What is the cadence of `spotify_city_listeners`?

    One line each would do.
13. **No em-dashes or en-dashes** appear in the paper, the response, the register, D-027, the data dictionary or the manifest (checked).

## Questions for the authors
1. With the source-switch rule applied to forecast pairs, should the target for a pair that straddles Nov 17 to 18 be dropped, or rebuilt from the other source on both dates where the overlap allows (3,081 event-days have both)?
2. Will the snapshot collector keep running daily, so that the 1-month horizon gains same-source pairs from late December?
3. Does Ticker document why its intraday Vivid median rounds to whole dollars (a different listing set, or a display rounding)? The answer decides whether snapshot rows can ever be pooled with series rows in levels, not just in changes.
