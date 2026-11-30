# REPORT: 003-signal-identification (Stage 2)

**The full write-up is `papers/WP-1-data/paper.md` (v0.4), Part B, with the memo to the PI on top.** This report only records the gate.

## The answer
On the exploration half, prices drift down into the show (about −12% on show day vs 30 days out), and completed sales clear at about two thirds of the median ask. Of the registered signals:
- Spotify listener growth leans positive at every horizon;
- last week's price move and the cheapest-to-median gap lean negative;
- listings growing in the same week as prices fall is the strongest driver pattern.

These are exploration results, not verdicts.

## Gate G2 (unattended): passed
| Check | Result |
|---|---|
| Plan committed before results | Pass: `PLAN.md` (commit `950e5e0`) |
| X only, add-ons excluded, K never loaded | Pass: asserted in `explore.py` |
| Leakage tests | Pass: 5 of 5 (`tests/test_targets_signals.py`) |
| Every candidate going to Stage 3 has a mechanism, an expected sign and one base measure | Pass: all registered at G0 (D-032); no new data-found candidate |
| Exploration statistics counted | Pass: 78 in `research/TRIALS.md` |

## Decisions requiring review
D-033 (item 5: the possible mechanical link in the listings driver).

## Next step
Stage 3: pre-specified hypotheses on X+K, data-found ones (S25 to S27) on K, with the programme's multiple-testing corrections. That's gate G3, which Loick signs off.
