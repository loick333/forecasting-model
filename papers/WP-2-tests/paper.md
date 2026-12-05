# WP-2: Which signals move resale ticket prices? Pre-registered hypothesis tests

**Bas-Canada Research Unit, Working Paper 2** · Version 0.5 (G3 passed; segmentation addendum; S20 look-ahead corrected) · 2026-12-04
**Principal investigator:** Loick · **Prepared by:** lead researcher (Claude Code) · **Referee reports:** `referee-v0.1.md` (major revision) and `referee-v0.2.md` (minor revision), answered in `response-v0.1.md` and `response-v0.2.md`
**Data:** snapshot 2026-11-29 (manifest `docs/snapshots/2026-11-29.md`) · **Plan:** `research/004-hypothesis-tests/PLAN.md`, committed before any result (`01f6168`); revision plans D-038 (`aee6720`) and D-040 (`717885e`), each committed before its results · **Rerun:** `.venv\Scripts\python -W ignore research\004-hypothesis-tests\hypothesis_tests.py 2026-11-29` (about 4 minutes)
**Numbers:** every number below comes from `research/004-hypothesis-tests/outputs/2026-11-29/tests_facts.json` and `test_table.csv`.

---

## Memo to the PI (Stage 3)

**To:** Loick · **From:** lead researcher · **Re:** the formal tests. One robust signal (with a twist for buyers), one promising audience signal, most others fail

**Bottom line.**
- The **gap between the cheapest and the median ask** is the one signal that survives every check. When the gap is wide, it closes from both ends over the next days: the median ask falls and the cheapest ask rises.
- **Spotify listener growth** pushes both the median and the cheapest ask up, modestly. But the earlier run had already seen it, so only data after November 29 can confirm it.
- **Last week's price move** partly reverses, but the result is borderline: it fails under a stricter count of how many independent weeks the data really has.
- Most other signals fail.

**Correction to v0.1.** My first draft said to avoid buying shows where the median sits far above the cheapest ticket. That was wrong for a buyer: a wide gap predicts the **cheapest ask goes up**, and that's the price a buyer pays. The referee caught it. This cheapest-ask result is weaker than the median result (t about 2 to 3), but it survives the same checks for shared short-lived price noise.

> **Correction (2026-12-04, D-049, D-050):** the Stage 4 look-ahead test found that S20 (sales volume) used future information: it scored an event 0 rather than missing if the event had **any** sale in the snapshot, including sales after the origin. Fixed and rerun. S20 no longer passes (adjusted p 0.147 at 2 weeks, was 0.013), and Loick rejected it at G3 (D-050). 16 of 55 tests are now significant (was 17). No other verdict changed, and other adjusted p-values moved by at most 0.019. Every table below is regenerated from the corrected outputs.

**What passes, by the rule we set in advance** (7 signals), and what I recommend for each (your G3 decisions are in D-041 to D-044 and D-050):

| Signal | Kind | Result (per typical difference, 1 week) | My recommendation |
|---|---|---|---|
| Cheapest-to-median gap (S19) | forecast | median −2.1%, cheapest ask +1.2% | **Pass.** Robust in every check |
| Spotify listener growth (S02) | forecast | median +0.5%; cheapest ask +0.5% (borderline, t 2.0) | **Pass, provisional** (seen by the earlier run) |
| Last week's price move (S18) | forecast | median −0.7%; cheapest ask: none at 1 or 2 weeks | **Pass, provisional and borderline** (fails the stricter week count) |
| Listings growing in the same week (dS06) | driver | median −2.8% | **Pass as a driver** (not tradable; maybe partly mechanical) |
| Follower growth in the same week (dS03) | driver | median +0.5% | **Pass, borderline** (fails the stricter week count) |
| Spotify growth in the same week (dS02) | driver | median +0.4% | **Drop.** Zero on the confirmation half; the drop rule we fixed in advance flags it |
| GA vs reserved seats (S14) | seat level | GA sells 54% above the day's typical sale | **Passes the registered test; mechanism unresolved.** Mostly floor and pit sales, so location and "GA trades easily" can't be told apart. A question for you |
| Sales volume (S20) | forecast | no longer passes after the look-ahead fix | **Rejected at G3** (D-050) |

**What fails:**
- follower growth, Wikipedia views and Google searches as forecasts;
- venue size, weekend shows, US vs Canada, listings relative to venue size, and competing shows in the same city;
- the data-found "time to sell" signal;
- last week's listing change: significant at 1 day, but at 0.2% it's below our 0.25-point bar.
- **Front rows:** +7% within the same section, but on 27 artists, under the 30 we required, so "can't tell".

**How much to trust this.**
- 55 tests ran at once, and 16 are significant after the correction. On average, at most about 1.6 of those 16 should be false alarms.
- About 90% of the data is from September to November 2026.
- Most of it was backfilled rather than collected live (83% to 100% depending on the horizon).

**Decisions I need from you (G3), one at a time:**
1. the passing list above;
2. dropping dS02;
3. how to read the GA result (location, or the registered "trades more easily"; the data can't tell yet);
4. the bar for seat premia (1% by default).

**After G3 (your decisions D-041 to D-044), segmentation by genre and artist size:** no Simpson's paradox. Every passing signal keeps its sign once genre is controlled for. The gap signal has the same sign in every genre. Spotify growth looks strongest for small and mid-size artists (section 7b).

**What happens next.**
- Stage 4 builds model inputs from the signals you pass, including the autoregressive variants of last week's move you asked for (D-039).
- Stage 6 adds an autoregressive benchmark.
- The daily ranking you described is the end goal (Stage 7). Its target is your call (Q-011): which buy price and which sell price define the gain.

---

## How to read this paper (primer)

The market terms (marketplaces, listings, asks, the median ask, the two Ticker products) are explained in WP-1's primer. Here are the terms this paper adds.

- **Regression:** a formula that explains each price change by the signal plus a few controls. The **coefficient** on the signal says how much the change moves when the signal moves.
- **Points:** percentage points of price change. "−2 points" means the price ends about 2% lower than it otherwise would.
- **Per standard deviation:** each signal is rescaled so that "one standard deviation" (a typical difference between shows) is the unit, which makes effects comparable across signals.
- **Controls:** things held fixed so they don't masquerade as the signal: days to show, venue size and calendar month.
- **t-ratio:** the effect divided by its uncertainty. Above 2 in absolute value is roughly "unlikely to be luck".
- **Clustering (standard errors):** shows of the same artist, and shows in the same week, move together. Treating them as independent would overstate certainty. The uncertainty is computed three ways and the most cautious is kept.
- **Multiple testing and BH:** run 55 tests and a few will look significant by luck. The Benjamini-Hochberg (BH) correction raises the bar so that, among the results called significant, on average at most 10% are false alarms. The "adjusted p" in brackets is the corrected value; at most 0.10 passes.
- **Knife-edge:** most of the data sits in 6 to 18 weeks, depending on the test, even though the window is longer. Re-counting the evidence as if only those weeks were independent is stricter. A result that passes normally but fails under that count is "knife-edge".
- **Material:** big enough to matter. The bar (set by Loick at G0) is 0.25 points per standard deviation, or 1 point more probability of clearing break-even.
- **Break-even:** after the 6.8% seller fee, an immediate resale must be about 7.3% above cost to break even, about 7.5% with a week of loan interest. The tests use 7.5% throughout.
- **X and K:** the artists were split at random. X was explored in Stage 2; K, the confirmation half, wasn't looked at by us. (The earlier run of 2026-11-22 did see all artists, so K can't confirm the signals it found.) Signals written down before the data arrived are tested on X+K; data-found signals on K only.
- **Forecast vs driver:** a forecast signal is known *before* the price change; a driver moves *at the same time*, so it explains but can't be traded.
- **Within artist:** comparing an artist's shows with each other, which removes everything they have in common.
- **Winsorizing (trimming):** capping the most extreme 1% at each end, so a handful of wild moves can't drive the result.
- **Median ask vs cheapest ask:** the median is the middle asking price; the cheapest is the lowest, close to what a buyer pays to get in.

---

## Non-technical summary (for the team)

- **The question.** Which of the signals registered in advance actually move with, or ahead of, changes in resale prices?
- **The answer.**
  - **One market signal is robust.** When a show's typical asking price sits far above its cheapest ticket, the gap tends to close: the typical price falls and the cheapest price rises.
  - **Growing Spotify audiences** push prices up a little.
  - **Recent price rises** partly reverse, but that result is borderline.
  - Most audience, attention and calendar signals don't matter once the show's countdown is accounted for.
- **For buying and selling** (implications, not yet tested as trades):
  - On average, the cheapest ticket of a show with a wide gap tends to get dearer, not cheaper, so waiting for a lower entry price doesn't look promising. (This finding is weaker than the median result.)
  - A wide gap also says the typical listing price will come down, so asking far above the cheapest ticket is unlikely to hold.
  - None of these effects alone is near the 7.5% needed to break even on a quick resale. The largest is about 2% per week for a typical difference.
- **How sure.** The main signal survives every check, including the half of the artists we never looked at and a stricter count of independent weeks. The others are thinner, borderline, or were seen before. The data is mostly autumn 2026.
- **Next.** Loick decides which signals pass (G3). The survivors become model inputs (Stage 4); models are then tested on data after November 29.

---

## Abstract

We run 20 pre-registered tests of 15 registered signals (and one data-found signal) on changes in the Vivid Seats median resale ask before fees. Horizons are 1, 7 and 14 days, on 244 artists and 1,952 events (snapshot of 2026-11-29). Each test is a panel regression with lifecycle, venue-tier and month controls. The headline standard error is the largest of three (artist-clustered, artist-and-week two-way, Driscoll-Kraay). Benjamini-Hochberg is applied at q = 0.10 over 55 tests, and 16 are significant.

The log ratio of the median to the cheapest ask predicts a lower median: −2.06 points per standard deviation at 1 week (t −6.6). The effect holds on the confirmation half, within artist, untrimmed, with date fixed effects and under a stricter degrees-of-freedom count. It predicts a *higher* cheapest ask (+1.22, t 2.6; about +1.0 to +1.1 once shared short-lived price noise is removed), so the gap closes from both ends. Spotify listener growth (+0.53, t 3.4) and short-term reversal (−0.66, t −2.3) pass but are prior-run signals; reversal is knife-edge.

Most attention, audience-breadth and calendar signals fail. About 90% of observations date from September to November 2026, mostly backfilled.

## 1. Introduction

WP-1 described the data and explored candidate signals on the exploration half of the artists (X), without verdicts. This paper is the verdict stage. Each signal in the register's Stage 3 list (G2; D-033, D-034, D-036) gets one pre-committed test, in its simplest pre-registered form. The tests and decision rules were committed before any Stage 3 result (`PLAN.md`, commit `01f6168`). The robustness checks added after the referee report, and the rule for recommending a drop, were committed before their results (D-038, commit `aee6720`).

The paper answers the first part of the problem statement: which signals are *statistically relevant*, in the programme's sense of significant after accounting for how many were tried, material against the break-even hurdle, and, where the data allow, replicated (`RESEARCH_PROGRAMME.md`, section 1).

The main result is that one market-microstructure signal, the shape of the ask distribution, is robust. Audience and attention signals mostly fail, except Spotify listener growth, which the earlier run had already seen.

## 2. Related literature

- **Resale markets.** Resale ticket markets are studied as markets for a perishable good with dispersed sellers. Courty (2003) reviews the economics of resale. Leslie and Sorensen (2014) estimate the welfare effects of resale in concert markets. Sweeting (2012) shows that sellers on a secondary market cut prices as the event approaches, which is why the lifecycle is a control in every test here.
- **Hedonic pricing.** Rosen (1974) is the source of the "seats are priced like houses" view behind S14 and S15.
- **Short-horizon reversal** in asset prices (Jegadeesh 1990; Lehmann 1990) is the analogue of S18. One standard reading is temporary price pressure from liquidity demand (Grossman and Miller 1988).
- **Inference.** Clustered standard errors follow Petersen (2009) and Cameron, Gelbach and Miller (2011). Driscoll and Kraay (1998) handle dependence within dates.
- **Multiple testing.** Benjamini and Hochberg (1995) for the pre-registered family; Harvey, Liu and Zhu (2016) for the |t| ≥ 3 bar on data-found signals.

## 3. Data

- **Source.** Ticker (findticker.com), a data vendor that watches the marketplaces. The price is the Vivid Seats (vividseats.com) median ask before fees, from the daily series or the intraday snapshot, never mixed within a price change (D-027). The cheapest ask comes from the same rows.
- **Sample.**
  - Priced events of the X+K artists, add-on products excluded (D-028): 244 artists and 1,952 events.
    - X: 127 artists, 1,091 events.
    - K: 117 artists, 861 events.
  - Some artists in the split have no scoreable price change, hence fewer than WP-1's 256 priced performers.
- **Origins.** Every day for the 1-day horizon; Mondays for 1 and 2 weeks. Only origins with at least h days to the show.
  - Price changes: 91,849 at 1 day, 11,836 at 1 week and 9,303 at 2 weeks.
  - Origins run from 2025-10-27 to 2026-11-28.
- **Time profile.** The window is long but thin at the start: 90.9% of 1-day rows, 88.6% of 1-week rows and 85.5% of 2-week rows date from 1 September 2026 or later.
- **Collection mode.** Backfilled rather than live collection: 83% of 1-day rows (76,424 of 91,849), 90% of 1-week rows (10,648 of 11,836) and 100% of 2-week rows. Live collection starts on 2026-11-18.
- **Seat tests** use completed sales (Vivid Seats and StubHub, via Ticker), which sit near the show. They're restricted as in WP-1: event-days with at least 5 sales, section-days with at least 3 for S15.
- **The holdout** (after 2026-11-29) is not touched; the script asserts it.

## 4. Hypotheses

| Code | Signal (base measure, G2) | Mechanism | Expected sign | Source | Track | Sample |
|---|---|---|---|---|---|---|
| S02 | Spotify monthly listeners, 4-week log growth, lag 7 | More potential buyers for fixed seats | + | owner, prior-run | forecast | X+K |
| S03 | Mean 4-week growth of 4 follower series (≥ 2 of 4), lag 7 | Committed fan base | + | owner, prior-run | forecast | X+K |
| S04_1w, S04_4w | 1-week and 4-week growth of 7-day Wikipedia views, lag 7 | Attention spikes | + | theory, prior-run | forecast | X+K |
| S05 | Google Trends 4-week % change, lag 7 | Search intent | + | theory | forecast | X+K |
| S06 | 7-day log change in listings | Supply | − | theory, prior-run | forecast | X+K |
| S07 | Listings ÷ venue capacity | Supply overhang | − | theory | forecast | X+K |
| S09 | Venue tier dummies (small vs large tested) | Scarce seats, devoted fans | + | owner | forecast | X+K |
| S10 | Friday or Saturday show | Travelling and casual buyers | + | theory, prior-run | forecast | X+K |
| S13_us | US show | Different fees and buyers | ? | theory, prior-run | forecast | X+K |
| S18 | 7-day log change in the median | Overreaction, then reversal | − | prior-run | forecast | X+K |
| S19 | log(median ÷ cheapest ask) | Thin low end or seller disagreement | ? | theory | forecast | X+K |
| S20 | 7-day completed sales ÷ listings | Trades reveal demand | + | theory | forecast | X+K |
| S23 | Other shows, same city and month | Competition for buyers | − | theory | forecast | X+K |
| dS02, dS03, dS04 | Change in S02's, S03's, S04's series over the same window as the price change | as above | + | as above (prior-run) | driver | X+K |
| dS06 | Change in listings over the same window | Supply | − | theory, prior-run | driver | X+K |
| S14 | GA vs reserved, within the event-day (completed sales) | GA trades more easily | + | owner | level | X+K |
| S15 | Rows 1 to 5 vs the section-day median (completed sales) | Location premium | + | owner | level | X+K |
| S26 | Median hours from listing to sale, last 7 days | Fast sales mean demand above the ask | − | data-found | forecast | K |

**Prior-run label (D-038 item 4).** A signal is "in development only, confirmation only in time" if the register lists `prior-run` as its source, or if it's the driver version of such a signal.

**Not estimable yet:**
- S11: status history only from 2026-11-12;
- S12: face value on 2.1% of events;
- S21: AQ prices only from 2026-11-17;
- S24: about 3 months of dense data;
- S25: needs a city mapping;
- S27: 4 days of AQ listing changes.

**Parked:** S08, S16, S17 and S22.

## 5. Methodology

For a signal s, an event e, an origin t and a horizon h ∈ {1, 7, 14} days:

$$\Delta \log P_{e,t+h} = \alpha_{d(e,t)} + \gamma_{\text{tier}(e)} + \delta_{m(t)} + \beta\, z_{e,t} + \varepsilon_{e,t+h}$$

- **The variables:**
  - ΔlogP is the same-source log change of the median ask;
  - α are days-to-show bucket effects (0 to 3, 4 to 7, 8 to 14, 15 to 30, 31 to 60, 61 to 90, 91 to 180, 181 and up);
  - γ are venue-tier effects;
  - δ are calendar-month effects of the origin.
- **Trimming and scaling:** both the change and the signal are winsorized at their 1st and 99th percentiles over the test's rows. The signal is then standardized, so 100β is the effect in points per standard deviation (D-036 item 2).
- **Dummy signals:** S10 and S13_us enter as 0/1, so 100β is the gap between the groups. S09 replaces the tier control with tier dummies, large venues as the base, and the "small" coefficient is tested.
- **Driver track:** z is the signal's change over [t, t+h], with no lag.

**Standard errors.** Three are computed and the largest is used (programme, section 5):
1. clustered by artist;
2. two-way clustered by artist and origin week (Cameron, Gelbach and Miller 2011);
3. Driscoll and Kraay (1998) over origin dates, with Bartlett weights and 1 lag (2 at h = 14).

Across the 55 family tests, the artist SE was the largest 18 times, the two-way 20 times and Driscoll-Kraay 17 times. p-values are two-sided, from a t distribution with G − 1 degrees of freedom, G being the smaller cluster count. The SE code is checked against statsmodels (one-way and two-way) and linearmodels (Driscoll-Kraay) in `tests/test_inference.py`.

**Seat tests.**
- **S15:** the mean of log(price ÷ section-day median price) for rows 1 to 5, against zero.
- **S14:** log(price ÷ event-day median price) regressed on a GA dummy with event-day fixed effects, in event-days with both GA and reserved sales.
- **Errors:** clustered by artist and by event, the larger used.

**Multiple testing and verdicts.** BH at q = 0.10 over the 55 pre-specified tests (14 forecast and 4 driver signals at 3 horizons, plus S14). S15 left the family under the coverage rule (D-037 item 2). A signal **passes** if, at 1 day or 1 week:
1. its BH-adjusted p is at most 0.10;
2. it has the expected sign;
3. it's material: at least 0.25 points per standard deviation, or at least 1 point of break-even probability (from a linear probability model of the indicator that the raw change exceeds log 1.075, same right-hand side), in the effect's direction.

Further rules:
- A pass at 2 weeks only is labelled as such.
- For seat premia, the bar is 1 point, a default flagged for Loick at G3.
- The data-found S26 needs |t| ≥ 3 on K.
- **Coverage rule:** fewer than 30 artists or 4 origin weeks gives "can't tell".

**Flags that don't change a verdict (D-038), but shape the G3 recommendation:**
- **Knife-edge:** the BH-adjusted p recomputed with df = min(number of origin weeks holding 90% of the test's rows, number of artists) − 1. A pass that fails under it is flagged.
- **Drop rule**, committed before the revised results: a passing signal is recommended for dropping if, in K only, the fair check or untrimmed, its estimate at the passing horizon has the opposite sign or is below one third of the headline.

**Robustness** (outside the family; each one a logged trial):
1. K only;
2. untrimmed;
3. the fair check by signal level (D-036): artist × origin fixed effects for show-level signals, one weight per artist and origin for artist-level ones;
4. S18 and S19 measured one day earlier;
5. dS06 against the change in the cheapest ask;
6. GA excluding floor and pit sections (D-037 item 3).

**Added after the referee report and committed before running them (D-038)**, for the signals that passed:
1. X only;
2. origin-date fixed effects in place of the month control;
3. live collection only at 1 day (origins from 2026-11-18 to 2026-11-28, so labelled "thin");
4. Driscoll-Kraay with 5 lags at 1 day;
5. the change in the cheapest ask as the target;
6. for S19: common rows with its day-earlier version, S18 as an added control, and the target measured from t + 1;
7. S20 with the sales window shifted a day back;
8. floor GA against reserved floor seats.

## 6. Results

Each cell shows the effect in points per standard deviation (or the group gap for dummies), then (t), then [BH-adjusted p]. The bar is at most 0.10 and an effect of at least 0.25 points. Data-found S26 shows the unadjusted p.

**Table 1. Forecast track, X+K (244 artists).**

| Signal | Code | 1 day | 1 week | 2 weeks | Verdict (pre-registered rule) |
|---|---|---|---|---|---|
| Spotify listener growth | S02 | +0.08 (+2.5) [0.070] | +0.53 (+3.4) [0.009] | +1.25 (+3.0) [0.025] | passes; in development only, confirmation only in time |
| Follower growth index | S03 | -0.01 (-0.1) [0.994] | -0.03 (-0.1) [0.994] | +0.12 (+0.1) [0.994] | rejected |
| Wikipedia views, 1-week growth | S04_1w | +0.07 (+1.5) [0.295] | -0.15 (-0.9) [0.571] | -0.30 (-1.4) [0.304] | rejected |
| Wikipedia views, 4-week growth | S04_4w | -0.01 (-0.2) [0.994] | -0.20 (-0.9) [0.588] | -0.26 (-0.6) [0.751] | rejected |
| Google Trends change | S05 | +0.00 (+0.0) [0.994] | +0.41 (+1.5) [0.327] | +0.65 (+1.1) [0.539] | rejected |
| Listing-count change (past week) | S06 | -0.20 (-5.0) [<0.001] | -0.51 (-2.0) [0.154] | -0.67 (-1.9) [0.160] | rejected (significant at 1 day but below the bar) |
| Listings / venue capacity | S07 | +0.05 (+1.5) [0.282] | +0.29 (+1.0) [0.517] | +0.46 (+0.9) [0.571] | rejected |
| Small venue (vs large) | S09 | -0.30 (-1.9) [0.167] | +0.29 (+0.2) [0.994] | +0.54 (+0.2) [0.994] | rejected |
| Weekend show | S10 | -0.01 (-0.3) [0.970] | -0.08 (-0.3) [0.948] | -0.60 (-1.5) [0.295] | rejected |
| US show (vs Canada) | S13_us | -0.13 (-1.2) [0.402] | +0.12 (+0.1) [0.994] | -0.00 (-0.0) [0.999] | rejected |
| Last week's price move | S18 | -0.11 (-2.1) [0.125] | -0.66 (-2.3) [0.093] | -1.08 (-2.3) [0.093] | passes; in development only, confirmation only in time |
| Cheapest-to-median gap | S19 | -0.51 (-6.2) [<0.001] | -2.06 (-6.6) [<0.001] | -3.45 (-6.9) [<0.001] | passes |
| Completed-sales volume | S20 | -0.00 (-0.0) [0.994] | +0.22 (+0.4) [0.948] | +1.58 (+2.6) [0.147] | rejected (after the look-ahead fix, D-049, D-050) |
| Other shows, same city and month | S23 | +0.02 (+0.9) [0.573] | -0.07 (-0.4) [0.948] | -0.03 (-0.1) [0.994] | rejected |

**Table 2. Driver track (not tradable), X+K.**

| Signal | Code | 1 day | 1 week | 2 weeks | Verdict (pre-registered rule) |
|---|---|---|---|---|---|
| Spotify listener change, same window | dS02 | +0.05 (+2.0) [0.154] | +0.37 (+2.9) [0.029] | +0.67 (+2.8) [0.034] | passes; in development only, confirmation only in time (dropped at G3, D-042) |
| Follower change, same window | dS03 | +0.02 (+0.6) [0.751] | +0.53 (+2.4) [0.089] | +0.88 (+1.9) [0.167] | passes; in development only, confirmation only in time |
| Wikipedia change, same window | dS04 | -0.02 (-0.6) [0.769] | +0.29 (+1.2) [0.439] | +0.40 (+1.6) [0.263] | rejected |
| Listing-count change, same window | dS06 | -0.86 (-8.2) [<0.001] | -2.76 (-5.8) [<0.001] | -3.38 (-3.8) [0.004] | passes; in development only, confirmation only in time |

**Table 3. Data-found signal, K only (|t| ≥ 3 needed; unadjusted p).**

| Signal | Code | 1 day | 1 week | 2 weeks | Verdict |
|---|---|---|---|---|---|
| Time to sell | S26 | +0.06 (+1.2) [0.262] | +0.07 (+0.2) [0.878] | -0.16 (-0.2) [0.876] | rejected (78 artists, 8 weeks at 1 day) |

**Table 4. Seat premia on completed sales (level track).** Log points × 100, with the ratio in brackets.

| Test | Premium | t | p | Sales | Artists | Events | Status |
|---|---|---|---|---|---|---|---|
| S14: GA vs reserved, same event-day (X+K) | +43.4 (ratio +54%) | 3.23 | adjusted 0.014 | 5,093 | 38 | 94 | passes |
| S14 on K | +58.9 | 5.04 | unadjusted <0.001 | 2,810 | 19 | 41 | can't tell (under 30 artists) |
| S14, GA not on the floor or pit (X+K) | +10.5 | 0.73 | unadjusted 0.473 | 1,012 | 23 | 33 | can't tell |
| S14, floor GA vs reserved floor (X+K) | -2.5 | -0.50 | unadjusted 0.625 | 318 | 13 | 23 | can't tell |
| S15: rows 1 to 5 vs the section-day median (X+K) | +7.2 (ratio +7.4%) | 3.87 | not in family | 209 | 27 | 49 | can't tell (under 30 artists) |
| S15 on K | +5.7 | 4.01 | unadjusted 0.002 | 99 | 13 | 23 | can't tell |

**The mechanical count.** By the pre-registered rule:
- seven signals pass: S19, S18, S02, dS06, dS03, dS02 and S14;
- S20 is rejected (it passed at 2 weeks only before the look-ahead fix, D-049);
- S15 is "can't tell";
- everything else is rejected.

The recommendations, which apply the D-038 flags, are in section 10.

**Reading the passing coefficients in plain English.**
- **S19:** a cheapest-to-median gap one standard deviation wider than usual comes before a median ask about 2.1% lower one week later, relative to otherwise similar shows at the same point in their countdown. The cheapest ask, meanwhile, ends about 1.2% *higher* (section 7).
- **S18:** a show whose median rose one standard deviation more than usual over the past week ends the next week about 0.7% lower.
- **S02:** an artist whose Spotify listeners grew one standard deviation faster over four weeks (measured a week ago) sees their shows' median ask rise about 0.5% more over the next week, and the cheapest ask about as much.
- **dS06:** in a week when a show's listings grow one standard deviation more than usual, its median ask falls about 2.8% in that same week.
- **dS03:** in a week when an artist's follower counts grow one standard deviation more than usual, the median ask rises about 0.5% in that same week.

**Break-even.** On all rows, 3.5% of 1-day changes, 10.7% of 1-week changes and 14.8% of 2-week changes clear the 7.5% break-even.

The break-even probability models (Table 5) measure something different from the mean. The probability of a large rise depends on how widely prices move as well as on their average. The table is descriptive: only the materiality rule uses it, and no signal passed on it alone.
- **Agreeing with the mean effect:** S19 and S18 lower the probability at every horizon. dS03 raises it, and so does S20 (rejected on its mean effect).
- **Not significant with the mean effect:** S07 (listings relative to venue size) and S13_us (US shows) are strongly linked to a *lower* probability of clearing break-even, though their mean effects aren't significant. Large supply relative to the room, and US shows, see fewer big rises.
- **Against its expected sign:** S23 (competing shows) is linked to a *higher* probability at 1 and 2 weeks.
- **S02 is mixed:** −0.52 (p 0.002) at 1 day, −0.64 (p 0.13) at 1 week, +1.13 (p 0.35) at 2 weeks. So the v0.1 sentence that Spotify growth "shifts the average, not the tail" overstated a single horizon and is withdrawn.

**Table 5. Break-even probability models, all family tests.** Points of probability of a raw change above 7.5%, per standard deviation (or group gap), [unadjusted p].

| Signal | 1 day | 1 week | 2 weeks |
|---|---|---|---|
| S02 | -0.52 [0.002] | -0.64 [0.132] | +1.13 [0.352] |
| S03 | -0.03 [0.904] | +0.90 [0.280] | +2.20 [0.140] |
| S04_1w | -0.11 [0.530] | -0.33 [0.417] | -0.09 [0.863] |
| S04_4w | +0.05 [0.690] | +0.20 [0.697] | -0.18 [0.811] |
| S05 | -0.21 [0.187] | +0.24 [0.727] | +0.25 [0.838] |
| S06 | -0.14 [0.359] | -1.00 [0.067] | -1.81 [0.004] |
| S07 | -1.64 [<0.001] | -4.50 [<0.001] | -5.81 [<0.001] |
| S09 | +0.60 [0.601] | -2.70 [0.455] | -4.64 [0.328] |
| S10 | -0.14 [0.590] | +0.01 [0.988] | -0.36 [0.759] |
| S13_us | -2.04 [<0.001] | -4.51 [0.027] | -3.84 [0.254] |
| S18 | -0.68 [<0.001] | -1.97 [0.001] | -2.02 [0.024] |
| S19 | -0.35 [0.059] | -1.03 [0.042] | -2.31 [0.006] |
| S20 | +2.37 [<0.001] | +3.81 [0.014] | +6.89 [0.004] |
| S23 | +0.17 [0.229] | +1.69 [<0.001] | +1.64 [0.006] |
| dS02 | -0.39 [<0.001] | -0.29 [0.456] | +0.96 [0.142] |
| dS03 | +0.05 [0.740] | +1.49 [0.060] | +3.43 [0.004] |
| dS04 | -0.11 [0.408] | -0.06 [0.910] | +0.45 [0.573] |
| dS06 | -0.36 [0.142] | -2.63 [<0.001] | -3.80 [<0.001] |

**Summary of the family.** 16 of 55 tests are significant after BH (18 have an unadjusted p below 0.05). With q = 0.10, the expected number of false discoveries among the 16 is on average at most 1.6.

## 7. Robustness

Robustness cells show the effect (t) [unadjusted p].

**Table 6. Knife-edge flags and the drop rule (D-038), for every passing signal and horizon.**

| Signal | Horizon | Headline adjusted p | Weeks holding 90% of rows | Adjusted p with that df | Knife-edge | K only | Fair check | Untrimmed | Drop rule |
|---|---|---|---|---|---|---|---|---|---|
| S02 | 7 days | 0.009 | 12 | 0.035 | no | +0.44 | +0.69 | +0.54 | no |
| S02 | 14 days | 0.025 | 16 | 0.051 | no | +0.69 | +0.88 | +1.14 | no |
| S18 | 7 days | 0.093 | 14 | 0.146 | yes | -0.84 | -1.26 | -1.04 | no |
| S18 | 14 days | 0.093 | 14 | 0.146 | yes | -1.14 | -1.98 | -1.51 | no |
| S19 | 1 day | <0.001 | 12 | <0.001 | no | -0.63 | -0.59 | -0.82 | no |
| S19 | 7 days | <0.001 | 14 | <0.001 | no | -2.02 | -2.56 | -2.47 | no |
| S19 | 14 days | <0.001 | 15 | <0.001 | no | -3.53 | -4.23 | -3.58 | no |
| dS02 | 7 days | 0.029 | 9 | 0.102 | yes | +0.04 | -0.06 | +0.32 | triggered |
| dS02 | 14 days | 0.034 | 8 | 0.122 | yes | -0.00 | +0.03 | +0.62 | triggered |
| dS03 | 7 days | 0.089 | 9 | 0.160 | yes | +0.40 | +0.55 | +0.45 | no |
| dS06 | 1 day | <0.001 | 12 | <0.001 | no | -0.87 | -0.69 | -1.40 | no |
| dS06 | 7 days | <0.001 | 14 | <0.001 | no | -1.87 | -1.69 | -4.83 | no |
| dS06 | 14 days | 0.004 | 14 | 0.018 | no | -2.06 | -2.08 | -4.68 | no |

**Table 7. Further robustness (v0.1 checks), for the passing signals and S06.**

| Signal | h | Headline, X+K | K only | Fair check | Untrimmed | Extra |
|---|---|---|---|---|---|---|
| S19 | 1 | -0.51 (-6.2) | -0.63 (-5.7) [<0.001] | -0.59 (-8.7) [<0.001] | -0.82 (-4.0) [<0.001] | a day earlier: -0.29 (-6.0) [<0.001] |
| S19 | 7 | -2.06 (-6.6) | -2.02 (-6.8) [<0.001] | -2.56 (-8.2) [<0.001] | -2.47 (-4.4) [<0.001] | a day earlier: -1.67 (-7.0) [<0.001] |
| S19 | 14 | -3.45 (-6.9) | -3.53 (-5.3) [<0.001] | -4.23 (-8.3) [<0.001] | -3.58 (-4.9) [<0.001] | a day earlier: -3.10 (-7.1) [<0.001] |
| S18 | 1 | -0.11 (-2.1) | -0.16 (-2.5) [0.017] | -0.26 (-5.2) [<0.001] | -0.33 (-3.6) [<0.001] | a day earlier: -0.09 (-2.3) [0.027] |
| S18 | 7 | -0.66 (-2.3) | -0.84 (-2.3) [0.026] | -1.26 (-4.8) [<0.001] | -1.04 (-2.8) [0.007] | a day earlier: -0.53 (-2.3) [0.029] |
| S18 | 14 | -1.08 (-2.3) | -1.14 (-2.5) [0.016] | -1.98 (-5.6) [<0.001] | -1.51 (-2.8) [0.007] | a day earlier: -0.78 (-2.3) [0.029] |
| S02 | 1 | +0.08 (+2.5) | +0.09 (+2.0) [0.049] | +0.08 (+0.9) [0.362] | +0.10 (+1.9) [0.070] |  |
| S02 | 7 | +0.53 (+3.4) | +0.44 (+2.3) [0.026] | +0.69 (+1.8) [0.075] | +0.54 (+3.0) [0.005] |  |
| S02 | 14 | +1.25 (+3.0) | +0.69 (+1.0) [0.341] | +0.88 (+1.3) [0.208] | +1.14 (+2.5) [0.017] |  |
| S20 | 1 | -0.00 (-0.0) | +0.06 (+0.5) [0.603] | -0.04 (-0.5) [0.664] | +0.13 (+0.8) [0.471] |  |
| S20 | 7 | +0.22 (+0.4) | +1.01 (+1.1) [0.302] | +0.54 (+1.0) [0.344] | -0.18 (-0.4) [0.706] |  |
| S20 | 14 | +1.58 (+2.6) | +2.24 (+3.8) [0.013] | +1.76 (+2.5) [0.053] | +0.70 (+0.7) [0.524] |  |
| dS06 | 1 | -0.86 (-8.2) | -0.87 (-6.1) [<0.001] | -0.69 (-7.5) [<0.001] | -1.40 (-4.1) [<0.001] | on the cheapest ask: -1.23 (-21.7) [<0.001] |
| dS06 | 7 | -2.76 (-5.8) | -1.87 (-4.4) [<0.001] | -1.69 (-5.2) [<0.001] | -4.83 (-6.8) [<0.001] | on the cheapest ask: -3.26 (-11.6) [<0.001] |
| dS06 | 14 | -3.38 (-3.8) | -2.06 (-2.4) [0.023] | -2.08 (-3.3) [0.002] | -4.68 (-3.9) [<0.001] | on the cheapest ask: -4.78 (-12.1) [<0.001] |
| dS03 | 1 | +0.02 (+0.6) | +0.04 (+0.7) [0.504] | +0.03 (+0.6) [0.548] | +0.11 (+1.4) [0.156] |  |
| dS03 | 7 | +0.53 (+2.4) | +0.40 (+1.7) [0.102] | +0.55 (+2.6) [0.013] | +0.45 (+1.7) [0.101] |  |
| dS03 | 14 | +0.88 (+1.9) | +1.06 (+1.9) [0.068] | +1.09 (+2.7) [0.010] | +0.98 (+1.9) [0.058] |  |
| dS02 | 1 | +0.05 (+2.0) | -0.03 (-0.4) [0.708] | +0.05 (+0.9) [0.351] | +0.03 (+0.9) [0.390] |  |
| dS02 | 7 | +0.37 (+2.9) | +0.04 (+0.2) [0.809] | -0.06 (-0.2) [0.832] | +0.32 (+2.4) [0.020] |  |
| dS02 | 14 | +0.67 (+2.8) | -0.00 (-0.0) [0.996] | +0.03 (+0.1) [0.953] | +0.62 (+2.5) [0.018] |  |
| S06 | 1 | -0.20 (-5.0) | -0.18 (-4.6) [<0.001] | -0.12 (-3.2) [0.003] | -0.30 (-3.8) [<0.001] |  |
| S06 | 7 | -0.51 (-2.0) | -0.81 (-2.3) [0.027] | -0.41 (-1.2) [0.229] | -0.43 (-0.8) [0.412] |  |
| S06 | 14 | -0.67 (-1.9) | -1.08 (-2.2) [0.033] | -0.58 (-1.3) [0.197] | -0.63 (-1.0) [0.300] |  |

**Table 8. Robustness added after the referee report (D-038).**

| Check | Signal | 1 day | 1 week | 2 weeks |
|---|---|---|---|---|
| Cheapest-ask target | S19 | +0.29 (+4.4) [<0.001] | +1.22 (+2.6) [0.012] | +1.89 (+2.2) [0.036] |
| Cheapest-ask target | S18 | +0.14 (+4.4) [<0.001] | +0.10 (+0.3) [0.789] | -0.07 (-0.2) [0.852] |
| Cheapest-ask target | S02 | +0.04 (+0.8) [0.438] | +0.54 (+2.0) [0.055] | +1.12 (+3.0) [0.004] |
| Cheapest-ask target | S20 | +0.28 (+3.1) [0.017] | +0.50 (+0.7) [0.517] | +1.56 (+2.4) [0.060] |
| Common rows | S19 | -0.44 (-6.2) [<0.001] | -2.00 (-6.6) [<0.001] | -3.48 (-6.9) [<0.001] |
| Common rows, a day earlier | S19_skip | -0.29 (-5.9) [<0.001] | -1.61 (-6.6) [<0.001] | -3.00 (-6.7) [<0.001] |
| With S18 as control | S19 | -0.24 (-8.5) [<0.001] | -1.26 (-6.7) [<0.001] | -2.42 (-6.5) [<0.001] |
| Target from t+1 | S19 |  | -1.36 (-6.5) [<0.001] | -2.54 (-7.0) [<0.001] |
| Target from t+1 | S18 |  | -0.37 (-1.4) [0.174] | -0.90 (-2.3) [0.027] |
| Origin-date effects | S19 | -0.51 (-6.2) [<0.001] | -2.07 (-6.7) [<0.001] | -3.45 (-7.0) [<0.001] |
| Origin-date effects | S18 | -0.12 (-2.2) [0.030] | -0.68 (-2.4) [0.023] | -1.10 (-2.3) [0.026] |
| Origin-date effects | S02 | +0.08 (+2.6) [0.011] | +0.57 (+3.4) [0.001] | +1.25 (+3.1) [0.003] |
| Origin-date effects | S20 | +0.00 (+0.0) [0.978] | +0.26 (+0.5) [0.649] | +1.61 (+2.7) [0.043] |
| Origin-date effects | dS06 | -0.85 (-8.0) [<0.001] | -2.74 (-5.8) [<0.001] | -3.36 (-3.8) [<0.001] |
| Origin-date effects | dS03 | +0.02 (+0.6) [0.570] | +0.53 (+2.3) [0.023] | +0.85 (+1.8) [0.076] |
| Origin-date effects | dS02 | +0.05 (+2.1) [0.042] | +0.39 (+3.3) [0.002] | +0.67 (+2.8) [0.007] |
| X only | S19 | -0.43 (-4.3) [<0.001] | -2.13 (-4.0) [<0.001] | -3.42 (-4.7) [<0.001] |
| X only | S18 | -0.07 (-1.0) [0.325] | -0.53 (-1.4) [0.177] | -1.06 (-2.0) [0.055] |
| X only | S02 | +0.08 (+1.9) [0.061] | +0.67 (+2.9) [0.006] | +1.79 (+3.2) [0.003] |
| X only | S20 | -0.08 (-0.8) [0.439] | -0.70 (-1.6) [0.153] | +1.02 (+0.9) [0.417] |
| X only | dS06 | -0.84 (-6.4) [<0.001] | -3.71 (-5.3) [<0.001] | -4.52 (-3.9) [<0.001] |
| X only | dS03 | +0.01 (+0.2) [0.874] | +0.53 (+1.6) [0.114] | +0.53 (+0.8) [0.447] |
| X only | dS02 | +0.07 (+2.7) [0.011] | +0.55 (+3.2) [0.003] | +1.06 (+3.3) [0.002] |
| Live collection only (last 11 days) | S19 | -0.50 (-3.8) [0.165] thin |  |  |
| Live collection only (last 11 days) | S18 | -0.22 (-1.2) [0.453] thin |  |  |
| Live collection only (last 11 days) | S02 | +0.10 (+1.7) [0.340] thin |  |  |
| Live collection only (last 11 days) | dS06 | -1.31 (-2.6) [0.231] thin |  |  |
| Driscoll-Kraay, 5 lags | S18 | -0.11 (-2.1) [0.039] |  |  |
| Driscoll-Kraay, 5 lags | dS03 | +0.02 (+0.7) [0.513] |  |  |
| Sales in (t-8, t-1] | S20 | | | +1.48 (+2.0) [0.107] |
| Cheapest-ask target, common rows (D-040) | S19 | +0.28 (+3.9) [<0.001] | +1.16 (+2.4) [0.018] | +1.78 (+2.0) [0.051] |
| Cheapest-ask target, common rows, a day earlier (D-040) | S19_skip | +0.20 (+3.3) [0.002] | +0.97 (+2.1) [0.041] | +1.55 (+1.8) [0.079] |
| Cheapest-ask target from t+1 (D-040) | S19 | | +1.07 (+3.1) [0.004] | +1.76 (+2.2) [0.032] |

**Signal by signal:**
- **S19 (the gap)** survives every variant:
  - on K, within artist, untrimmed, with origin-date effects, and with the stricter df;
  - on live collection alone (the last 11 days of origins) the size is the same (−0.50 vs −0.51), but that's too little data to test;
  - against the day-t median: on common rows, measuring S19 a day earlier shrinks the effect from −2.00 to −1.61 at 1 week; with S18 as a control it's −1.26; with the target measured from t + 1 it's −1.36.

  So part of the headline effect is shared short-lived price noise. A robust core of about −1.3 to −1.6 points per standard deviation at 1 week remains (t −6.5 or beyond).

  **Against the cheapest ask the sign flips** (+1.22 at 1 week, t 2.6): the gap closes from both ends. The same shared-price checks (D-040) shrink it by about 15 to 20%:
  - S19 measured a day earlier, on common rows: +0.97 (t 2.1);
  - the target measured from t + 1: +1.07 (t 3.1).

  It holds, but it rests on t-ratios of 2 to 3 against 6 to 7 on the median side, and it's an unadjusted robustness result, outside the BH family.
- **S18 (last week's move)**:
  - **Knife-edge:** adjusted p 0.146 under the stricter df, at both 1 and 2 weeks.
  - **Mixed halves:** stronger on K (−0.84) than on X (−0.53, t −1.4).
  - **Weaker from t + 1:** −0.37 (t −1.4) at 1 week. The 1-day effect is only −0.11, so most of that drop comes from the target sharing the day-t median with the signal, not from a reversal on the first day.
  - **On the cheapest ask:** no effect at 1 or 2 weeks; at 1 day it *raises* the cheapest ask (+0.14, t 4.4).
  - **Reading:** consistent with temporary moves in the median from the listing mix (WP-1's composition effect), more than with a reversal a buyer could use.
- **S02 (Spotify growth)** holds with origin-date effects (+0.57, t 3.4), under the stricter df (adjusted p 0.035), on X and on K at 1 week (K +0.44, t 2.3), and on the cheapest ask (+0.54 at 1 week, +1.12 at 2 weeks). At 2 weeks it weakens on K (+0.69, t 1.0) and with one weight per artist (t 1.3). The live-only estimate has the same sign (+0.10, thin).
- **S20 (sales volume, 2 weeks), after the look-ahead fix (D-049):** +1.58 (t 2.6), but the BH-adjusted p is 0.147, so it doesn't pass.
  - **Coverage:** 1,679 rows, was 6,337.
  - **Splits across the halves:** +2.24 on K, but +1.02 (t 0.9) on X.
  - **Untrimmed:** +0.70 (t 0.7).
  - **Window shifted a day back:** +1.48 (t 2.0).
  - Rejected at G3 (D-050).
- **dS06 (listing change, same week)** holds everywhere, on both halves and with origin-date effects. It's at least as strong on the cheapest ask (−3.26 at 1 week). The cheapest ask is the price most exposed to a mechanical channel: new listings can undercut it, and the cheapest tickets sell first. So this check can't separate a supply effect from mechanics. The question stays open until AQ's records of new, removed and repriced listings cover enough weeks (D-034 item 4).
- **dS03 (follower change, same week):**
  - **Knife-edge:** adjusted p 0.160 under the stricter df.
  - **Weaker on K and X separately** (t 1.7 and 1.6).
  - **But consistent in sign and size everywhere** (+0.40 to +0.55 at 1 week).
- **dS02 (Spotify change, same week)** triggers the drop rule at both horizons where it passes:
  - near zero on K (+0.04, t 0.2) and with one weight per artist (−0.06, t −0.2);
  - but strong on X (+0.55, t 3.2) and untrimmed (+0.32, t 2.4).

  The headline comes from the exploration half and from artists with many shows.
- **S06 (forecast)** is consistently significant at 1 day but below the bar (0.20 points), and not robust at 1 or 2 weeks.

**GA (S14).**
- **What "GA" covers:** 74.7% of the GA sales in the test are floor or pit sections (70.7% on K).
- **The two mechanisms can't be separated in this data**, location near the stage vs the registered "GA trades more easily":
  - **GA not on the floor:** +10.5 log points (t 0.7) on 23 artists. Too few to tell, with a wide interval. Non-floor GA is often lawn or balcony, a worse location.
  - **Floor GA against reserved floor seats** (the same location band): −2.5 (t −0.5), on 13 artists, also too few.
- **Reading:** the sign is as registered, and the premium is large, but which mechanism drives it is open.

**S15** on K alone: +5.7 log points (t 4.0), 13 artists.

## 7b. Segmentation by genre and artist size (addendum after G3, D-041)

Loick asked, at G3, whether the relationships hold within genres, with Simpson's paradox in mind. The paradox: a relationship that holds in the pooled data can reverse inside every subgroup when the groups differ in both the signal and the outcome.

**The groups**, set before any result:
- **Genre** (from `performers.category`, one per artist), in 5 groups: Rock (with metal, alternative and folk) 67 artists, Country 34, Hip-Hop/R&B 43, Pop/Dance 41, Other 59.
- **Artist size**, by Spotify monthly listeners in the platform's tier table, with terciles over the whole table (D-049): small (up to 2.0 million), medium (up to 9.0 million), large, and unknown. In the sample: 39 small, 45 medium, 47 large, and 113 with no listener count.

**For each signal that passed G3**, at its passing horizons:
- the headline with genre fixed effects added;
- the same regression inside each group (groups under 15 artists are "can't tell");
- Cochran's Q test of equal effects across groups;
- a Simpson flag: the genre-effects estimate reverses the pooled sign, or groups holding most rows have the opposite sign.

All 132 statistics are trials (E-811 to E-942), outside the BH family.

**Table 9. Segmentation by genre and artist size (D-041; effect in points per standard deviation, (t); robustness only).**

| Signal, horizon | Pooled | With genre effects | Rock | Country | Hip-Hop/R&B | Pop/Dance | Other | Genre heterogeneity p | Size: small | Size: medium | Size: large | Size: unknown | Size heterogeneity p | Simpson flag |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S19, 1 days | -0.51 (-6.2) | -0.52 (-6.9) | -0.59 (-5.2) | -0.57 (-2.6) | -0.69 (-4.5) | -0.29 (-2.5) | -0.57 (-5.4) | 0.209 | -0.52 (-3.5) | -0.46 (-4.8) | -0.45 (-2.8) | -0.69 (-4.1) | 0.663 | no |
| S19, 7 days | -2.06 (-6.6) | -2.11 (-6.7) | -2.24 (-5.3) | -2.53 (-1.5) | -3.52 (-5.7) | -1.24 (-3.2) | -2.32 (-3.7) | 0.031 | -1.75 (-2.5) | -2.85 (-4.0) | -1.62 (-4.2) | -2.76 (-3.5) | 0.334 | no |
| S19, 14 days | -3.45 (-6.9) | -3.52 (-6.9) | -3.55 (-5.0) | -4.53 (-1.8) | -5.62 (-5.3) | -2.23 (-3.0) | -4.31 (-4.0) | 0.111 | -3.03 (-2.4) | -4.35 (-3.8) | -3.10 (-4.3) | -4.52 (-4.2) | 0.605 | no |
| S02, 7 days | +0.53 (+3.4) | +0.53 (+3.4) | +0.75 (+2.3) | +2.75 (+1.4) | +0.64 (+1.3) | +0.27 (+0.9) | -0.05 (-0.2) | 0.266 | +0.74 (+2.0) | +1.29 (+2.6) | +0.29 (+1.4) | +0.46 (+0.6) | 0.252 | no |
| S02, 14 days | +1.25 (+3.0) | +1.19 (+2.6) | +1.33 (+1.6) | +8.30 (+1.9) | +1.62 (+1.4) | +0.96 (+1.5) | +0.02 (+0.0) | 0.389 | can't tell | +2.67 (+2.8) | +0.67 (+1.5) | +0.82 (+0.8) | 0.164 | no |
| S18, 7 days | -0.66 (-2.3) | -0.67 (-2.3) | -0.87 (-2.9) | +0.12 (+0.1) | -2.18 (-3.1) | -0.20 (-0.5) | -0.45 (-1.0) | 0.132 | -1.42 (-2.4) | -0.14 (-0.3) | -0.90 (-1.9) | -0.74 (-2.1) | 0.437 | no |
| S18, 14 days | -1.08 (-2.3) | -1.10 (-2.4) | -1.69 (-3.8) | +0.17 (+0.1) | -2.46 (-2.8) | -0.53 (-1.0) | -0.62 (-0.9) | 0.168 | -2.99 (-2.8) | -0.66 (-0.9) | -0.87 (-1.9) | -0.94 (-1.8) | 0.289 | no |
| S20, 14 days | +1.58 (+2.6) | +1.61 (+2.9) | +1.88 (+2.2) | -3.01 (-0.9) | +1.86 (+1.4) | +2.05 (+1.4) | +1.33 (+0.5) | 0.670 | can't tell | -1.33 (-1.1) | +1.98 (+1.7) | +2.31 (+1.9) | 0.061 | no |
| dS06, 1 days | -0.86 (-8.2) | -0.86 (-8.1) | -0.65 (-5.0) | -1.38 (-5.4) | -1.26 (-3.9) | -0.88 (-3.2) | -0.69 (-4.7) | 0.054 | -1.08 (-5.7) | -0.72 (-3.6) | -0.92 (-4.6) | -0.74 (-4.4) | 0.484 | no |
| dS06, 7 days | -2.76 (-5.8) | -2.77 (-5.8) | -1.84 (-3.1) | -6.58 (-3.9) | -2.71 (-2.4) | -3.16 (-4.6) | -2.05 (-2.3) | 0.088 | -2.93 (-4.2) | -2.70 (-2.3) | -2.30 (-5.1) | -3.13 (-3.9) | 0.774 | no |
| dS06, 14 days | -3.38 (-3.8) | -3.38 (-3.8) | -2.29 (-2.1) | -6.97 (-2.2) | -2.35 (-1.4) | -5.36 (-6.3) | -1.66 (-1.1) | 0.062 | -3.77 (-4.1) | -3.44 (-2.0) | -3.13 (-3.5) | -2.67 (-2.0) | 0.913 | no |
| dS03, 7 days | +0.53 (+2.4) | +0.54 (+2.4) | +0.89 (+1.9) | +0.94 (+2.0) | +0.88 (+1.5) | +0.73 (+2.1) | -0.24 (-1.2) | 0.011 | -0.03 (-0.0) | +0.53 (+1.3) | +0.54 (+1.9) | +0.59 (+1.5) | 0.965 | no |

**What it shows:**
- **No Simpson's paradox.**
  - Adding genre effects leaves every estimate essentially unchanged (e.g. S19 at 1 week: −2.06 to −2.11).
  - No flag is raised.
  - For the show-level signals (S19, S18, S20, dS06), this was expected: the within-artist check (section 7) already removes everything an artist's shows share, genre included.
- **S19** has the same sign in every genre and every size group. Its strength varies across genres (Pop/Dance −1.24, Hip-Hop/R&B −3.52 at 1 week; heterogeneity p 0.031).
- **S02 (Spotify growth)** is positive in four genres and near zero in "Other". By size, it is clearest for medium (+1.29, t 2.6) and small artists (+0.74, t 2.0), and weak for large ones (+0.29, t 1.4). Heterogeneity isn't significant (p 0.252). The pattern fits the idea that audience growth matters more when the audience is smaller, but this is a reading, not a test.
- **S18** comes mostly from Hip-Hop/R&B (−2.18, t −3.1) and Rock (−0.87, t −2.9), and is near zero in Country.
- **dS03** is positive in four genres and negative in "Other" (heterogeneity p 0.011).
- **dS06** is negative in every group, strongest in Country (−6.58).
- **S20** (rejected after the look-ahead fix) is positive in Rock, Hip-Hop/R&B and Pop/Dance, and negative in Country.
- **Caution:** 24 heterogeneity tests were run, and about 1.2 would fall below 0.05 by chance; two did. The group estimates rest on 34 to 113 artists each. The 24 heterogeneity p-values are from the run after the D-049 fix. None of this changes a G3 verdict. It suggests interactions with genre or artist size to consider in Stage 4, only where a hypothesis supports them (programme, Stage 4).

## 8. Discussion

What the results say about why prices move:

1. **The gap between the median and the cheapest ask closes (S19).**
   - **What happens:** the median falls and the cheapest ask rises.
   - **The likely mechanism:** listings far above the cheapest are cut or withdrawn as the show approaches (Sweeting 2012), while the cheapest tickets sell and the next-cheapest becomes the new floor.
   - **Why this reading fits:** the effect grows with the horizon on both prices.
   - **Limits:** it's a market-internal reason. It says *how* the ask distribution adjusts, not *why* demand is high or low. For a buyer, the useful half is the cheapest-ask result; for a seller, the median result.
2. **Short-term moves in the median partly reverse (S18),** but a good part of the measured 1-week reversal is the shared day-t price, and there's none in the cheapest ask at 1 or 2 weeks. That points to temporary composition moves in the median rather than to an overreaction a trader could exploit. It's the ticket analogue of short-horizon reversal in stocks (Jegadeesh 1990; Lehmann 1990), with the same caution: microstructure noise can produce it.
3. **Supply moves prices at the same time (dS06).** More listings, lower prices, in the same week. That's consistent with a supply effect, but not tradable and not yet separable from mechanics.
4. **Audience growth: two patterns that don't fit one simple story.**
   - **Spotify:** *lagged* listener growth predicts both prices (S02), while the *same-window* Spotify change isn't robust (dS02).
   - **Followers:** the *same-window* change moves with prices (dS03, borderline), while *lagged* follower growth predicts nothing (S03).
   - **No mechanism read into the difference:**
     - both Spotify results are prior-run signals;
     - dS03 is knife-edge;
     - the two series are measured differently (monthly listeners are a rolling 28-day count, followers a stock).

     The safest reading: growth in an artist's audience is associated with rising prices, and the timing is not pinned down.
5. **Attention measures** (Wikipedia, Google Trends) don't move prices here.
6. **Venue size, weekend and country** don't predict *mean* price changes once the countdown is controlled for. But US shows and shows with large supply relative to the room see big rises less often (Table 5).
7. **Seats.**
   - Location within the venue matters for price *levels*. The GA premium is large, and the front-row premium is clear statistically, but on too few artists.
   - Testing the owner's "real estate" view properly needs section- and row-level asks over time (Q-009).

## 9. Limitations

1. **One season.** About 90% of the rows date from September to November 2026; every effect reflects that market. The prior-run signals (S02, S18, dS02, dS03, dS06) can only be confirmed on the holdout or in the forward test.
2. **Mostly backfilled data.** 83% of 1-day, 90% of 1-week and 100% of 2-week rows are from backfilled collection. Backfill covers every row up to 2026-11-17 and live collection every row from 2026-11-18, so collection mode is confounded with time. Live-only estimates exist only at 1 day, on 11 days of origins (Table 8). The Stage 7 split by collection mode will stay confounded with time; a dummy for price changes that cross 2026-11-18 would show any jump at the switch. Backfilled rows were also collected late: the median daily-series row was fetched 19 days after its date (WP-3 Part A, A4; D-051). So "point in time" here means on observation dates.
3. **Asks, not trades.** The target is the median ask, which moves with the listing mix (composition effect). The cheapest-ask results (Table 8) show that the two prices can move in opposite directions. Which price matters for the business is Q-011.
4. **Few effective time clusters.** The window has up to 56 origin weeks per test (8 to 10 for Google Trends), but 90% of the rows sit in 6 to 18 of them. The headline uses the nominal count; the knife-edge flags use the stricter one.
5. **Seat tests** use near-show completed sales (median about 15 days out, WP-1), and few artists.
6. **Same-day overlap and look-ahead in event facts.** S20 and S26 use sales dated on day t, which can overlap the 1-day target window (D-034 item 12). S23 counts every event in the snapshot, including ones announced later. Event dates come from the snapshot: 69 priced events in the sample had a "rescheduled" or "postponed" status at some point (status history only from 2026-11-12). For those, days to show at earlier origins may use a date that wasn't known then.
7. **The materiality bar for seat premia** (1 point) was set in the plan without a prior decision; Loick may change it.
8. **Break-even models** use 7.5% at every horizon, slightly above the 7.3% that applies to an immediate resale.

## 10. Conclusion

**By the pre-registered rule:**
- seven signals pass: S19, S18, S02, dS06, dS03, dS02 and S14;
- S20 is rejected (it passed at 2 weeks only before the look-ahead fix, D-049);
- S15 is "can't tell";
- everything else is rejected.

**My recommendations for G3, applying the D-038 flags:**
1. **S19** (the cheapest-to-median gap, forecast): pass. Robust everywhere, including the stricter df. Carry both readings: median down, cheapest ask up.
2. **S02** (Spotify listener growth, forecast): pass, provisional (prior-run). It survives the stricter df.
3. **dS06** (listing change, driver): pass as a driver, possibly partly mechanical, provisional (prior-run).
4. **S18** (last week's move, forecast): pass, provisional and knife-edge. It's the basis for the autoregressive variants of Stage 4 (D-039), so the Stage 6 test will decide it.
5. **dS03** (follower change, driver): pass, provisional and knife-edge.
6. **S14** (GA): passes the registered test; mechanism unresolved (location near the stage and the registered mechanism can't be separated). Put to Loick as a question.
7. **S20** (sales volume): rejected after the look-ahead fix (D-049); Loick confirmed (D-050).
8. **dS02** (Spotify change, driver): drop, under the drop rule fixed in advance.

**Next steps, ranked:**
1. Loick's G3 sign-off.
2. The target question for the daily ranking (Q-011).
3. Stage 4 features for the survivors, including the S18 autoregressive variants.
4. The time-based confirmation of the prior-run signals on HO-001 at Stage 6, with the autoregressive benchmark (D-039).
5. Seat-level data (Q-009).

## References

- Benjamini, Y. and Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society, Series B*, 57(1), 289-300.
- Cameron, A. C., Gelbach, J. B. and Miller, D. L. (2011). Robust inference with multiway clustering. *Journal of Business and Economic Statistics*, 29(2), 238-249.
- Courty, P. (2003). Some economics of ticket resale. *Journal of Economic Perspectives*, 17(2), 85-97.
- Driscoll, J. C. and Kraay, A. C. (1998). Consistent covariance matrix estimation with spatially dependent panel data. *Review of Economics and Statistics*, 80(4), 549-560.
- Grossman, S. J. and Miller, M. H. (1988). Liquidity and market structure. *Journal of Finance*, 43(3), 617-633.
- Harvey, C. R., Liu, Y. and Zhu, H. (2016). ... and the cross-section of expected returns. *Review of Financial Studies*, 29(1), 5-68.
- Jegadeesh, N. (1990). Evidence of predictable behavior of security returns. *Journal of Finance*, 45(3), 881-898.
- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *Quarterly Journal of Economics*, 105(1), 1-28.
- Leslie, P. and Sorensen, A. (2014). Resale and rent-seeking: an application to ticket markets. *Review of Economic Studies*, 81(1), 266-300.
- Petersen, M. A. (2009). Estimating standard errors in finance panel data sets: comparing approaches. *Review of Financial Studies*, 22(1), 435-480.
- Rosen, S. (1974). Hedonic prices and implicit markets: product differentiation in pure competition. *Journal of Political Economy*, 82(1), 34-55.
- Sweeting, A. (2012). Dynamic pricing behavior in perishable goods markets: evidence from secondary markets for Major League Baseball tickets. *Journal of Political Economy*, 120(6), 1133-1172.

Page ranges are cited from memory and not verified against the journals.

## Appendix A. Decisions and trials
- **Decisions:**
  - D-029 (horizons), D-031 (materiality), D-032 (G0);
  - D-033 to D-036 (Stage 2 and the G2 base measures);
  - D-037 (Stage 3 choices and departures), D-038 (revision plan after referee v0.1), D-039 (autoregressive terms and the daily ranking), D-040 (after referee v0.2), D-041 to D-044 (G3), D-045 (segmentation results, DataIQ).
- **Trials (`research/TRIALS.md`):**
  - E-247 to E-481: the first run, superseded; its outputs were overwritten.
  - E-482 to E-810: the current run, 329 statistics (E-803 to E-810 are the D-040 checks).
  - E-811 to E-942: the segmentation addendum (`segmentation.py`, `segmentation_facts.json`).

## Appendix B. Reproducibility
- **Shared code:** `src/panel.py`, `src/targets.py`, `src/signals.py`, `src/seats.py`, `src/inference.py`.
- **Unit tests:** `tests/`, 15 tests: leakage checks; SE checks against statsmodels (one-way and two-way) and linearmodels (Driscoll-Kraay); a guard that BH refuses missing p-values.
- **Determinism:** two consecutive runs give byte-identical `tests_facts.json` and `test_table.csv`.
- **Stage 2 unchanged by the code moves:** after them, `explore.py` gives a byte-identical `explore_facts.json`, SHA-256 `1d953ccbd739f52b842807e009cdad38782d2d19a2214b960248f4a4910b7a7d`.
