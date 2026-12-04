# Research status

**Last updated:** 2026-12-04 (Stage 3 tests run; WP-2 v0.1; waiting for the referee, then Loick's G3 sign-off).

## Problem statement
What data signals are statistically relevant to be turned into explainable mathematical models that explain the underlying reasons behind changes in resale ticket prices? (`RESEARCH_PROGRAMME.md`)

## Pipeline

| Stage | Item | Status | Gate | Blocked by |
|---|---|---|---|---|
| 0 Framing and pre-registration | 001-framing | **Done; G0 passed** (2026-11-29): 27 signals locked, materiality 0.25 points, horizons 1 day and 1 week plus 2 weeks secondary | G0 | |
| 1 Data pull and quality control | 002-data-pull | **Done; G1 passed.** Snapshot 2026-11-29, split drawn, WP-1 v0.1 | G1 | (Ran before G0, since Stage 1 tests nothing) |
| 2 Signal identification (X) | 003-signal-identification | **Done; G2 passed** (2026-11-30): stylized facts and exploration on X, WP-1 v0.6 Part B (two referee rounds) | G2 | |
| 3 Hypothesis testing | 004-hypothesis-tests | **Tests run** (2026-12-04): 17 of 55 significant after BH; S19 robust; S02, S18, dS06 provisional (prior-run). WP-2 v0.3 after referee rounds v0.1 (major) and v0.2 (minor, fixed) | G3 (Loick, Q-010) | Loick's sign-off |
| 4 Feature engineering | 005-features | Not started | G4 | Stage 3 |
| 5 In-sample modelling | 006-in-sample | Not started | G5 | Stage 4 |
| 6 Out-of-sample testing | 007-out-of-sample | Not started | G6 (Loick opens HO-001) | Stage 5, enough data after cutoff C |
| 7 Robustness and forward test | 008-robustness | Not started | G7 | Stage 6 |

## Papers
| Paper | Status |
|---|---|
| WP-1 Data and stylized facts | **v0.6 draft**. Referee rounds v0.1, v0.2, v0.4, v0.5 all answered; last round: minor revision, fixed |
| WP-2 Hypothesis tests | **v0.3 draft** (2026-12-04). Referee v0.1: major revision; v0.2: minor revision; both answered |
| WP-3 Models in and out of sample | Not started |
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
