# REPORT: 003-signal-identification (Stage 2)

**The full write-up is `papers/WP-1-data/paper.md` (v0.5, after referee report v0.4), Part B, with the memo to the PI on top.** This report only records the gate.

## The answer
On the exploration half, prices drift down into the show (−11.5% on show day vs 30 days out), and completed sales sit at about two thirds of the median ask, mostly because cheaper seats sell. Of the registered signals:
- the cheapest-to-median gap (S19) is the most robust, holding at artist level and measured a day earlier;
- Spotify listener growth (S02) keeps its size at artist level, but its t falls below 2;
- mean reversion, Wikipedia and Google searches don't survive the artist level;
- the listings driver (dS06) is the strongest pattern, but possibly mechanical.

These are exploration results, not verdicts.

## Gate G2 (unattended): passed
| Check | Result |
|---|---|
| Plan committed before results | Pass: `PLAN.md` (commit `950e5e0`) |
| X only, add-ons excluded, K never loaded | Pass: asserted in `explore.py` |
| Leakage tests | Pass: 6 of 6, including a leaky fixture (`tests/test_targets_signals.py`) |
| Every candidate going to Stage 3 has a mechanism, an expected sign and one base measure | Pass: the Stage 3 list in the register (D-034 item 8); no new data-found candidate |
| Exploration statistics counted | Pass: E-001 to E-162 in `research/TRIALS.md` |

## Decisions requiring review
D-033, D-034 and D-035 (artist-level reading, base measures, the listings driver).

## Next step
Stage 3: pre-specified hypotheses on X+K, data-found ones (S25 to S27) on K, with the programme's multiple-testing corrections. That's gate G3, which Loick signs off.
