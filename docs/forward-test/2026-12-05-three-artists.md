# Forward test: predictions for this week's drops (committed 2026-12-05, before any outcome)

**Rule source:** `research/007-sales-target/PLAN.md` Part E (commit 258afd4). **Inputs:** DataIQ sales up to 2026-11-29 only; nothing after the cutoff was looked at.
**These are base rates, not a model:** each prediction is what similar on-sales did before.

**What is predicted.** The change in the **sale price of the same seats** (same show, section and marketplace) from the on-sale week (week 0, starting on the day with the most tickets sold) to week 1 and to week 4. Method: `research/007-sales-target/three_artists_sections.py` (same-seats index, ticket-weighted).

| Batch | Rule | Week 1 | Week 4 | Source |
|---|---|---|---|---|
| The Eagles, Sphere, 26 and 27 March 2027 (added dates) | A: their last added-dates batch (rush 28 Oct) | **-3.4%** | **-12.5%** | `outputs/three_artists_sections.json` |
| | B: mean of their three batches | +3.4% | +0.7% | same |
| P!NK, Sphere, six February 2028 dates | their 18 Nov batch; week 4 from Eagles rule B | **+7.5%** | +0.7% | same |
| Ella Langley, 35-date tour, March to August 2027 | X2 base rate, all on-sales (median; middle half of shows) | **+0.7%** (-6.7% to +8.7%) | **-0.2%** (-12.2% to +13.2%) | `outputs/onsale_baserate.json` |
| | X2 base rate, tour on-sales only | +0.1% (-7.2% to +7.0%) | -0.4% (-12.3% to +10.7%) | same |

**Seat levels at the Sphere (Eagles and P!NK):** the 200s and 300s rise more than the 100s and 400s.

**Scoring.** Each prediction is scored once its week has passed and its sales are reported (allow 18 days). Scoring needs DataIQ sales after 2026-11-29 for these three artists only (D-054), so a new pull, which waits on the owner's answers about DataIQ (Q-012).
