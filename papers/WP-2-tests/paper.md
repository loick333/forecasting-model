# WP-2: Which signals move resale ticket prices? Pre-registered hypothesis tests

**Bas-Canada Research Unit, Working Paper 2** · Version 0.1 (draft) · 2026-12-04
**Principal investigator:** Loick · **Prepared by:** lead researcher (Claude Code) · **Referee report:** to come (`referee-v0.1.md`)
**Data:** snapshot 2026-11-29 (manifest `docs/snapshots/2026-11-29.md`) · **Plan:** `research/004-hypothesis-tests/PLAN.md`, committed before any result (`01f6168`) · **Rerun:** `.venv\Scripts\python research\004-hypothesis-tests\hypothesis_tests.py 2026-11-29` (about 3 minutes)
**Numbers:** every number below comes from `research/004-hypothesis-tests/outputs/2026-11-29/tests_facts.json` and `test_table.csv`.

---

## Memo to the PI (Stage 3)

**To:** Loick · **From:** lead researcher · **Re:** the formal tests. One signal is solid, four more pass with caveats, most of the audience signals fail

**Bottom line.**
- The **gap between the cheapest and the median ask** passes every test I threw at it. When the gap is wide, the median ask falls over the next 1 to 14 days.
- **Last week's price move** (it reverses) and **Spotify listener growth** (it pushes prices up) also pass. But the earlier run had already seen both, so only data after November 29 can confirm them.
- Most other signals fail, including Wikipedia views, Google searches, follower growth, venue size, weekend shows and competing shows in the same city.

**What I found, in order of importance**

1. **The cheapest-to-median gap (S19) is the strongest forecast signal.**
   - **Size:** a gap one standard deviation wider than usual comes before a median ask about **2.1 points lower** over the next week (0.5 points over a day, 3.5 over two weeks).
   - **Robustness:** it holds:
     - on the half of the artists I never looked at (−2.0 points);
     - within each artist (−2.6);
     - without trimming extreme values (−2.5);
     - measured a day earlier (−1.7).
   - **The likely reason:** listings far above the cheapest one don't sell, and their sellers cut or withdraw them, which pulls the median down.
2. **Last week's price move (S18) reverses**, but only partly.
   - **Size:** a show whose median rose one standard deviation more than usual last week tends to give back about **0.7 points** the next week.
   - **Robustness:** it passes after the correction for multiple testing, at 1 and 2 weeks, but not at 1 day. It's clearer within each artist (−1.3 points) and on the unseen half (−0.8).
   - **Caveat:** the earlier run had already found it, so the unseen half can't confirm it (programme, section 3). Only time can.
3. **Spotify listener growth (S02) pushes prices up, modestly.**
   - **Size:** about **+0.5 points** over a week per standard deviation of growth, and +1.3 over two weeks.
   - **Robustness:** on the unseen half alone, +0.4 points at 1 week (t 2.3). With each artist counted once, +0.7, but less clear (t 1.8).
   - **The catch:**
     - it raises the *average* change but not the chance of clearing the 7.5% break-even;
     - it's also a signal the earlier run had seen.
4. **When the number of listings rises, the median falls in the same week (dS06).** A "driver", not a forecast: about **−2.8 points** per standard deviation over a week. It holds everywhere, but it may be partly mechanical (new listings change the median just by being there), and it's not tradable.
5. **Seats:**
   - **GA tickets sell about 43% above the day's typical sale.** But 75% of those GA sales are floor or pit standing near the stage. So this is mostly a premium for being close to the stage, not the "GA trades more easily" idea we registered. For GA that isn't on the floor, the premium is about 11%, but on only 23 artists, too few to conclude.
   - **The front-row premium** (+7% within the same section) is clear statistically, but it rests on 27 artists. That's under the 30 we set in advance, so the verdict is "can't tell".
6. **Two signals pass only with a warning:**
   - **Follower growth in the same window (dS03)** passes at 1 week. It's a little weaker on the unseen half (t 1.7).
   - **Spotify growth in the same window (dS02)** passes the headline test but **disappears** on the unseen half and with each artist counted once. I recommend not carrying it forward.
7. **Completed-sales volume (S20)** passes only at 2 weeks, and not without trimming extreme values. Weak.
8. **Fails:**
   - **Follower growth, Wikipedia views and Google Trends.** These are three of your friend's audience ideas, and none of them predicts prices here.
   - **Venue size, weekend shows, US vs Canada, listings relative to venue size, and competing shows in the same city.**
   - **The data-found "time to sell" signal (S26)**, tested on the unseen half only.
   - **Last week's listing change (S06)** is significant at 1 day, but at 0.2 points it's below our 0.25-point bar.

**How much to trust this.**
- **The tests:** 55 were run at once. After the correction for multiple testing, 17 are significant, and at most about 2 of those 17 should be false alarms.
- **The data:** about 90% of the rows date from September to November 2026, so "the market of autumn 2026" is what we've measured.

**Decisions I need from you (G3), one at a time after the referee:**
1. Which signals pass G3.
2. Whether to drop dS02 (my recommendation: yes).
3. How to read the GA result.
4. The bar for seat premia: I used 1%; you may want higher.

**What happens next.** Stage 4 (features) only on the signals you pass. The prior-run signals stay provisional until the holdout.

---

## How to read this paper (primer)

The market terms (marketplaces, listings, asks, the median ask, the two Ticker products) are explained in WP-1's primer. Here are the terms this paper adds.

- **Regression:** a formula that explains each price change by the signal plus a few controls. The **coefficient** on the signal says how much the change moves when the signal moves.
- **Points:** percentage points of price change. "−2 points" means the median ask ends about 2% lower than it otherwise would.
- **Per standard deviation:** we rescale each signal so that "one standard deviation" (a typical difference between shows) is the unit. That way effects are comparable across signals.
- **Controls:** things we hold fixed so they don't masquerade as the signal: days to show, venue size and calendar month.
- **t-ratio:** the effect divided by its uncertainty. Above 2 in absolute value is roughly "unlikely to be luck".
- **Clustering (standard errors):** shows of the same artist, and shows in the same week, move together. Treating them as independent would overstate certainty. We compute the uncertainty three ways and keep the most cautious.
- **Multiple testing and BH:** run 55 tests and a few will look significant by luck. The Benjamini-Hochberg (BH) correction raises the bar so that, among the results we call significant, at most 10% are expected to be false alarms. The "adjusted p" in brackets is the corrected value; at most 0.10 passes.
- **Material:** big enough to matter. Our bar (set by Loick at G0) is 0.25 points per standard deviation, or 1 point more probability of clearing break-even.
- **Break-even:** after the 6.8% seller fee, a resale must rise about 7.5% to make money.
- **X and K:** the artists were split at random. We explored on X (Stage 2). K, "the unseen half", wasn't looked at. Signals written down before any data arrived are tested on both halves (X+K); signals found in the data only on K.
- **Forecast vs driver:** a forecast signal is known *before* the price change; a driver moves *at the same time* (it explains, but you can't trade on it).
- **Within artist:** comparing an artist's shows with each other, which removes everything the shows have in common.
- **Winsorizing (trimming):** capping the most extreme 1% of values at each end, so that a handful of wild price moves can't drive the result.

---

## Non-technical summary (for the team)

- **The question.** Which of the signals we registered in advance actually move with, or ahead of, changes in resale prices?
- **The answer.**
  - One market signal is solid: when a show's typical asking price sits far above its cheapest ticket, the typical price tends to fall over the following days and weeks.
  - Two more pass but need confirming on new data: recent price rises partly reverse, and growing Spotify audiences push prices up a little.
  - Most audience and calendar signals don't matter once the show's countdown is accounted for.
- **For buying and selling.**
  - Avoid buying into shows where the typical ask is stretched far above the cheapest ticket.
  - Don't chase shows whose price just jumped.
  - None of these effects alone is close to the 7.5% needed to break even on a quick resale: the largest is about 2% per week for a typical difference.
- **How sure.** The main signal survives every check, including the half of the artists we never looked at. The others are thinner or were seen before. The data is mostly autumn 2026.
- **Next.** Loick decides which signals pass (G3). The survivors become model inputs (Stage 4), and the models are then tested on data after November 29.

---

## Abstract

We test 20 pre-registered signals of changes in the Vivid Seats median resale ask (before fees), at horizons of 1, 7 and 14 days, on 244 artists and 1,952 events (snapshot of 2026-11-29). Each test is a panel regression with lifecycle, venue-tier and month controls. The headline standard error is the largest of three: artist-clustered, artist-and-week two-way clustered, and Driscoll-Kraay. Benjamini-Hochberg is applied at q = 0.10 over 55 tests. Seventeen tests are significant. The log ratio of the median to the cheapest ask predicts a lower median: −2.06 points per standard deviation at 1 week (t −6.6). This holds on the confirmation half, within artist, untrimmed and lagged one day. Short-term reversal (−0.66 points, t −2.3) and Spotify listener growth (+0.53, t 3.4) pass, but they are prior-run signals, so they await time-based confirmation. Listing growth is a strong contemporaneous driver, possibly partly mechanical. Most attention, audience-breadth and calendar signals fail. About 90% of observations date from September to November 2026.

## 1. Introduction

WP-1 described the data and explored candidate signals on the exploration half of the artists (X). Stage 2 produced no verdicts. This paper is the verdict stage: each signal in the register's Stage 3 list (G2; D-033, D-034, D-036) gets one pre-committed test, in its simplest pre-registered form. The full set of tests and the decision rules were committed before any Stage 3 result was computed (`PLAN.md`, commit `01f6168`).

The paper answers the first part of the problem statement: which signals are *statistically relevant*, in the programme's sense of significant after accounting for how many were tried, material against the break-even hurdle, and, where the data allow, replicated (`RESEARCH_PROGRAMME.md`, section 1).

The main result is that market-microstructure signals, built from the shape of the ask distribution and its recent movement, dominate. Audience and attention signals mostly fail. The one exception is Spotify listener growth, which the earlier run had already seen.

## 2. Related literature

- **Resale markets.** Resale ticket markets are studied as markets for a perishable good with dispersed sellers. Courty (2003) reviews the economics of resale. Leslie and Sorensen (2014) estimate the welfare effects of resale in concert markets. Sweeting (2012) shows that sellers on a secondary market cut prices as the event approaches, consistent with dynamic pricing of a perishable good. That last result is the reason the lifecycle is a control in every test here.
- **Hedonic pricing.** Rosen (1974) is the source of the "seats are priced like houses" view behind S14 and S15.
- **Short-horizon reversal** in asset prices (Jegadeesh 1990; Lehmann 1990) is the analogue of S18. One standard reading is temporary price pressure from liquidity demand (Grossman and Miller 1988).
- **Inference.** Clustered standard errors follow Petersen (2009) and Cameron, Gelbach and Miller (2011); Driscoll and Kraay (1998) handle cross-sectional dependence within dates.
- **Multiple testing.** Benjamini and Hochberg (1995) for the pre-registered family; Harvey, Liu and Zhu (2016) for the |t| ≥ 3 bar on data-found signals.

## 3. Data

- **Source.** Ticker (findticker.com), a data vendor that watches the marketplaces. The price is the Vivid Seats (vividseats.com) median ask before fees, from the daily series or the intraday snapshot, never mixed within a price change (D-027). The panel and targets are built by `src/panel.py` and `src/targets.py`.
- **Sample.**
  - Priced events of the X+K artists, with add-on products excluded (D-028): 244 artists and 1,952 events.
    - X: 127 artists and 1,091 events.
    - K: 117 artists and 861 events.
  - Some artists in the split have no scoreable price change, which is why there are fewer than the 256 priced performers of WP-1.
- **Origins.** Every day for the 1-day horizon; Mondays for 1 and 2 weeks. Only origins with at least h days to the show.
  - Price changes: 91,849 at 1 day, 11,836 at 1 week and 9,303 at 2 weeks.
  - Origins run from 2025-10-27 to 2026-11-28.
- **Time profile.** The window is long but thin at the start: about 91% of 1-day rows and 89% of 1-week rows date from 1 September 2026 or later. About 83% of the 1-day rows come from backfilled rather than live collection.
- **Seat tests** use completed sales (Vivid Seats and StubHub, via Ticker), which sit near the show. They're restricted as in WP-1: event-days with at least 5 sales, section-days with at least 3 for S15.
- **The holdout** (after 2026-11-29) is not touched. The script asserts it.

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
| dS02, dS03, dS04 | Change in S02's, S03's, S04's series over the same window as the price change | as above | + | as above | driver | X+K |
| dS06 | Change in listings over the same window | Supply | − | theory, prior-run | driver | X+K |
| S14 | GA vs reserved, within the event-day (completed sales) | GA trades more easily | + | owner | level | X+K |
| S15 | Rows 1 to 5 vs the section-day median (completed sales) | Location premium | + | owner | level | X+K |
| S26 | Median hours from listing to sale, last 7 days | Fast sales mean demand above the ask | − | data-found | forecast | K |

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
3. Driscoll and Kraay (1998) over origin dates, with Bartlett weights and 1 lag (2 at h = 14, where Monday origins overlap).

Across the 55 family tests, the artist SE was the largest 18 times, the two-way 19 times and Driscoll-Kraay 18 times. p-values are two-sided, from a t distribution with G − 1 degrees of freedom, G being the smaller cluster count.

**Seat tests.**
- **S15:** the mean of log(price ÷ section-day median price) for rows 1 to 5, against zero.
- **S14:** log(price ÷ event-day median price) regressed on a GA dummy with event-day fixed effects, in event-days with both GA and reserved sales.
- **Errors:** clustered by artist and by event, the larger used.

**Multiple testing and verdicts.** BH at q = 0.10 over the 55 pre-specified tests: 14 forecast and 4 driver signals at 3 horizons, plus S14. S15 left the family under the coverage rule (D-037 item 2). A signal **passes** if, at 1 day or 1 week:
1. its BH-adjusted p is at most 0.10;
2. it has the expected sign;
3. it's material: at least 0.25 points per standard deviation, or at least 1 point of break-even probability (from a linear probability model of the indicator that the raw change exceeds log 1.075, with the same right-hand side), in the effect's direction.

A pass at 2 weeks only is labelled as such. For seat premia, the bar is 1 point, a default flagged for Loick at G3. The data-found S26 needs |t| ≥ 3 on K. **Coverage rule:** fewer than 30 artists or 4 origin weeks gives "can't tell".

**Robustness** (outside the family; each one is a logged trial):
1. K only;
2. untrimmed;
3. the fair check by signal level (D-036): artist × origin fixed effects for show-level signals, weights of one per artist and origin for artist-level ones;
4. S18 and S19 measured one day earlier;
5. dS06 against the change in the cheapest ask;
6. GA excluding floor and pit sections (added after the first run, D-037 item 3).

## 6. Results

Each cell shows the effect in points per standard deviation (or the group gap for dummies), then (t), then [BH-adjusted p]. The bar is at most 0.10 and an effect of at least 0.25 points. Data-found S26 shows the unadjusted p.

**Table 1. Forecast track, X+K (244 artists).**

| Signal | Code | 1 day | 1 week | 2 weeks | Verdict |
|---|---|---|---|---|---|
| Spotify listener growth | S02 | +0.08 (+2.5) [0.065] | +0.53 (+3.4) [0.009] | +1.25 (+3.0) [0.022] | passes; in development only, confirmation only in time |
| Follower growth index | S03 | -0.01 (-0.1) [0.984] | -0.03 (-0.1) [0.984] | +0.12 (+0.1) [0.984] | rejected |
| Wikipedia views, 1-week growth | S04_1w | +0.07 (+1.5) [0.295] | -0.15 (-0.9) [0.571] | -0.30 (-1.4) [0.304] | rejected |
| Wikipedia views, 4-week growth | S04_4w | -0.01 (-0.2) [0.984] | -0.20 (-0.9) [0.588] | -0.26 (-0.6) [0.732] | rejected |
| Google Trends change | S05 | +0.00 (+0.0) [0.991] | +0.41 (+1.5) [0.327] | +0.65 (+1.1) [0.539] | rejected |
| Listing-count change (past week) | S06 | -0.20 (-5.0) [<0.001] | -0.51 (-2.0) [0.154] | -0.67 (-1.9) [0.160] | rejected (significant at 1 day but below the bar) |
| Listings / venue capacity | S07 | +0.05 (+1.5) [0.282] | +0.29 (+1.0) [0.517] | +0.46 (+0.9) [0.571] | rejected |
| Small venue (vs large) | S09 | -0.30 (-1.9) [0.167] | +0.29 (+0.2) [0.984] | +0.54 (+0.2) [0.984] | rejected |
| Weekend show | S10 | -0.01 (-0.3) [0.970] | -0.08 (-0.3) [0.948] | -0.60 (-1.5) [0.295] | rejected |
| US show (vs Canada) | S13_us | -0.13 (-1.2) [0.402] | +0.12 (+0.1) [0.984] | -0.00 (-0.0) [0.999] | rejected |
| Last week's price move | S18 | -0.11 (-2.1) [0.118] | -0.66 (-2.3) [0.088] | -1.08 (-2.3) [0.088] | passes; in development only, confirmation only in time |
| Cheapest-to-median gap | S19 | -0.51 (-6.2) [<0.001] | -2.06 (-6.6) [<0.001] | -3.45 (-6.9) [<0.001] | passes |
| Completed-sales volume | S20 | -0.00 (-0.1) [0.984] | +0.24 (+0.7) [0.732] | +1.04 (+3.2) [0.013] | passes at 2 weeks only (secondary horizon) |
| Other shows, same city and month | S23 | +0.02 (+0.9) [0.573] | -0.07 (-0.4) [0.948] | -0.03 (-0.1) [0.984] | rejected |

**Table 2. Driver track (not tradable), X+K.**

| Signal | Code | 1 day | 1 week | 2 weeks | Verdict |
|---|---|---|---|---|---|
| Spotify listener change, same window | dS02 | +0.05 (+2.0) [0.154] | +0.37 (+2.9) [0.027] | +0.67 (+2.8) [0.032] | passes (fragile, see section 7) |
| Follower change, same window | dS03 | +0.02 (+0.6) [0.732] | +0.53 (+2.4) [0.083] | +0.88 (+1.9) [0.167] | passes |
| Wikipedia change, same window | dS04 | -0.02 (-0.6) [0.750] | +0.29 (+1.2) [0.439] | +0.40 (+1.6) [0.263] | rejected |
| Listing-count change, same window | dS06 | -0.86 (-8.2) [<0.001] | -2.76 (-5.8) [<0.001] | -3.38 (-3.8) [0.004] | passes; in development only, confirmation only in time |

**Table 3. Data-found signal, K only (|t| ≥ 3 needed; unadjusted p).**

| Signal | Code | 1 day | 1 week | 2 weeks | Verdict |
|---|---|---|---|---|---|
| Time to sell | S26 | +0.06 (+1.2) [0.262] | +0.07 (+0.2) [0.878] | -0.16 (-0.2) [0.876] | rejected (78 artists, 8 weeks at 1 day) |

**Table 4. Seat premia on completed sales (level track).**

| Test | Premium | t | Adjusted p | Sales | Artists | Events | Verdict |
|---|---|---|---|---|---|---|---|
| S14: GA vs reserved, same event-day | +43.4% | 3.23 | 0.014 | 5,093 | 38 | 94 | passes (but see section 7: mostly floor and pit) |
| S15: rows 1 to 5 vs the section-day median | +7.2% | 3.87 | not in family | 209 | 27 | 49 | can't tell (under 30 artists) |

The premia are log points × 100, a close approximation to percent at this size; +43.4 log points is about 54% in ratio terms.

**Reading the passing coefficients in plain English.**
- **S19:** a cheapest-to-median gap one standard deviation wider than usual comes before a median ask about 2.1% lower one week later, relative to otherwise similar shows at the same point in their countdown.
- **S18:** a show whose median rose one standard deviation more than usual over the past week ends the next week about 0.7% lower.
- **S02:** an artist whose Spotify listeners grew one standard deviation faster over four weeks (measured a week ago) sees their shows' median ask rise about 0.5% more over the next week.
- **dS06:** in a week when a show's listings grow one standard deviation more than usual, its median ask falls about 2.8% in that same week.
- **dS03:** in a week when an artist's follower counts grow one standard deviation more than usual, the median ask rises about 0.5% in that same week.

**Break-even.** Only 3.9% of 1-day changes, 12.3% of 1-week changes and 18.2% of 2-week changes clear the 7.5% break-even. The break-even probability models agree in sign with the headline for S19 and S18 at 1 week (−1.0 and −2.0 points of probability). They don't for S02: +0.53 points on the mean change, but −0.64 on the break-even probability (p 0.13). Spotify growth shifts the average, not the tail that pays.

**Summary of the family.** 17 of 55 tests are significant after BH (18 have an unadjusted p below 0.05). With q = 0.10, the expected number of false discoveries among the 17 is at most 1.7.

## 7. Robustness

Robustness cells show the effect (t) [unadjusted p].

**Table 5. Robustness for the signals that pass, and for S06.**

| Signal | h | Headline, X+K | K only | Fair check (within artist, or one weight per artist) | Untrimmed | Extra |
|---|---|---|---|---|---|---|
| S19 | 1 | -0.51 (-6.2) | -0.63 (-5.7) [<0.001] | -0.59 (-8.7) [<0.001] | -0.82 (-4.0) [<0.001] | a day earlier: -0.29 (-6.0) [<0.001] |
| S19 | 7 | -2.06 (-6.6) | -2.02 (-6.8) [<0.001] | -2.56 (-8.2) [<0.001] | -2.47 (-4.4) [<0.001] | a day earlier: -1.67 (-7.0) [<0.001] |
| S19 | 14 | -3.45 (-6.9) | -3.53 (-5.3) [<0.001] | -4.23 (-8.3) [<0.001] | -3.58 (-4.9) [<0.001] | a day earlier: -3.10 (-7.1) [<0.001] |
| S18 | 1 | -0.11 (-2.1) | -0.16 (-2.5) [0.017] | -0.26 (-5.2) [<0.001] | -0.33 (-3.6) [<0.001] | a day earlier: -0.09 (-2.3) [0.027] |
| S18 | 7 | -0.66 (-2.3) | -0.84 (-2.3) [0.026] | -1.26 (-4.8) [<0.001] | -1.04 (-2.8) [0.007] | a day earlier: -0.53 (-2.3) [0.029] |
| S18 | 14 | -1.08 (-2.3) | -1.14 (-2.5) [0.016] | -1.98 (-5.6) [<0.001] | -1.51 (-2.8) [0.007] | a day earlier: -0.78 (-2.3) [0.029] |
| S02 | 1 | +0.08 (+2.5) | +0.09 (+2.0) [0.049] | +0.08 (+0.9) [0.362] | +0.10 (+1.9) [0.070] | |
| S02 | 7 | +0.53 (+3.4) | +0.44 (+2.3) [0.026] | +0.69 (+1.8) [0.075] | +0.54 (+3.0) [0.005] | |
| S02 | 14 | +1.25 (+3.0) | +0.69 (+1.0) [0.341] | +0.88 (+1.3) [0.208] | +1.14 (+2.5) [0.017] | |
| S20 | 1 | -0.00 (-0.1) | +0.04 (+0.7) [0.507] | -0.04 (-0.7) [0.497] | +0.10 (+1.0) [0.329] | |
| S20 | 7 | +0.24 (+0.7) | +0.88 (+1.7) [0.101] | +0.43 (+1.3) [0.206] | -0.09 (-0.3) [0.767] | |
| S20 | 14 | +1.04 (+3.2) | +1.54 (+4.7) [<0.001] | +1.19 (+2.9) [0.006] | +0.48 (+0.9) [0.351] | |
| dS06 | 1 | -0.86 (-8.2) | -0.87 (-6.1) [<0.001] | -0.69 (-7.5) [<0.001] | -1.40 (-4.1) [<0.001] | on the cheapest ask: -1.23 (-21.7) [<0.001] |
| dS06 | 7 | -2.76 (-5.8) | -1.87 (-4.4) [<0.001] | -1.69 (-5.2) [<0.001] | -4.83 (-6.8) [<0.001] | on the cheapest ask: -3.26 (-11.6) [<0.001] |
| dS06 | 14 | -3.38 (-3.8) | -2.06 (-2.4) [0.023] | -2.08 (-3.3) [0.002] | -4.68 (-3.9) [<0.001] | on the cheapest ask: -4.78 (-12.1) [<0.001] |
| dS03 | 1 | +0.02 (+0.6) | +0.04 (+0.7) [0.504] | +0.03 (+0.6) [0.548] | +0.11 (+1.4) [0.156] | |
| dS03 | 7 | +0.53 (+2.4) | +0.40 (+1.7) [0.102] | +0.55 (+2.6) [0.013] | +0.45 (+1.7) [0.101] | |
| dS03 | 14 | +0.88 (+1.9) | +1.06 (+1.9) [0.068] | +1.09 (+2.7) [0.010] | +0.98 (+1.9) [0.058] | |
| dS02 | 1 | +0.05 (+2.0) | -0.03 (-0.4) [0.708] | +0.05 (+0.9) [0.351] | +0.03 (+0.9) [0.390] | |
| dS02 | 7 | +0.37 (+2.9) | +0.04 (+0.2) [0.809] | -0.06 (-0.2) [0.832] | +0.32 (+2.4) [0.020] | |
| dS02 | 14 | +0.67 (+2.8) | -0.00 (-0.0) [0.996] | +0.03 (+0.1) [0.953] | +0.62 (+2.5) [0.018] | |
| S06 | 1 | -0.20 (-5.0) | -0.18 (-4.6) [<0.001] | -0.12 (-3.2) [0.003] | -0.30 (-3.8) [<0.001] | |
| S06 | 7 | -0.51 (-2.0) | -0.81 (-2.3) [0.027] | -0.41 (-1.2) [0.229] | -0.43 (-0.8) [0.412] | |
| S06 | 14 | -0.67 (-1.9) | -1.08 (-2.2) [0.033] | -0.58 (-1.3) [0.197] | -0.63 (-1.0) [0.300] | |

**Signal by signal:**
- **S19** survives every variant, with similar size on X+K and on K. Measured a day earlier it is smaller but still clear (t −6 to −7), so sharing the day-t median with the target isn't what drives it.
- **S18** is clearer within artist than pooled (t −4.8 vs −2.3 at 1 week). That fits WP-1's finding that it measures show-to-show differences within an artist.
- **S02** holds on K at 1 week (t 2.3) but not at 2 weeks (t 1.0), and it weakens with one weight per artist (t 1.8 at 1 week). Moderate evidence.
- **S20** at 2 weeks depends on trimming: untrimmed, +0.48 (t 0.9). Fragile.
- **dS06** holds everywhere. It's at least as strong on the cheapest ask (−3.26 at 1 week). If the effect were only the median being mechanically pulled by the listing mix, there would be no particular reason for the cheapest ask to move as much. So this is weak evidence against a purely mechanical reading, not proof (WP-1, D-034 item 4).
- **dS03** is consistent in sign everywhere. It's significant within the fair check at 1 and 2 weeks, and borderline on K (t 1.7).
- **dS02** **fails both checks**: zero on K (+0.04, t 0.2) and zero with one weight per artist (−0.06, t −0.2). The headline result seems to come from a few artists with many shows in X. I recommend treating it as not robust.
- **S06** (the forecast version) is consistently significant at 1 day but below the materiality bar (0.20 points), and not robust at 1 or 2 weeks.

**GA (S14).**
- **What "GA" covers:** 74.7% of the GA sales in the test are floor or pit sections (70.7% on K).
- **Excluding them:** the non-floor GA premium is +10.5 points (t 0.7), on 23 artists and 33 events, so "can't tell" under the coverage rule.
- **On K alone:** +58.9 points (t 5.0), on only 19 artists.
- **Reading:** the S14 headline mostly measures a location premium for standing near the stage, not the registered liquidity mechanism. The registered sign is right, but the mechanism isn't the one we wrote down.

**S15** on K alone: +5.7 points (t 4.0), 13 artists.

## 8. Discussion

What the results say about why prices move:

1. **The shape of the ask distribution carries information (S19).**
   - **The mechanism:** a median far above the cheapest ask means many listings priced well above what has to clear. In a market for a perishable good, those listings are cut or withdrawn as the show approaches (Sweeting 2012). Either way, the median falls.
   - **Why this reading fits:** the effect grows with the horizon (−0.5, −2.1, −3.5 points), as cumulative repricing would.
   - **Limits:** this is the clearest "reason" in the data, but it's a market-internal reason. It says *how* prices adjust, not *why* demand is high or low.
2. **Short-term moves partly reverse (S18).** This is consistent with temporary pressure, e.g. a burst of listings or a few repriced listings moving the median, which then normalizes. It's the ticket analogue of short-horizon reversal in stocks (Jegadeesh 1990; Lehmann 1990). It's also consistent with the composition effect described in WP-1: a median moved by the listing mix tends to move back.
3. **Supply moves prices at the same time (dS06).** More listings, lower median, in the same week. That's the textbook supply effect, but it can't be traded, and it's still possibly partly mechanical.
4. **Audience size matters a little, attention doesn't.**
   - **The result:** Spotify listener growth (S02) is the only audience signal that predicts. Follower growth (dS03) moves with prices in the same window but doesn't predict them (S03 fails).
   - **The reading:** prices respond to fan-base growth as it happens, and the market prices it in without much delay.
   - **The attention measures** (Wikipedia, Google Trends) don't move prices at all here.
5. **Venue size, weekend and country don't matter** for price *changes* once the countdown is controlled for. They may matter for price *levels*, which this paper doesn't test.
6. **Seats.**
   - **Location within the venue clearly matters:** the floor and pit premium in S14 is large. The front-row premium (S15) is consistent with your friend's "real estate" view, but it rests on too few artists to pass.
   - **The data needed** to test seat quality properly is section- and row-level asks over time (Q-009).

## 9. Limitations

1. **One season.** About 90% of the rows date from September to November 2026. The month control and every effect reflect that market. The prior-run signals (S02, S18, dS06) can only be confirmed on the holdout or in the forward test.
2. **Mostly backfilled data.** About 83% of 1-day rows are from backfilled collection. A split by collection mode wasn't pre-specified. It should be a Stage 7 robustness check.
3. **Asks, not trades.** The target is the median ask, which moves with the listing mix (composition effect).
4. **Few time clusters with data.** The window has 49 to 56 origin weeks, but most rows sit in about 13 of them. Two-way and Driscoll-Kraay errors rely on time clusters, which is why the largest SE is used.
5. **Seat tests** use near-show completed sales (median about 15 days out, WP-1), and few artists.
6. **Same-day overlap.** S20 and S26 use sales dated on day t, which can overlap the 1-day target window (D-034 item 12). S23 counts every event in the snapshot, including ones announced after the origin.
7. **The materiality bar for seat premia** (1 point) was set in the plan without a prior decision, and Loick may change it.

## 10. Conclusion

**Five signals pass the pre-registered bar, plus one at 2 weeks only:**
1. **S19:** the cheapest-to-median gap (forecast, robust);
2. **S18:** last week's price move (forecast, prior-run, provisional);
3. **S02:** Spotify listener growth (forecast, prior-run, provisional, moderate);
4. **dS06:** the listing change (driver, prior-run, possibly partly mechanical);
5. **dS03:** follower growth (driver, moderate);
6. **S20:** sales volume, at 2 weeks only (fragile).

**Two pass the headline test with a warning:**
- **dS02** fails replication. I recommend dropping it.
- **S14** passes but measures a floor premium, not the registered mechanism.

**Fail or can't tell:** everything else.

**Next steps, ranked:**
1. Loick's G3 sign-off.
2. Stage 4 features for the survivors only.
3. The time-based confirmation of S02, S18 and dS06 on HO-001 at Stage 6.
4. Seat-level data (Q-009), to test seat quality properly.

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

## Appendix A. Decisions and trials
- Decisions: D-029 (horizons), D-031 (materiality), D-032 (G0), D-033 to D-036 (Stage 2 and the G2 base measures), D-037 (Stage 3 choices and departures).
- Trials: E-247 to E-483 (`research/TRIALS.md`). The first run (E-247 to E-481) is superseded and stays counted.

## Appendix B. Reproducibility
- Shared code: `src/panel.py`, `src/targets.py`, `src/signals.py`, `src/seats.py`, `src/inference.py`. Unit tests: `tests/` (13 tests, including leakage and SE checks against statsmodels).
- The stage script is deterministic: two consecutive runs give byte-identical `tests_facts.json` and `test_table.csv`.
