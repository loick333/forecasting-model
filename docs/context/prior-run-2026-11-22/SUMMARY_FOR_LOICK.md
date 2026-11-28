# Summary for Loick: modelling brief v6, run of 2026-11-22

**Status:**
- **Phase 0 (audit), Phase 1 (hypotheses) and Phases 2 to 3 (harness, A2, B)** are done at 1 week and 1 month, on the full history.
- **Not run:** A0, A1, A3, C, and Phases 4 to 5. Why is below.
- **Branch:** `analysis/modelling`.

**Data:**
- read-only snapshot `data/snapshots/2026-11-22/` (re-exported after the folder was deleted outside the session, D-016);
- **plus Ticker connector history for 212 finished concerts** (Oct 2025 to Nov 2026; D-014, D-017).

Code: `code/modelling/`.

## Headline
1. **Nothing reliably beats "the price won't change"** out of sample, at 1 week or 1 month. A2's R² vs zero:

   | Horizon | Development | Holdout (last 12 weeks) |
   |---|---|---|
   | 1 week | -0.011 | -0.014 |
   | 1 month | -0.056 | +0.007 (not significant) |

   The lifecycle curve is worse than zero, and adding audience signals doesn't help.
2. **Timing alone doesn't pay** after the 6.8% fee. Buying everything at the market median loses about 6% to 7% per trade on average.
   - The best rule (top decile by probability of touching +25%, hold 1 month) averages +0.5%.
   - Its **median trade loses 7.8%**: the average is carried by a few big winners (the brief's red flag).
3. **Stable in-sample effects worth keeping as buy filters:**
   - **mean reversion:** prices that just rose fall back, t -2.2 to -3.0 across horizons and periods;
   - **falling supply:** t -1.6 to -3.2;
   - **Spotify listener growth:** t 2.2 to 2.8, but measured only on Sep to Nov 2026.
4. **The edge has to come from entry**, buying on AQ below the market. That leg can't be measured yet: there are no section-level AQ prices.

## Data facts that shape everything (`00_data_audit/`)
- **Horizons are now estimable** for the US at both 1 week and 1 month (403 days of calendar time). Canada is still thin (about 100 events).
- **Prices drift down into the show:** relative to day 30, the median event is +3.3% at 60 days, flat from about 45 to 14 days, -3.0% at 7 days, -7.3% at 3 days, **-15.3% on show day**.
- **Completed sales clear at about 66% of the median ask** at every stage. Asks overstate exits by about a third.
- **Volatility is U-shaped in days to show:** lowest 31 to 90 days out, about 3x higher in the final 3 days.
- **The owner's 52 sales** netted a median +16% after fees within about a day. The model of buying at on-sale and flipping fast works for them; holding doesn't.
- **The book:** $70,937 at cost, P!NK 77%. Nothing is paid to sellers yet, so there's no loan draw. **P!NK Sphere has no stored price series.**

## Not run, and why
| Piece | Why | Unblocked by |
|---|---|---|
| A0 hedonic seat model | No listing-level prices are stored | Section-level price history (Ticker sections or sales by section) |
| A3, C (VAR) | Signals join only the 3 months of platform events | Mapping Ticker performer IDs to platform IDs, then a signal backfill |
| Phases 4 to 5 (VaR/ES, Monte Carlo) | The owner's book has no market series (2 of 29 shows) | Q-03: the platform stores daily Ticker series for the owner's shows |
| H5, H14, H15 | Added dates: 1 spotted. No song or chart data. | Time; a Soundcharts charts pull (paid, Q-05) |

## Decisions requiring review (Loick review: required)
| ID | Decision |
|---|---|
| D-002 | The platform code review was skipped (off-limits to the lab) |
| D-004 | Vivid median before fees as the target; no hedonic model |
| D-005 | Horizon verdicts (now superseded by the backfill: both horizons estimable) |
| D-006 | Backfill vs live flag; backfilled volatility treated as a floor |
| D-009 | The risk model can't mark the owner's book |
| D-011 | Backtest exits use asks; the sale/ask ratio is about 0.66 |
| D-014 | Backfill sample: 210 concerts, Ticker's closest-coverage events, max 4 per performer |
| D-015 | Models run at the user's request before the backfill finished (superseded by D-017) |
| D-017 | Backfill merged: matching tolerance, truncation reading, validation exemptions |

## Next, ranked
1. **AQ entry test:** rerun the economic backtest with entry at the AQ get-in or average, not the market median. Ticker has event-level AQ prices from Nov 4 (1,388 events); section-level comes from our AQ account (AQ brief).
2. **Map performers**, Ticker IDs to platform IDs, and extend signals before Sep 2026 to test H2 (Spotify listeners) out of sample.
3. **Platform:** store daily series for the owner's shows (Q-03). That unblocks risk.
4. **A larger sample of smaller acts:** the current one is the best-covered concerts.

Detail: `03_models/RESULTS_FULL_HISTORY.md`, `00_data_audit/`, `01_hypotheses.md`, `code/modelling/DECISIONS.md`, `code/modelling/QUESTIONS_FOR_LOICK.md`.
