---

# Section 4. Features (Stage 4)

**Abstract.** The signals that passed G3 are turned into model inputs ("features"). Each one must meet four conditions:
- known at the forecast date;
- free of the countdown and of market-wide moves;
- not redundant with the others;
- traceable to a tested hypothesis.

**The catalogue:** 32 features (27 from passing signals, plus 5 from the rejected S20, kept for the record). A default set of 8 was fixed by rule before any result:
- for forecasting: the cheapest-to-median gap, Spotify listener growth, the 1-day and 7-day price moves, a longer-term reversal index, and Spotify growth × small venue;
- as drivers: listing growth and follower growth over the same window.

**Gate G4** is automated, and its look-ahead test failed on its first run: it caught a flaw in the completed-sales signal that had been there since Stage 2. After the fix, every feature passes at three cutoff dates, on observation dates. The largest overlap between default features (VIF) is 1.97, against a limit of 10.

## 4.A Methods

All transforms are in `src/features.py`, fixed in the plan (`research/005-features/PLAN.md`, committed before any result).

- **Normalize (N):** a z-score among shows at the same point of their countdown on the same day. The programme's wording said "within the calendar week", but for daily forecasts a weekly cell would use later days of the same week, which is look-ahead (D-047).
- **Neutralize (R):** at each date, regress the signal on days-to-show bucket and venue-tier dummies and keep the residual. The daily intercept removes the market-wide level, so the feature can't secretly encode the countdown or a market move.
- **The autoregressive set** (requested by the principal investigator, D-039), same source only:
  - the median's own log change over the last 1, 7 and 14 days;
  - the median against its own 28-day average.
- **Combine rule:** a pair of default features with a rank correlation of at least 0.7 is replaced by an equal-weight index. It fired once: the 14-day move and the 28-day level (0.84) became the "longer-term index" (D-048).
- **Interactions:**
  - Spotify growth × small venue, from the owner's venue-size hypothesis;
  - Spotify growth × small or medium artist, labelled data-informed because Stage 3's segmentation suggested it. It gets no credit as evidence.
- **Cross-sections:** features are computed for every show-day in the price panel, not only rows with a later price change, so that the comparison group on date t is known on date t.

## 4.B The default feature set

{{TABLE papers/WP-3-models/paper.md | ## A3. The default feature set}}

The full catalogue, with coverage at each horizon, is `research/005-features/outputs/2026-11-29/feature_catalogue.csv`.

## 4.C Gate G4

1. **Point in time (the truncation test).**
   - **How it works:** every feature is rebuilt from the raw tables cut off at 2026-10-15, 2026-11-10 and 2026-11-20. For every date before the cutoff, each feature must equal its full-data value.
   - **The result:** all forecast features match on 38,297, 70,791 and 85,242 show-days; all driver features match on rows whose window ended before the cutoff.
   - **The first run failed** (Section 4.D).
   - **What it doesn't prove:** the test works on the dates printed on the data. The archive before 2026-11-17 was backfilled: all of it was fetched on or after that day, a median of 19 days after its date (31 days for the Vivid rows used here). And 735 of 942 Vivid series rows dated 2026-11-18 to 2026-11-20 were fetched after 2026-11-20. So the test proves the code uses no later-dated row, not that every value was available in real time (D-051). A test on fetch times inside the live window is planned for Stage 7.
2. **Embargo.** A helper keeps a training row only if its outcome is known by the forecast date; it has a unit test and is applied for real in Stage 5.
3. **Redundancy (VIF ≤ 10).** On complete cases, with countdown and venue controls:

{{TABLE papers/WP-3-models/paper.md | | Horizon | Rows |}}

   For the drivers, the VIF is 1.00 and 1.01 (9,559 rows). Before the combine rule, the maximum was 7.29.
4. **Traceability.** Every feature usable in a model traces to a hypothesis that passed G3 (asserted in code). The 5 S20 features are kept for the record and can't enter a model.

## 4.D The look-ahead the test found

**The flaw.** The completed-sales signal (S20) set a show's value to 0, rather than missing, if the show had *any* sale in the snapshot, including sales after the forecast date. A show whose first sale came later was scored "0 sales" before then. That is a use of future information, present since Stage 2.

**The fix (D-049).** S20 now exists from a show's first recorded sale on, using only sales dated on or before the forecast date. The rejected alternative was "0 for every show after the sales feed started": the tracking table only goes back to 2026-11-17, so whether a show's sales were being collected earlier is unknowable.

**The consequences:**
- **Stage 2:** every statement about S20 still holds (Section 2.H).
- **Stage 3:** at 2 weeks, S20's adjusted p went from 0.013 to 0.147, on 1,679 rows instead of 6,337. It no longer passes, and the principal investigator rejected it (D-050). Sixteen tests are significant instead of 17. No other verdict changed, and other adjusted p-values moved by at most 0.019.
- **A smaller issue:** the artist-size groups were computed over the artists in the sample, so they shifted with it. They now use the whole platform tier table.

## 4.E Diagnostics

For each feature, Table 4.3 repeats Stage 3's regression: points of price change per standard deviation (t), both halves. **These numbers are descriptive.** They were never used to choose features: doing so across 96 variants would be data mining.

{{TABLE papers/WP-3-models/paper.md | ## A6. Diagnostics}}

**Readings:**
- **The gap feature** keeps its strength when neutralized (−1.78, t −6.7 at one week).
- **The longer-term reversal index** is clearer than last week's move; the 1-day move matters only at 1 day.
- **Follower change** is weak once each show is compared with others on the same day.
- **Missing values:** on complete cases, the six forecast features keep 4,376 of 11,836 one-week rows, from 128 of 223 artists. Spotify data (175 artists) and the longer-term index (which needs 14 days of history) are the limits, so Stage 5 must handle missing values explicitly.

## 4.F Limitations

1. **Point in time on observation dates only** (Section 4.C).
2. **Static tables** (show dates, venue capacity, artist size) are as of the snapshot, which makes the data-informed size interaction not point in time. It is not in the default set.
3. **Neutralizing removes the market-wide level** of each signal. If that level carried information, the default set loses it (the base variants keep it).
4. **The diagnostics are in-sample** and repeat Stage 3's test 96 times. They are counted as trials, not as evidence.
