---

# Section 2. How prices behave, and a first look at the signals (Stage 2)

**Abstract.** On the exploration half of the artists only (132 artists, 1,138 shows), this section describes how resale prices behave and takes a first, untested look at each registered signal.
- **The lifecycle:** the median ask is about 4% to 6% above its 30-days-out level two to three months before the show, flat in between, and 11.5% below it on show day.
- **Volatility:** daily moves are largest in the last three days.
- **Asks vs sales:** completed sales sit at about two thirds of the median ask, mostly because cheaper seats sell first.
- **Seats:** within the same section and day, front rows sell about 8.5% above the section's typical sale.

Among the signals, two show-level price signals stand out when an artist's shows are compared with each other: the cheapest-to-median gap and last week's price move. Spotify listener growth is promising. These are exploration statistics, not tests: Stage 2 produces no verdicts, and every statistic is counted as a trial.

## 2.A Design

- **Sample:** the exploration set X, with the 7 priced add-on products excluded (D-028). Confirmation rows are dropped before any computation, and the code checks against the split file that every artist reaching the targets is in X.
- **Target:** the same-source log change of the Vivid median ask before fees (`src/targets.py`). The horizons are 1 day (every day an origin), and 1 week and 2 weeks (Monday origins). That gives 50,435, 6,494 and 5,002 origin-target pairs.
- **Lifecycle adjustment:** each change has the average change for its horizon × days-to-show bucket × venue tier subtracted, computed on X. That is acceptable for exploration, not for testing.
- **Signals:** the registered base measures from `src/signals.py`. Audience and attention signals are lagged 7 days.
- **Statistics, per signal and horizon:**
  - **the information coefficient (IC):** each week, the shows are ranked by the signal and by their later price change, and the Spearman rank correlation between the two rankings is computed. The IC is its average over weeks, reported with its t-ratio;
  - **fair checks:** the IC at artist level for artist-level signals (each artist counts once), and within artist for show-level signals (an artist's shows compared with each other);
  - **the quintile spread:** the top fifth of shows by signal minus the bottom fifth;
  - **the effect in points** per one-standard-deviation move, raw and winsorized (extremes clipped at the 1st and 99th percentiles);
  - **at 2 weeks,** a Newey-West t-ratio for the overlap of consecutive Monday origins.

## 2.B The lifecycle of a price

**The reference.** Using the daily series, each show's reference is its price on the day nearest 30 days before the show (day 30 itself for 401 of 424 shows). The median ask relative to that reference:

{{TABLE papers/WP-1-data/paper.md | ## B2. The lifecycle}}

{{FIGURE figures/lifecycle.png | Figure 1. The lifecycle: median log price relative to about 30 days before the show, by days to show (exploration half, daily series)}}

- **The decline into the show** is consistent with a declining option value of waiting to sell (Sweeting 2012): unsold sellers cut prices as the show nears.
- **The flat stretch from 43 to 12 days** is a property of the median, not of stable prices. On each day between 43 and 19 days, 12% to 35% of shows sit exactly at their reference price, and rises and falls balance around them.
- **By venue size on show day:** small −13.7% (18 shows), medium −12.2% (68), unknown −12.3% (79), large +5.3% (6, not interpreted).

## 2.C How much prices move

The standard deviation of daily same-source changes in the daily series:

{{TABLE papers/WP-1-data/paper.md | | Days before the show | Std. dev. of daily changes |}}

{{FIGURE figures/volatility.png | Figure 2. Spread of daily moves in the median ask, by days to show (exploration half)}}

- **Zero changes:** between 8 and 90 days, 27% to 39% of series days show no change at all; snapshot prices are unchanged on 38% to 54% of days.
- **The 1-day horizon** is therefore dominated by zeros, which is why it mainly serves the driver track.

## 2.D Asks and completed sales

**The comparison:** on 1,582 show-days (224 shows) with at least 3 priced Vivid sales:
- the median sale price is **0.67 times** the median ask, and **1.41 times** the cheapest ask;
- the ratio to the median stays between 0.64 and 0.68 at every distance from the show.

**The reading:** this is mainly **selection**. Cheaper seats sell more often and sooner, so the typical sale sits below the typical listing. It doesn't show that a seller asking the median price gets a third less, and neither ask is a direct estimate of what a given ticket would fetch. An economic test must model exits at the seat level, or at least scale them.

## 2.E The signals, explored

Mean weekly IC with the lifecycle-adjusted change, with the t-ratio in brackets. "Fair check" is the within-artist IC for show-level signals and the artist-level IC for artist-level signals. The effect is winsorized, in points per standard deviation, at 1 week.

{{TABLE papers/WP-1-data/paper.md | ## B5. Signals: exploration statistics}}

{{FIGURE figures/signal_ic_1w.png | Figure 3. Exploration: mean weekly rank correlation (IC) of each signal with the one-week price change (exploration half). Signals are estimated on different rows, since coverage varies by signal}}

**Reading the table:**
- **The two show-level price signals hold within artist** at 1 and 2 weeks, including measured a day earlier:
  - **S18**, last week's move: within artist −0.139, t −4.3;
  - **S19**, the cheapest-to-median gap: within artist −0.084, t −3.3.

  The day-earlier version of S19 vanishes at 1 day.
- **S02 (Spotify listener growth)** keeps its size at artist level at 1 week (0.088), but its artist-level t stays below 2.
- **Wikipedia (S04) and Google searches (S05)** lose their sign when each artist counts once.
- **Effect sizes are fragile** for several signals (S06, S26, S20, and S18 measured a day earlier), whose effect disagrees in sign with their IC even after winsorizing. G3 therefore judges size on the winsorized effect, and only where its sign agrees with the IC (D-036).
- **Driver track** (a signal's change over the same window as the price change):
  - **listing growth (dS06)** is the strongest pattern: IC −0.13, −0.22 and −0.23 at the three horizons (t −9.3, −8.3, −6.5), and as strong within artist;
  - **follower growth (dS03)** is weaker: +0.08 at 1 week.

**Decay of Spotify growth:** the IC of S02 at the 1-week horizon, by how old the signal is when used:

{{TABLE papers/WP-1-data/paper.md | | Lag (days) | 0 | 1 | 7 | 14 | 28 |}}

**Redundancy:**
- only one pair of signals with at least 30 shared rows correlates at 0.5 or more: S19 and S21, the AQ discount (−0.82), partly by construction;
- after the Stage 4 correction of S20 (Section 4.D), a second pair appears: S07 and S20 (−0.59), both divided by the listing count.

**Multiple looks:** 12 of 48 forecast statistics reach |t| ≥ 2, against 3.4 expected by chance. So there is real structure, but every statistic rests on 5 to 19 weeks of data.

## 2.F Seat quality

**The sample:**
- 12,115 priced sales on 181 shows, on show-days with at least 5 sales;
- a median of 15 days before the show (10th and 90th percentiles: 1 and 32);
- 57.5% have a purely numeric row.

**The comparison:** a sale's price against the median of its own section on the same day (groups of at least 3 sales): 758 sales on 49 shows.

{{TABLE papers/WP-1-data/paper.md | | Rows | Within section and day: mean (sales) |}}

**The reading:**
- **The front-row premium** is material, and its 95% interval (resampling whole shows) excludes zero.
- **General admission vs reserved,** within the show-day: +1.1% in Stage 2's descriptive comparison. Stage 3's formal test, on both halves, gives a much larger premium driven by floor standing (Section 3.C).
- **The limits:** this is measured near the show and on a modest sample.

## 2.G What went to Stage 3

- **Gate G2** passed: every signal going to Stage 3 has a mechanism, an expected sign and a single base measure (the register's Stage 3 list, Appendix D).
- **S04** enters with both of its registered measures (1-week and 4-week growth), because choosing one after seeing X would be a selection (D-036).
- **The day-earlier variants of S18 and S19** are robustness checks only.
- **No new data-found signal** was added.

## 2.H Limitations

- 5 to 19 weeks per statistic, within one autumn, on the exploration half only.
- The lifecycle adjustment is computed on the same half.
- The lifecycle curve mixes backfilled and archived rows, which were retrieved late.
- **Same-day overlap:** sales, AQ and status signals use everything dated on day t, which can overlap the 1-day target window.
- **S23** counts every event in the snapshot, including events announced after the origin.

> **Correction (2026-12-04, D-049).** S20 (completed-sales volume) used future information in Stage 2: it scored a show 0 rather than missing if the show had any sale in the snapshot, including later ones. After the fix, every Stage 2 statement about S20 still holds. Its ICs are 0.046, −0.008 and −0.038 at the three horizons, all |t| ≤ 1.02, and |t| ≤ 1.58 within artist.
