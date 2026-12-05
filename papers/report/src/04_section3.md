---

# Section 3. Hypothesis tests (Stage 3)

**Abstract.** Each registered signal gets one pre-committed test on both halves of the artists (244 artists, 1,952 shows):
- **the regression:** a panel regression of the price change on the signal, controlling for days to show, venue size and calendar month;
- **the uncertainty:** the most cautious of three standard errors;
- **the correction:** Benjamini-Hochberg across 55 tests at q = 0.10.

Sixteen tests are significant.
- **The robust result:** the cheapest-to-median gap (S19). A gap one standard deviation wider than usual comes before a median ask 2.1 points lower one week later. It holds on the confirmation half, within artist, untrimmed, with date fixed effects and under a stricter count of independent weeks. The cheapest ask also tends to be about 1 point *higher* (so the gap would close from both ends), but that half is weaker (t of 2 to 3) and is an uncorrected robustness result, outside the 55-test family.
- **Pass but provisional** (the earlier run had seen them):
  - Spotify listener growth (+0.5 points a week);
  - last week's price move (−0.7, borderline);
  - listing growth in the same week (a driver, −2.8);
  - follower growth in the same week (a driver, borderline).
- **Seats:** the GA premium passes, with its mechanism unresolved.
- **Rejected:** completed-sales volume (after a correction found in Stage 4), and most attention, calendar and venue signals.
- **Segmentation:** by genre and by artist size, no Simpson's paradox is flagged: adding genre effects changes no estimate's sign. Some subgroups do show opposite-sign estimates (Section 3.D), so the pattern isn't uniform.

## 3.A Design

The plan (`research/004-hypothesis-tests/PLAN.md`) was committed before any Stage 3 result. Later additions were each committed before their own results (D-038, D-040).

**The regression.** For a signal s, a show e, a forecast origin t and a horizon h ∈ {1, 7, 14} days:

$$\Delta \log P_{e,t+h} = \alpha_{d(e,t)} + \gamma_{\text{tier}(e)} + \delta_{m(t)} + \beta\, z_{e,t} + \varepsilon_{e,t+h}$$

- **ΔlogP** is the same-source log change of the Vivid median ask.
- **α** are days-to-show bucket effects: 0 to 3, 4 to 7, 8 to 14, 15 to 30, 31 to 60, 61 to 90, 91 to 180, and 181 days or more.
- **γ** are venue-tier effects, and **δ** calendar-month effects of the origin.
- **z** is the signal, winsorized and standardized, so **100β is the effect in points per standard deviation**. The price change is winsorized too.
- **Dummy signals** (weekend, US) enter as 0 or 1, so 100β is the gap between the groups.
- **On the driver track,** z is the signal's change over the same window [t, t+h].

**Standard errors.** Three are computed and the largest is used:
1. clustered by artist;
2. two-way clustered by artist and week (Cameron, Gelbach and Miller 2011);
3. Driscoll and Kraay (1998) over dates.

Each was checked against a reference library (`tests/test_inference.py`). p-values are two-sided, from a t distribution with G − 1 degrees of freedom, G being the smaller number of clusters.

**Seat tests (completed sales, near the show):**
- **S14:** a sale's price against its show-day median, regressed on a GA dummy with show-day fixed effects;
- **S15:** the mean premium of rows 1 to 5 over their section-day median.

**Multiple testing and the verdict.**
- **The correction:** Benjamini-Hochberg at q = 0.10 over the 55 pre-specified tests (14 forecast and 4 driver measures at 3 horizons, plus S14).
- **A signal passes if,** at 1 day or 1 week:
  1. its adjusted p is at most 0.10;
  2. it has the expected sign;
  3. it is material: at least 0.25 points per standard deviation, or at least 1 point of probability of clearing break-even.
- **Data-found signals** need |t| ≥ 3 on K.
- **Coverage:** fewer than 30 artists or 4 weeks of data gives "can't tell".

**Rules fixed before the revised results** (D-038):
- **Knife-edge flag:** the adjusted p recomputed with degrees of freedom equal to the number of weeks that hold 90% of the rows. The data spans up to 56 weeks, but most rows sit in 6 to 18 of them.
- **Drop rule:** a passing signal is recommended for dropping if, on K alone, within artist or untrimmed, its estimate has the opposite sign or is under a third of the headline.

## 3.B Results

Each cell shows the effect in points per standard deviation (or the group gap for dummies), then (t), then [the adjusted p].

**Table 3.1. Forecast track, both halves (244 artists).**

{{TABLE papers/WP-2-tests/paper.md | **Table 1.}}

**Table 3.2. Driver track (not tradable).**

{{TABLE papers/WP-2-tests/paper.md | **Table 2.}}

**Table 3.3. Data-found signal, confirmation half only** (|t| ≥ 3 needed; unadjusted p).

{{TABLE papers/WP-2-tests/paper.md | **Table 3.}}

**Table 3.4. Seat premia on completed sales.** Log points × 100, with the ratio in brackets.

{{TABLE papers/WP-2-tests/paper.md | **Table 4.}}

{{FIGURE figures/stage3_effects_1w.png | Figure 4. Stage 3: one-week effect of each pre-registered signal, with unadjusted 95% intervals (they do not include the correction for testing 55 hypotheses). Dotted lines mark the 0.25-point materiality bar}}

**In plain English:**
- **S19:** a cheapest-to-median gap one standard deviation wider than usual comes before a median ask about 2.1% lower one week later, against similar shows at the same point in their countdown.
- **S18:** a show whose median rose one standard deviation more than usual last week ends the next week about 0.7% lower.
- **S02:** an artist whose Spotify listeners grew one standard deviation faster over four weeks (measured a week ago) sees their shows' median ask rise about 0.5% more over the next week.
- **dS06:** in a week when a show's listings grow one standard deviation more than usual, its median ask falls about 2.8% in that same week.

**Break-even.** On all rows, 3.5% of 1-day changes, 10.7% of 1-week changes and 14.8% of 2-week changes clear the 7.5% break-even. Table 3.5 shows how each signal shifts that probability. It is descriptive: the probability depends on how widely prices move as well as on their average.

**Table 3.5. Probability of clearing break-even:** points of probability per standard deviation, [unadjusted p].

{{TABLE papers/WP-2-tests/paper.md | **Table 5.}}

**Notable rows:**
- **Listings relative to venue size (S07) and US shows (S13)** see big rises markedly less often, though their mean effects are not significant.
- **Competing shows (S23)** go against their expected sign.

## 3.C Robustness

**Knife-edge and drop rule.** Table 3.6 applies the two rules fixed in advance to every passing signal and horizon.

{{TABLE papers/WP-2-tests/paper.md | **Table 6.}}

**Further checks.** Table 3.7 shows the passing signals and S06 on the confirmation half alone, within artist, untrimmed and measured a day earlier.

{{TABLE papers/WP-2-tests/paper.md | **Table 7.}}

**Checks added after the first referee round** (Table 3.8):
- the change in the cheapest ask as the target;
- origin-date effects instead of month effects;
- the exploration half alone;
- live collection only;
- the S19 shared-price checks.

{{TABLE papers/WP-2-tests/paper.md | **Table 8.}}

**What the robustness says, signal by signal:**
- **S19 (the gap)** survives every variant. Part of its headline is short-lived noise shared with the day-t price: measured a day earlier, with last week's move as a control, or with the target starting the next day, it shrinks to about −1.3 to −1.6 points (t of −6.5 or beyond). **Against the cheapest ask the sign flips:** +1.22 at one week (t 2.6), and +0.97 to +1.16 after the same shared-price checks. So a wide gap predicts the typical asking price falling and, with weaker evidence, the entry price rising. That half rests on t-ratios of 2 to 3 against 6 to 7 on the median side, is outside the corrected family, and at 2 weeks reaches p 0.079 when the gap is measured a day earlier. In the live-collection-only check (11 days) the median result is too thin to tell (p 0.165).
- **S18 (last week's move)** is knife-edge (adjusted p 0.146 under the stricter count), stronger on K than on X, and has no effect on the cheapest ask at 1 or 2 weeks. That reads more like temporary composition moves in the median than an overreaction a buyer could exploit.
- **S02 (Spotify growth)** survives the stricter count (adjusted p 0.035), origin-date effects, both halves at one week, and raises the cheapest ask too. It weakens at 2 weeks on K.
- **dS06 (listing growth, same week)** holds everywhere. It is at least as strong on the cheapest ask, the price most exposed to mechanics (new listings can undercut it), so supply and mechanics can't yet be told apart.
- **dS03 (follower growth, same week)** is knife-edge (0.160) but consistent in sign and size.
- **dS02 (Spotify change, same week)** is near zero on K and with one weight per artist, so the drop rule fires.
- **GA (S14):**
  - **What it measures:** 75% of the GA sales are floor or pit standing near the stage.
  - **Separating location from mechanism:** GA off the floor (+10.5, 23 artists) and floor GA against reserved floor seats (−2.5, 13 artists) are too thin to tell location apart from the registered "GA trades more easily" mechanism.

## 3.D Segmentation by genre and artist size

At G3 the principal investigator asked whether the relationships hold within genres, with Simpson's paradox in mind: a relationship can hold in pooled data and reverse inside every subgroup when groups differ in both signal and outcome.

**The groups,** set before any result (D-041):
- **genre,** from the artist's category, in 5 groups: Rock (with metal, alternative and folk) 67 artists, Country 34, Hip-Hop/R&B 43, Pop/Dance 41, Other 59;
- **artist size,** from Spotify listener terciles across the platform's whole tier table: small up to 2.0 million, medium up to 9.0 million, large; 113 artists have no listener count.

**Table 3.9. Segmentation:** points per standard deviation (t), robustness only.

{{TABLE papers/WP-2-tests/paper.md | **Table 9.}}

**What it shows:**
- **No Simpson's paradox.** Genre effects leave every estimate essentially unchanged; no flag is raised.
- **S19** has the same sign in every genre and size group. Its strength varies by genre (Pop/Dance −1.24, Hip-Hop/R&B −3.52 at one week; heterogeneity p 0.031).
- **S02** is clearest for medium (+1.29, t 2.6) and small (+0.74, t 2.0) artists, and weak for large ones (+0.29). That fits the idea that audience growth matters more for smaller audiences, but heterogeneity isn't significant (p 0.252).
- **S18** comes mostly from Hip-Hop/R&B and Rock.
- **Caution:** 24 heterogeneity tests were run, so about 1.2 would fall below 0.05 by chance; two did.

## 3.E Discussion: what the results say about why prices move

1. **The ask distribution corrects itself.** A median far above the cheapest ask means many listings priced well above what has to clear. The likely mechanism is that, as the show nears, those listings are cut or withdrawn (Sweeting 2012), while the cheapest tickets sell and the next-cheapest becomes the new floor. The effect grows with the horizon on both prices, which fits that story, but the data doesn't observe the cutting directly: that needs AQ's listing-level changes over a longer period. And it is internal to the market: it says how prices adjust, not why demand is high or low.
2. **Short-term moves in the median partly reverse,** but the result is borderline, much of it is the shared day-t price (it is not significant at one week when the target starts the next day: −0.37, t −1.4), and the cheapest ask doesn't reverse. That is more consistent with the composition effect than with an overreaction a buyer could use.
3. **Supply moves prices at the same time.** More listings, lower prices, in the same week; not tradable, and not yet separable from mechanics.
4. **Audience growth matters a little.** Lagged Spotify growth predicts both prices; the same-week follower change moves with them. The two patterns don't fit one simple story, and both are provisional.
5. **Attention, calendar and venue size** don't predict mean price changes once the countdown is controlled for, though US shows and shows with large supply relative to the room see big rises less often.
6. **Seat location matters for price levels.** The GA premium is large, and the front-row premium is clear but rests on too few artists. The owner's "real estate" view needs section- and row-level asks over time to be tested properly (Q-009).

## 3.F Gate G3

The principal investigator signed G3 on 2026-12-04, one decision at a time (D-041 to D-044, revised by D-050):
- **Passed:**
  - S19 (forecast);
  - S02 (forecast, provisional);
  - S18 (forecast, provisional, knife-edge);
  - dS06 (driver, provisional);
  - dS03 (driver, provisional, knife-edge);
  - S14 (seat level, mechanism open).
- **Rejected:**
  - dS02 (drop rule);
  - S20 (after the look-ahead correction of Section 4.D);
  - S03, S04 (both measures), S05, S06, S07, S09, S10, S13, S23, dS04;
  - the data-found S26.
- **Can't tell:** S15 (front rows; 27 artists, under the 30 required).
- **Seat-premium materiality bar:** 1%.

## 3.G Limitations

1. **One season.** About 90% of rows date from September to November 2026. The provisional signals can only be confirmed on the holdout or in the forward test.
2. **Mostly backfilled data:** 83% of 1-day, 90% of 1-week and 100% of 2-week rows. Collection mode is confounded with time, since live collection starts on 2026-11-18.
3. **Asks, not trades,** and the two asks (median, cheapest) can move in opposite directions. Which price matters for the business is an open question (Q-011).
4. **Few effective weeks,** hence the knife-edge flags.
5. **Seat tests** rest on near-show sales and few artists.
6. **Event facts are as of the snapshot:** 69 priced shows had a "rescheduled" or "postponed" status at some point.
