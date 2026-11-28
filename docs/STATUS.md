# Research status

**Last updated:** 2026-11-28 (repository set up; no research item run yet).

## Where things stand

The company's own agent ran brief v6 on 2026-11-22. Its outputs are in `docs/context/prior-run-2026-11-22/`. What it found:

1. **Nothing reliably beats "the price won't change"** out of sample, at 1 week or 1 month. A2's out-of-sample R² against zero change was -0.011 and -0.014 at 1 week (development and holdout) and -0.056 and +0.007 at 1 month (the +0.007 is not significant).
2. **The lifecycle curve forecasts worse than zero change**, by 10% to 17% in squared error. The average path is real, but it doesn't forecast an individual event's next move.
3. **Timing alone doesn't pay after the 6.8% fee.** Buying everything at the market median loses about 6% to 7% per trade. The only positive rule averages +0.5% (top decile by P(touch +25%), 1 month) but its median trade loses 7.8%.
4. **Effects worth keeping as buy filters** (in sample):
   - mean reversion (prices that just rose fall back, t of -2.2 to -3.0);
   - falling supply (t of -1.6 to -3.2);
   - Spotify listener growth (t of 2.2 to 2.8, but only on Sep to Nov 2026).
5. **The edge probably has to come from entry**, i.e. buying on AQ below the market. It hasn't been measured yet.

Not run in the prior run: A0 (hedonic seat model), A1, A3, C (the panel VAR) and the whole risk phase (VaR/ES and Monte Carlo). The reasons are in its `SUMMARY_FOR_LOICK.md`.

## Blocking question

**Data access (Q-001).** This repository has no data yet. Nothing can run until the company provides a read-only snapshot.

## Next items, ranked

| # | Item | Question | Blocked by |
|---|---|---|---|
| 1 | AQ entry discount | Does buying at the AQ price instead of the market median turn the economic backtest positive after costs? | Q-001; section-level AQ prices |
| 2 | Performer mapping and signal backfill | Does Spotify listener growth (H2) hold out of sample once signals extend before Sep 2026? | Q-001; mapping Ticker performer IDs to platform IDs |
| 3 | Risk on the owner's book | Portfolio VaR/ES at 1 day and 1 week | Q-001; daily price series for the owner's shows (prior-run Q-03) |
| 4 | Smaller acts | Do results hold beyond the best-covered (bigger-name) concerts? | Q-001 |

## Completed items

None yet.
