# REPORT: 004-hypothesis-tests (Stage 3)

**The full write-up is `papers/WP-2-tests/paper.md`, with the memo to the PI on top.** This report only records the gate.

## The answer
On X+K (244 artists, 1,952 events), 17 of 55 pre-registered tests are significant after Benjamini-Hochberg at q = 0.10.

By the pre-registered rule:
- **passes:** S19, S18, S02 (forecast); dS06, dS03, dS02 (driver); S14 (level);
- **passes at 2 weeks only:** S20;
- **can't tell:** S15;
- **rejected:** everything else.

Prior-run signals (S02, S18 and the drivers) can only be confirmed in time.

Recommendations after the D-038 flags (WP-2 v0.2, section 10):
- **pass:** S19, and S02 (provisional);
- **driver:** dS06 (provisional);
- **pass but knife-edge:** S18 and dS03;
- **S14:** passes the registered test; mechanism unresolved;
- **S20:** weak;
- **dS02:** drop (the drop rule triggered).

## Gate G3 (supervised, Loick signs): passed (2026-12-04, D-041 to D-044)
| Check | Result |
|---|---|
| Plan committed before results | Pass: `PLAN.md` (commit `01f6168`) |
| Sample: pre-specified on X+K, data-found on K; add-ons excluded; no row after cutoff C | Pass: asserted in `hypothesis_tests.py` |
| Leakage and inference tests | Pass: 15 of 15 (`tests/`) |
| Deterministic rerun | Pass: byte-identical `tests_facts.json` and `test_table.csv` |
| Every test counted, including failures | Pass: E-482 to E-810 in `research/TRIALS.md`; the superseded first run (E-247 to E-481) stays counted |
| Departures from the plan logged | Pass: D-037 (family of 55 after the S15 coverage fix; S14 non-floor robustness added after seeing results); D-038 (revision plan and drop rule, committed before the revised results) |
| Referee report | Pass: v0.1 major revision, v0.2 minor revision; both answered (`response-v0.1.md`, `response-v0.2.md`, WP-2 v0.3) |
| Loick's sign-off on the passing list | Pass: S19, S02, dS06, S18, dS03 and S14 pass; dS02 dropped; seat bar 1% (D-041 to D-044). S20 rejected after the look-ahead fix (D-049, D-050) |

## Decisions requiring review
D-037. At G3, one at a time:
1. the passing list;
2. dS02 (recommend dropping it);
3. the reading of S14;
4. the materiality bar for seat premia (1 point by default).

## Next step
After G3: Stage 4 (feature engineering) on the signals Loick passes only.
