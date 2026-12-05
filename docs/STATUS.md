# Research status

**Last updated:** 2026-12-04 (G4 passed; Stage 5 next).

## Problem statement
What data signals are statistically relevant to be turned into explainable mathematical models that explain the underlying reasons behind changes in resale ticket prices? (`RESEARCH_PROGRAMME.md`)

## Pipeline

| Stage | Item | Status | Gate | Blocked by |
|---|---|---|---|---|
| 0 Framing and pre-registration | 001-framing | **Done; G0 passed** (2026-11-29): 27 signals locked, materiality 0.25 points, horizons 1 day and 1 week plus 2 weeks secondary | G0 | |
| 1 Data pull and quality control | 002-data-pull | **Done; G1 passed.** Snapshot 2026-11-29, split drawn, WP-1 v0.1 | G1 | (Ran before G0, since Stage 1 tests nothing) |
| 2 Signal identification (X) | 003-signal-identification | **Done; G2 passed** (2026-11-30): stylized facts and exploration on X, WP-1 v0.6 Part B (two referee rounds) | G2 | |
| 3 Hypothesis testing | 004-hypothesis-tests | **Done; G3 passed** (2026-12-04, D-041 to D-044): S19, S02, S18, dS06, dS03, S14 pass; dS02 and S20 rejected (S20 after the look-ahead fix, D-049, D-050). WP-2 v0.5, with the genre and artist-size segmentation | G3 | |
| 4 Feature engineering | 005-features | **Done; G4 passed** (automated, 2026-12-04): 8 default features; the truncation test found and fixed look-ahead in S20 (D-049); WP-3 Part A. Referee v0.1: minor revision, answered | G4 | |
| 5 In-sample modelling | 007-sales-target (sale-price target, D-057) | **Done; G5 signed by Loick (D-060)** (2026-12-05): 1 day P19; 1 week R5 + P19; section Z3; all signs stable in 100% of windows | G5 (Loick) | |
| 6 Out-of-sample testing | 007-out-of-sample | Not started | G6 (Loick opens HO-001) | Stage 5, enough data after cutoff C |
| 7 Robustness and forward test | 008-robustness | Not started | G7 | Stage 6 |

## Papers
| Paper | Status |
|---|---|
| WP-1 Data and stylized facts | **v0.6 draft**. Referee rounds v0.1, v0.2, v0.4, v0.5 all answered; last round: minor revision, fixed |
| WP-2 Hypothesis tests | **v0.3 draft** (2026-12-04). Referee v0.1: major revision; v0.2: minor revision; both answered |
| WP-3 Models in and out of sample | **Part A v0.2** (features, Stage 4). Referee v0.1: minor revision, answered |
| WP-4 Robustness and forward test | Not started |
| Synthesis | Not started |

## Where things stood before the programme
The company's agent ran brief v6 on 2026-11-22 (`docs/context/prior-run-2026-11-22/`):
1. **Nothing reliably beat "no change" out of sample** at 1 week or 1 month, and the lifecycle curve forecast worse than zero change.
2. **In-sample effects:** mean reversion (t of -2.2 to -3.0), falling supply (t of -1.6 to -3.2) and Spotify listener growth (t of 2.2 to 2.8, Sep to Nov 2026 only). These are now register signals S18, S06 and S02. Because the prior run already saw them, they can only be confirmed in time (programme, section 3).
3. **Timing alone doesn't pay** after the 6.8% fee. The edge probably comes from entry (AQ).

## Backlog (outside the current problem statement)
| Item | Question | Blocked by |
|---|---|---|
| AQ entry discount | Does buying at the AQ price turn the economic backtest positive after costs? | Data; section-level AQ prices |
| Risk on the owner's book | Portfolio VaR/ES at 1 day and 1 week | Daily series for the owner's shows (prior-run Q-03) |
