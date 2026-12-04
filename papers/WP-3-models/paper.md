# WP-3: Explainable models of resale price changes. Part A: features (Stage 4)

**Bas-Canada Research Unit, Working Paper 3** · Part A, version 0.1 (draft) · 2026-12-04
**Principal investigator:** Loick · **Prepared by:** lead researcher (Claude Code) · **Referee report:** `referee-v0.1.md` (to come)
**Data:** snapshot 2026-11-29 · **Plan:** `research/005-features/PLAN.md` (commit `902b661`, before any result) · **Rerun:** `.venv\Scripts\python -W ignore research\005-features\features.py 2026-11-29` (about 3 minutes) and `pit_check.py` (about 5 minutes)
**Numbers:** from `research/005-features/outputs/2026-11-29/` (`features_facts.json`, `feature_catalogue.csv`, `feature_diagnostics.csv`, `pit_check.json`). Parts B and C (in-sample and out-of-sample models, Stages 5 and 6) will be added to this paper.

---

## Memo to the PI (Stage 4)

**To:** Loick · **From:** lead researcher · **Re:** the model inputs are ready, and the look-ahead test caught a real flaw

**Bottom line.**
- The signals that passed G3 are now 8 clean model inputs ("features"), fixed by a rule written before any result.
- Every feature passed the automated checks:
  - none uses information from after the forecast date;
  - none is a near-duplicate of another;
  - each traces to a signal you passed.
- **On its first run, the look-ahead check failed,** and it found a real flaw in the sales-volume signal. That flaw had been in our code since Stage 2. Fixing it removed sales volume from the list (your decision, D-050).

**What I found, in order of importance**
1. **The look-ahead test works, and it caught something.**
   - **How it works:** each feature is rebuilt on data cut off at three earlier dates. Values before the cutoff must not change.
   - **What it caught:** sales volume decided "zero sales" vs "unknown" by asking whether the show *ever* sold a ticket, future sales included.
   - **The fix:** it now starts at a show's first recorded sale.
   - **The consequence:** three quarters of its old evidence disappeared, and it no longer passes (adjusted p 0.147, was 0.013). Nothing else in Stages 2 and 3 changed meaningfully.
2. **The 8 default features.** For forecasts:
   - the cheapest-to-median gap;
   - Spotify listener growth;
   - last day's and last week's price moves;
   - a "longer-term move" index;
   - Spotify growth × small venue.

   For explaining (drivers): listing growth and follower growth in the same window.

   Each is "neutralized": compared only with shows observed on the same day, at the same point of their countdown and in the same venue size class, so it can't secretly encode the countdown or a market-wide move.
3. **Your autoregressive request (D-039) is in.**
   - **Which terms:** the 1-, 7- and 14-day moves, and the price against its own 4-week average.
   - **Merged:** the 14-day move and the 4-week level moved together (correlation 0.84), so the rule merged them into one index.
   - **What the data says:** the longer look-backs show the clearest reversal (t −3.7 to −5.0), clearer than last week's move (t −2.3 to −2.5). This is descriptive only. Whether the model uses it is decided in Stages 5 and 6, on data it hasn't seen.
4. **No duplicates.** The highest "variance inflation" (how much a feature overlaps the others) is 1.97, far under the limit of 10.

**How much to trust this.** The checks are automated and pass. The diagnostics below repeat Stage 3's regression for each feature. They describe; they don't select. Choosing features by those numbers would be the data mining the programme forbids.

**Decisions I need from you.** None. G4 is an automated gate.

**What happens next.** Stage 5 builds the smallest explainable model from the default set:
- **Two benchmarks:** "no change" and the lifecycle curve.
- **A third,** the autoregressive benchmark you asked for (D-039).
- **The holdout** (data after November 29) stays locked until Stage 6, and only you open it.

---

## How to read this paper (primer)

- **Feature:** a signal turned into a model input, with an exact formula and a rule for which data it may use.
- **Point in time:** a feature at forecast date t may use only data dated on or before t, and audience data a week older still (it has no collection time stamp).
- **Normalized (N):** turned into a z-score (how many standard deviations from the day's average) among shows at the same point of their countdown, on the same day.
- **Neutralized (R):** what's left of the signal after removing what the countdown and the venue size class explain, among the shows observed that day. The day's average is removed too, which takes out market-wide moves.
- **Truncation test:** rebuild every feature from data cut off at an earlier date. If any value before the cutoff changes, the feature was using later data.
- **VIF (variance inflation factor):** how much of a feature is already explained by the others. 1 means none; above 10 is a red flag.
- **Driver:** a feature measured over the same window as the price change (explains, not tradable).

---

## Non-technical summary (for the team)

- **The question.** How do we turn the signals that passed testing into clean inputs for a model, without accidentally using information from the future?
- **The answer.**
  - Eight inputs are ready: the price-gap signal, Spotify growth, recent price moves (short and long), a small-venue twist on Spotify growth, and two "what moved at the same time" inputs.
  - An automated check confirmed none of them looks into the future. The same check found and fixed a hidden flaw in an earlier signal, which we then dropped.
- **For buying and selling.** Nothing yet. These are ingredients. The next stage builds the recipe and tests whether it beats "prices won't change".
- **How sure.** The checks are mechanical and pass. Whether the inputs *predict* anything new is for the next two stages.
- **Next.** Stage 5: the smallest model that explains price changes, tested against simple benchmarks.

---

## A1. Data and inputs

- **Data:** snapshot 2026-11-29, X+K (244 artists, 1,952 events), add-ons excluded, the same price changes as WP-2.
- **Inputs:** the signals that passed G3:
  - forecast: S19, S02 (provisional), S18 (provisional, knife-edge);
  - driver: dS06 (provisional), dS03 (provisional, knife-edge);
  - level: S14 (catalogued for price-level models only).
- **Cross-sections:** features are computed for every event-day in the price panel, not only rows with a later price change. This matters: if the cross-section at date t were restricted to shows with a price at t + h, normalizing and neutralizing would depend on future data. That was a design error caught before any result.

## A2. Methods

All transforms are defined in `src/features.py` and fixed in the plan.
- **Normalize:** a z-score within days-to-show bucket × origin date. Cells under 10 shows use the origin date. This departs from the programme's "calendar week", which would use later days of the week (D-047).
- **Neutralize:** at each origin date, OLS of the signal on days-to-show bucket and venue-tier dummies with an intercept; the residual is the feature. The per-date intercept absorbs the market factor.
- **Autoregressive set (D-039),** same source only:
  - the 1-, 7- and 14-day log changes of the median;
  - the log median minus its mean over the last 28 days (at least 14 values).
- **Combine rule:** a pair of default features with |Spearman ρ| ≥ 0.7 on the 1-week rows is replaced by the mean of their within-date z-scores. It fired once: S18_r14_R and S18_lvl_R, ρ 0.842 (D-048).
- **Interactions:**
  - S02_R × small venue (H6; the programme's example);
  - S02_R × small or medium artist, labelled data-informed (D-045).
- **Default set:** fixed by rule (neutralized base measures, the autoregressive set, the H6 interaction). Variants are documented but can't replace a default on the basis of fit.

## A3. The default feature set

| Feature | Signal (hypothesis) | What it is | Point-in-time rule | 1-week rows | Artists |
|---|---|---|---|---|---|
| S19_R | S19 (H19) | residual of log(median/cheapest) on bucket and tier dummies, per origin date | same-day prices; same-date cross-section | 11,520 | 223 |
| S02_R | S02 (H2) | residual of 4-week log growth of Spotify listeners (lag 7) | audience data up to t-7 | 6,913 | 175 |
| S18_r1_R | S18 (H18) | S18_r1 neutralized | prices up to t | 11,481 | 216 |
| S18_r7_R | S18 (H18) | S18_r7 neutralized | prices up to t | 9,082 | 173 |
| S18_long_idx | S18 (H18) | mean of the within-date z-scores of S18_r14_R and S18_lvl_R | prices up to t; same-date cross-section | 7,759 | 161 |
| S02xSmall | S02 (H2 x H6) | S02_R x small venue (under 5,000 seats) | audience data up to t-7; static venue | 6,913 | 175 |
| dS06_N | dS06 (H4) | z-score of the listing change over [t, t+h] within horizon x bucket x date | driver: uses the target window by design | 11,836 | 223 |
| dS03_N | dS03 (H2) | z-score of the follower change over [t, t+h] within horizon x bucket x date | driver: uses the target window by design | 9,559 | 175 |

The full catalogue (32 features, with coverage at each horizon) is `feature_catalogue.csv`.

## A4. Gate G4

1. **Point in time (truncation test).**
   - **The test:** every feature was rebuilt on raw tables cut at 2026-10-15, 2026-11-10 and 2026-11-20 (series by observation day, snapshots by fetch time, signals by time stamp, sales by sale time, all in Toronto dates).
   - **Result:** all forecast features match the full-data values for every origin on or before the cutoff, on 38,297, 70,791 and 85,242 event-days respectively. All driver features match on rows whose window ended before the cutoff.
   - **Documented exception:** static tables (events, venues, performer tiers) are as of the snapshot.
   - **The first run failed** for S20 and the artist-size groups (section A5).
2. **Embargo:** `embargo_mask` keeps a training row only if its target date is on or before the test origin; it has a unit test. Every target date is after its origin (asserted).
3. **VIF** on the default set, with bucket and tier controls (complete cases):

| Horizon | Rows | S19_R | S02_R | S18_r1_R | S18_r7_R | S18_long_idx | S02xSmall |
|---|---|---|---|---|---|---|---|
| 1 day | 35,046 | 1.02 | 1.04 | 1.17 | 1.97 | 1.85 | 1.05 |
| 7 days | 4,376 | 1.01 | 1.04 | 1.09 | 1.94 | 1.88 | 1.04 |
| 14 days | 3,203 | 1.02 | 1.06 | 1.07 | 1.86 | 1.83 | 1.05 |

   Driver VIF (1 week, 9,559 rows): dS06_N 1.00, dS03_N 1.01. Before the combine rule, the maximum was 7.29 (7.97 before the D-049 fix).

4. **Traceability:** every catalogue row names its register signal, hypothesis and G3 status.

## A5. The look-ahead the test found (D-049, D-050)

1. **S20 (completed-sales volume)** set an event's value to 0, rather than missing, if the event had any sale anywhere in the snapshot, including after the origin.
   - **The fix:** S20 now exists from the event's first recorded sale on. The rejected alternative was "0 for every event after the sales feed started": the tracking table only goes back to 2026-11-17, so whether an event's sales were collected earlier is unknowable.
   - **Impact:**
     - Stage 2's S20 statistics stay "little or nothing" (WP-1 note);
     - in Stage 3, S20 at 2 weeks falls from adjusted p 0.013 to 0.147 on 1,679 rows instead of 6,337, so it no longer passes;
     - no other verdict changed, and other adjusted p-values moved by at most 0.019 (WP-2 v0.5).
   - **Loick's decision:** reject S20 at G3 (D-050).
2. **Artist-size terciles** were computed over the artists in the sample, so they shifted with the sample. They are now computed over the whole platform tier table.

## A6. Diagnostics (descriptive; trials E-943 to E-1038)

The Stage 3 headline regression for each feature: points per standard deviation (t), X+K. These numbers are **not** used to choose features.

| Feature | Default | 1 day | 1 week | 2 weeks |
|---|---|---|---|---|
| S19_R | yes | -0.45 (-6.1) | -1.78 (-6.7) | -2.96 (-7.1) |
| S02_R | yes | +0.10 (+3.5) | +0.64 (+3.8) | +1.00 (+2.6) |
| S18_r1_R | yes | -0.20 (-2.6) | -0.05 (-0.1) | +0.07 (+0.1) |
| S18_r7_R | yes | -0.12 (-2.5) | -0.66 (-2.4) | -1.09 (-2.3) |
| S18_long_idx | yes | -0.20 (-5.0) | -0.83 (-3.9) | -1.33 (-3.7) |
| S02xSmall | yes | +0.04 (+1.4) | +0.37 (+1.9) | +0.44 (+1.0) |
| dS06_N | yes | -0.76 (-8.8) | -2.43 (-6.7) | -2.93 (-3.8) |
| dS03_N | yes | +0.00 (+0.1) | +0.29 (+1.4) | +0.64 (+1.7) |
| S19_N | no | -0.46 (-7.1) | -1.87 (-8.0) | -3.14 (-7.8) |
| S19_ma7_R | no | -0.21 (-6.8) | -1.44 (-7.4) | -2.47 (-7.3) |
| S02_lag14 | no | +0.07 (+2.2) | +0.49 (+3.4) | +0.86 (+1.6) |
| S02xSizeSM | no | +0.08 (+3.1) | +0.62 (+3.7) | +0.94 (+3.5) |
| S18_r14_R | no | -0.16 (-4.8) | -0.75 (-3.6) | -1.31 (-3.8) |
| S18_lvl_R | no | -0.22 (-5.3) | -0.92 (-4.2) | -1.34 (-3.7) |
| S20_R | no | +0.01 (+0.1) | +0.26 (+0.5) | +1.57 (+2.7) |
| S20_prev | no | -0.05 (-0.2) | +0.77 (+2.0) | +1.48 (+2.0) |

**Readings:**
- **The gap feature** keeps its strength when neutralized (−1.78, t −6.7 at 1 week).
- **The longer-term reversal index** is clearer than last week's move.
- **The 1-day move** matters only at 1 day.
- **Follower change (dS03_N)** is weak once each show is compared only with others that day (t 1.4).
- **The H6 interaction** is weak (t 1.9). The data-informed size interaction is clearer (t 3.7), but it was suggested by the data, so it gets no credit here.
- **Coverage:** a model using every default feature on complete cases keeps 4,376 of the 11,836 one-week rows. Spotify growth (175 artists) and the longer-term index (which needs 14 days of history) limit it. Stage 5 must handle missing values explicitly.

## A7. Limitations
1. **The backfill clock.** Observation dates are the point-in-time clock, but backfilled series were fetched later. The collection-mode caveat of WP-2 stands.
2. **Static tables** (event dates, venue capacity, artist size) are as of the snapshot.
3. **Neutralizing removes the market-wide level** of each signal. If that level carried information, it is lost to the default set (the B variants keep it).
4. **The diagnostics are in-sample,** on the development window, and repeat Stage 3's test 96 times across variants. They are counted as trials, not evidence.

## Appendix
- **Decisions:** D-039 (autoregressive terms), D-047 (Stage 4 choices), D-048 (combine rule), D-049 (look-ahead fix), D-050 (S20 rejected).
- **Code:** `src/features.py`, `research/005-features/features.py`, `pit_check.py`.
- **Tests:** `tests/test_features.py` (including a leaky fixture for the same-date transforms) and the S20 test in `tests/test_targets_signals.py`. 22 tests pass.
