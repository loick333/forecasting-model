# Referee report: WP-1 (Part B, Memo 2 and the primer), version 0.4

**Referee:** independent referee subagent (Claude Code), did not write or edit the work · **Date:** 2026-12-01 · **Gate:** G2

## Recommendation
**Major revision.** The numbers reproduce exactly: `explore.py 2026-11-29` reran byte-identical (SHA-256 `3c9dda59...10ecc` for `explore_facts.json`, all six CSVs identical, `git diff` empty; the run took about 2 minutes), and the 5 tests pass. Nearly every number in Memo 2, the primer and Part B matches `explore_facts.json` or the CSVs. The problems are in what the numbers are said to mean, and in the gate. (1) The explanation of the lifecycle plateau is false: about 8% of events, not more than half, have the same price at 43 and 19 days. (2) The seat-quality result ("real, but modest") compares rows across sections; within a section, rows 1 to 5 carry about +11%. (3) The ask-to-trade reading mixes up selection with a discount, and "overstates by about a third" is wrong arithmetic. (4) The proposed Stage 3 remedy for the dS06 driver (test it on the cheapest ask) does not separate composition from economics. (5) The t-ratios ignore dependence across events of the same artist, which roughly halves S02's t at one week. (6) G2 is declared passed although several registered signals still have no single base measure, the register was not moved to `to-test`, and no materiality figure is reported. All of this can be fixed with text plus a few extra statistics. None of it needs a new snapshot or touches K.

## Summary of the work
On the exploration set X (132 artists, 1,138 priced events, add-ons excluded), Part B describes how the Vivid median ask behaves and how the registered signals line up with later price changes. The median ask falls by about 12% from 30 days out to show day. Completed Vivid sales clear at 0.67 times the same-day median ask. Daily volatility is highest in the last week and more than six months out. On the lifecycle-adjusted change, Spotify listener growth (S02) has a positive weekly rank correlation (IC) at all three horizons, last week's price move (S18) and the median-to-cheapest gap (S19) are negative, and the same-window listings change (dS06, driver track) is strongly negative. Seat rows 1 to 5 sell about 3% above the event-day median sale. The memo presents these as exploration only, with 14 of 54 t-ratios at |t| >= 2. Stage 3 is to test every registered signal under its locked base measure.

## Checklist (pass / fail / not applicable, each with evidence)
| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | No look-ahead: point-in-time and embargo tests pass and cover the features used | **Partial** | Read `src/signals.py`. Audience and attention values use `merge_asof` backward on date <= t - 7 with a 10-day staleness cap. S06 and S18 require the t - 7 row to come from the same source. S19 and S07 use the origin row only. Sales (S20, S26), AQ (S21) and status (S11) windows end at Toronto date <= t. I recomputed S02 by hand on 200 random rows with 0 mismatches. But the tests cover only `_asof` and `targets`, not `signal_frame` (no test of the S06/S18 source check, the S20/S26/S11 windows or the S21 date), and there is no deliberately leaky fixture (constitution 7.4). Intraday timing and S23's event list are open (minor 2, 3). Embargo: not applicable in Stage 2. |
| 2 | Same-rows scoring for every comparison | **Partial** | Raw and adjusted ICs use the same rows per signal. Signals are ranked against each other (Figure 3, memo item 4) on different row sets: coverage at h = 7 runs from 10% (S21) to 100% (S10), and S02 has 3,799 rows against 6,494 for S10. Not disclosed. |
| 3 | Right sample: pre-specified on X+K, data-found on K, prior-run only on time-based data; holdout untouched | **Pass, with a factual error** | No statistic uses K (checked: no K event in the target frame). But "K was not loaded" is untrue. `vivid_daily(raw)` reads 44,417 K event-days on 883 K events before filtering, `ticker_sales` reads 19,913 K sales before filtering, and S23 counts K events' metadata. The assert `set(P["event_id"]) <= X` runs after the filter, so it cannot fail. The memo correctly says S02 and S18 can only be confirmed on time-based data. |
| 4 | Every trial logged; multiple-testing count uses the full count | **Partial** | 78 entries are logged (63 ledger rows plus 15 decay rows), and the count reproduces. Not logged: the 48 raw-change ICs (computed, stored in the ledger CSV, not counted), the earlier run referred to in D-033 item 4, and the correlation, PCA, lifecycle, volatility, ask-to-trade and seat statistics. Three decay entries (lag 7) duplicate ledger entries. |
| 5 | Standard errors suit the dependence | **Partial** | h = 1: daily ICs are averaged within calendar weeks, as claimed. h = 14: consecutive Monday origins overlap by 7 days, and this is neither corrected nor disclosed. My Newey-West (lag 1) recomputation changes little (S02 2.93 to 3.07; S19 -3.25 to -3.17; dS06 -6.49 to -6.02), but the two alternate-Monday halves disagree (S02: 0.163 and 0.055 on 4 weeks each). Cross-sectional dependence within an artist is not addressed (major 5). |
| 6 | Claims match the numbers | **Fail** | Seven statements are wrong (major 1, 3, 9). The plateau explanation is the most serious. |
| 7 | Every coefficient has a correct plain-English reading, with base and units | **Partial** | The lifecycle, volatility and seat figures give their base. IC values have no price-effect reading. The ask-to-trade reading is wrong (major 3). |
| 8 | Track labelled; no driver result presented as tradable | **Pass** | dS06 is labelled a driver, "isn't tradable as it stands" (memo item 5, B5). dS03 is reported under "driver track". |
| 9 | Materiality reported next to significance | **Fail** | No materiality figure in Part B. The quintile spreads exist in the ledger but are not shown. S02 at 1 day has a top-minus-bottom spread of 0.1 points (`q5_minus_q1` 0.001), below the 0.25-point bar (D-031), yet the memo lists 1 day among S02's horizons. |
| 10 | The rerun command reproduces the reported numbers | **Pass** | Rerun on 2026-12-01: `explore_facts.json` and all six CSVs byte-identical to the commit, `git diff` empty. `pytest -q tests`: 5 passed. |
| 11 | Asks vs trades and the price basis stated | **Partial** | The target is stated as the "Vivid median ask before fees" (B1). Sale prices are also before fees (the code uses `price`, not `price_all_in`), but Part B and the memo don't say so. |
| 12 | Limitations are honest and complete | **Fail** | Part B has no limitations section. Part A's limitations, non-technical summary and abstract were not updated (they still say "Nothing yet: this stage tests nothing" and discuss the dropped 1-month horizon). |

## Major comments

**1. The explanation of the lifecycle plateau is false (B2).**
The paper says: "The curve is exactly flat from about 43 to 19 days because more than half of the events show no change at all over that stretch". On the lifecycle events:
- of the 240 with a series price at both 43 and 19 days out, only **7.9%** have the same price on both days;
- of the 214 with a price on every day from 19 to 43, only **1.4%** are constant throughout;
- on any given day in the stretch, **12% to 22%** of events sit exactly at their reference price;
- the daily zero-change share is 36%.

The median is exactly zero because the distribution has a point mass at zero, with roughly as many rises as falls on either side. It is not because most prices are frozen. Two related problems:
- **Reference day.** The reference is meant to be day 30, but the code sorts by days to show and keeps the first row, so day 29 is used for 399 of the 424 events (day 30 for 13, day 31 for 12). The table, the chart axis and the memo all say "vs 30 days out".
- **Sample size.** "Based on 424 shows" is the number of events with a reference price. The show-day figure (-12%) rests on 171 events, and the 90-day figure on 70. The near-show part of the curve comes from a different, smaller set of shows (those played before the snapshot).

*Fix:* rewrite the explanation. Report the share of zeros. Show n by day (in the table and as a second panel or annotation in Figure 1). Prefer day 30 as the reference, then 29 or 31. Optionally add the mean or a trimmed mean, so readers see a curve that doesn't sit on a mass point.

**2. The seat-quality premium is measured across sections, so "real, but modest" isn't supported (B6, memo item 6).**
The relative price is taken against the median sale of the whole event-day, so a row bucket also picks up which sections it sits in. Floor-type section names make up 10.8% of rows 1 to 5 but only 2.1% of rows 21 and beyond. Rows are numbered differently from section to section. I compared each sale with the median of its own event and section (days pooled; sections with at least 5 priced sales and at least two row buckets; 2,602 sales). On that basis:
- rows 1 to 5 sell at a median of **+10.8%** (mean +14.8%);
- rows 21 and beyond sell at **-1.6%**;
- the published event-day figures are +3.1% and -2.8%.

The distribution is also skewed: at event-day level the mean is +16.6% for rows 1 to 5 and -6.9% for 21 and beyond, against medians of +3.1% and -2.8%. Within a section, the front-row premium is larger than a 3% headline suggests.

Also: 721 of the 13,127 sales have no price (12,406 are priced), and about half the sample is StubHub. *Fix:*
- report the within-section comparison (or a hedonic regression with event-day-section fixed effects, Rosen 1974) next to the event-day one;
- report means and n;
- drop "modest" until the within-section result is in.

**3. The ask-to-trade ratio is read as a discount, but it mostly reflects selection (B4, memo item 2).**
0.67 is the median of the tickets that sold, divided by the median of all tickets listed that day. Cheaper seats sell more often and sooner, so the ratio is low even if every seller got their full ask. It doesn't show that "the median ask overstates what a seller actually gets". The arithmetic is also off: if a sale is 0.666 times the ask, the ask is 1/0.666 = **1.50 times** the sale. So the ask overstates the sale by about 50%, or equivalently the sale is about a third *below* the ask. "Overstates ... by about a third" is wrong.

"The cheapest listing is a better guide to real prices" isn't shown either. |log 1.406| = 0.34 and |log 0.666| = 0.41 are about equally far from 1, and the cheapest listing is a lower bound by construction. "That holds at every distance from the show" covers only buckets up to 90 days, and the 61-to-90 bucket has 43 event-days.

This matters downstream, because constitution section 11 and 4.1 scale exits by this ratio. *Fix:*
- reword the finding as "sold tickets are cheaper than the typical listed ticket";
- add the before-fee basis of the sales (checklist 11);
- log a question for Stage 5 on a matched comparison: the sale price against the same listing's last ask (`ticker_sales.listing_matched`, `price_changes`, AQ listing changes).

**4. The proposed test of the dS06 "mechanical" concern doesn't isolate it (B7, D-033 item 5).**
The composition argument is sound. If cheap listings sell, the listing count falls and the median rises with no seller repricing, which gives a negative same-window relation. But the cheapest ask is also an order statistic of the same listing set: when the cheapest ticket sells, the floor rises mechanically. On X, the same-window listings change correlates just as strongly with the change in the floor as with the median: weekly IC -0.168 (t -9.8) at 1 day and -0.181 (t -7.1) at 1 week. With the 75th percentile it is -0.182 and -0.197. So testing on the floor would confirm the pattern without telling composition apart from economics. *Fix:* in D-033 item 5 and B7, replace "test it on the cheapest ask" with one of these:
- a listing-level decomposition of the median change into exits, entries and repricing of surviving listings (AQ `aq_listing_changes`);
- or section-level asks with fixed composition.

Either can say how much of dS06 is mechanical.

**5. Weekly t-ratios ignore dependence across events of the same artist (B5, memo item 4).**
S02, S03, S04 and S05 are artist-level signals. In each Monday cross-section, the median artist contributes 3 events, and those events share both the signal value and artist-level price shocks. So the effective cross-section is the number of artists, not events. When the h = 7 cross-sections are collapsed to one row per artist (mean adjusted change; weeks with at least 20 artists), S02's mean IC barely moves (0.088 against 0.090), but its t-ratio falls from **3.19 to 1.88** (10 weeks). The memo's "Spotify listener growth is the most promising" leans on the event-level t. Separately, the h = 14 overlap should be disclosed and a Newey-West t reported (checklist 5). *Fix:*
- report artist-level ICs for the artist-level signals;
- state the overlap at h = 14;
- soften the S02 wording to match;
- note that Stage 3's artist clustering is what decides.

**6. The "14 of 54 against about 3 by chance" comparison needs qualifiers (memo, B5, D-033 item 7).**
The count of 14 is right. But:
- **The expected count is understated.** "About 3" uses the normal distribution (2.5). With t-ratios on 5 to 19 weekly points (t-distribution with weeks minus 1 degrees of freedom), about **3.9** would clear |t| >= 2 by chance.
- **4 of the 14 are driver statistics.** Three are dS06, which is same-window and possibly mechanical (major 4). On the forecast track alone it is **10 of 42**, against about 1.9 (normal) to 3.1 (t) expected.
- **The 54 statistics are not independent.** They share targets, S04_1w and S04_4w are near-duplicates, and horizons overlap. So the count is far more variable than a binomial.

The conclusion "some real structure" is still defensible, but say it with these numbers.

**7. G2 is declared passed, but its conditions aren't all met (REPORT.md, B7, D-033 item 8).**
G2 needs "a single pre-specified base measure" for every candidate going to Stage 3, and an explicit list of those candidates. As locked, the register still gives more than one measure, or no single measure, for:
- **S04:** both 1-week and 4-week growth. Part B uses the 4-week measure in the table and the 1-week one in the decay analysis;
- **S12:** the Ticketmaster minimum and maximum;
- **S13:** "dummy and interactions";
- **S14:** "GA share of listings or sales";
- **S15:** "hedonic seat premiums";
- **S24:** month dummies plus a holiday flag.

Three more gaps:
- the "at least two of four platforms" rule for S03 (`_mean2`) is a definitional choice that isn't in the register or the plan;
- S01, S12, S14 (as a share) and S24 were neither explored nor reported as not estimable;
- the register statuses were not moved to `to-test`, and REPORT.md gives no list of the signals that go to Stage 3 ("all registered signals with enough data" is not a list).

*Fix:* add a decision that fixes one base measure each (and the S03 rule), list the signals going to Stage 3, update the register, and only then mark G2 passed.

**8. No materiality reported (checklist 9).**
Programme section 5 and D-031 set a 0.25-point bar, and the template asks for materiality next to significance. The top-minus-bottom quintile spreads are already in the ledger. At h = 7:
- S02 +1.6 points;
- S18 -3.3 points;
- S19 -4.9 points.

At h = 1, S02's spread is **0.1 point**, under the bar. *Fix:* add a spread column to the B5 table, and qualify the memo's "holds at 1 day".

**9. Factual statements to correct (checklist 6).**
- B5, venue tier: "The mean days-to-show-adjusted change differs by tier by less than 1 point at every horizon." At h = 14 the tiers range from -0.20% (medium) to +0.98% (large), a gap of **1.2 points**.
- B5 table: "S07, S10, S13, S20, S23, S26 | between -0.04 and +0.05". S26 at h = 14 is **-0.046** (5 weeks, shown), so the range is -0.05 to +0.05.
- B1 and REPORT.md: "The confirmation set K was not loaded (asserted in code)." K rows are read and then dropped (44,417 K event-days, 19,913 K sales), and the assert cannot fail. Say "no K row enters any statistic", and make the assert check the unfiltered input or the target frame.
- Memo item 1: "Based on 424 shows." That holds only around day 30. The show-day figure rests on **171** shows and the 90-day figure on **70**.
- Memo item 1, B2 table and Figure 1: "vs 30 days out". The reference is **day 29** for 399 of 424 events.
- Memo, "How much to trust this": "everything rests on about 10 to 19 weeks". The reported cells use **5 to 19** weeks, and S02 itself uses 8 to 11.
- Memo item 2 and B4: the two errors given in major 3.

**10. Part B has no limitations section, and Part A's front matter is stale (checklist 12).**
Part B needs its own limitations: the X-only sample, about 10 to 19 dense weeks of autumn 2026, artist-level dependence, mechanical channels (dS06, and S18/S19 sharing the origin price, minor 1), backfilled rows in the lifecycle stretch (all 9,174 lifecycle rows from 19 to 43 days are backfill), sales only within about 40 days of the show, and in-sample lifecycle means. The non-technical summary, abstract and Part A section 8 still describe Stage 2 as future and still discuss the 1-month horizon that D-029 dropped. Part A's numbers are unchanged and still match v0.3; only the framing needs updating.

## Minor comments
1. **Shared origin price in S18 and S19.** Both signals and the target use the same day-t median, so any transient noise in that price produces a negative IC mechanically. Measuring the signals one day earlier, on common rows:
   - S18 at h = 7 moves from -0.090 (t -2.93) to -0.076 (t -2.96);
   - S19 at h = 7 moves from -0.056 (t -1.96) to -0.043 (t -1.53);
   - S19 at h = 14 moves from -0.089 (t -3.10) to -0.075 (t -2.67).

   Most of the pattern survives, but the readings in the memo and in B5 should mention this channel next to "mean reversion" and "expensive listings get cut".
2. **Intraday timing.** The series' time of day is unknown (primer). S20, S26, S11 and S21 use everything dated on Toronto day t, which may fall after the day-t price reading and so overlap the h = 1 target window. The effect is small, but state it, or end those windows at t - 1 for h = 1.
3. **S23's event list.** S23 counts every event in the 2026-11-29 snapshot, including shows announced after the origin (and K events). State this; for Stage 3, count only events known by t if creation dates exist.
4. **Leakage tests.** PLAN step 2 promises "a test that no signal value used at origin t is dated after t - lag". The test covers only the `_asof` helper. Add tests on `signal_frame` with toy panels: the S06/S18 source switch, the S20/S26/S11 windows, the S21 date. Add one deliberately leaky fixture that must fail.
5. **Trials.** Count the raw-change ICs, or say why they are excluded. Log the earlier run referred to in D-033 item 4. Note that the three lag-7 decay entries duplicate ledger entries.
6. **Volatility wording.** "A typical daily move is 5% to 7%" describes a standard deviation, but 27% to 39% of series days show no change at all in that range. Say "the spread of daily moves". The "0 to 3" bucket is effectively 1 to 3 days, since h = 1 needs at least one day to the show.
7. **B6 sample.** Say that 12,406 of the 13,127 sales have a price and about half are StubHub. "Near-show" comes from data availability (median 16 days out; 10th and 90th percentiles 1 and 33), not from a filter in the code, and PLAN's "near-show trades only" should say so.
8. **B4 sample rule.** The "at least 3 completed sales" rule counts sales with no price.
9. **Primer, break-even.** "Plus loan interest ... about 7.3%" is inconsistent: 7.3% is the fee-only, immediate-sale hurdle, and it is 7.5% at one week (constitution 11).
10. **Primer, the median.** The primer describes the median as taken over "every Vivid Seats listing". Whether Ticker's median is over listings or over tickets is still open (Q-007, D-030). Say so.
11. **Jargon for a newcomer.** Undefined in the memo or primer:
    - "days to show", "venue tier", "event-day" and "log change";
    - "rank correlation", IC, t-ratio, |t| and quintile spread (the memo's "scored for strength" and "look strong" stand in for |t| >= 2 without saying so);
    - "lean" as a technical word;
    - "S02"-style codes;
    - "exploration half", "G3" and "floor" / "get-in" (the register and code use them; the primer says "cheapest listing");
    - PCA and Benjamini-Hochberg in Part B.

    Add a primer entry for each, or rephrase.
12. **Figures.**
    - Figure 3 ranks signals estimated on different rows, with no note saying so. Its t labels use mixed decimals ("t 1.8", "t -3.0") and a hyphen for minus.
    - Figure 1 doesn't show the falling n (171 events at show day).
    - The volatility title says "in the last week", but the memo says "last three days".
13. **Appendices.** Not updated for Part B:
    - Appendix A lacks D-029 to D-033;
    - Appendix B ("Trials: none") is now wrong for the paper as a whole;
    - Appendix C lacks the `explore.py` and `charts.py` commands.

    The rerun takes about 2 minutes; say so.
14. **Expected signs.** B5 should show each signal's registered expected sign next to its reading:
    - S06 (expected -): near zero at h = 7;
    - S26 (expected -): consistently negative, though weak;
    - S23 (expected -): mixed.
15. **Redundancy.** PC1 loads almost only on Spotify followers and YouTube subscribers (-0.69 each), which suggests those two series move together, possibly from collection. Check this before building the S03 index. The "six audience growth series" include Wikipedia, which is attention, not audience.
16. **S20 break.** S20 counts Vivid sales from Oct 9 and StubHub sales from Nov 6, so the measure has a structural break on Nov 6.
17. **Lifecycle adjustment.** It uses full-period X means. That is fine for exploration, but Stage 3 and 5 must re-estimate it inside each training window.
18. **PLAN versus the paper.** PLAN says "1,145 events, with add-ons excluded", but 1,145 is the count before the 7 priced add-ons are removed (D-033: 1,138). PLAN also promises the raw-change IC "reported alongside", and the paper doesn't show it.
19. **Dash rule.** `.claude/skills/research-stage/SKILL.md` line 38 contains a literal em dash and en dash, inside the dash-check regex. Write the pattern with Unicode escapes (backslash-u 2014 and backslash-u 2013) so the file itself passes. No other file changed on this branch contains either character.

## Questions for the authors
1. At what time of day is the series median read, and in which time zone is its `day` (Q-007)? The answer decides minor comment 2.
2. What else differed in the "first run" mentioned in D-033 item 4? Was any statistic other than the S21 correlations seen and then changed?
3. Which S04 measure (1-week or 4-week) is the Stage 3 base measure?
4. Was preferring day 29 over day 30 as the lifecycle reference intended?
5. Does Ticker's median weight listings or tickets? A listing of 8 tickets and a listing of 2 move the median differently, which bears on the composition argument in major 4.
