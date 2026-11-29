# Response to referee report v0.1 (WP-1)

Every point was checked against the data before it was accepted. The changes are in WP-1 v0.2 and D-027.

## Major comments
1. **Stickiness definition.** Accepted, and it went further than the report: the difference comes from the **source**, not the date. Live *series* rows have a zero-change share of 14%, while live *snapshot* rows have 50%. At equal days to show, snapshots are stickier in every bucket, and 80% of them are round dollars, against 55% of series values. The definition is now "live from 2026-11-18" (D-027 item 3), with source as a separate dimension. The contradiction with D-006 is resolved (WP-1 4.1).
2. **Vivid prices live in `ticker_snapshots` after Nov 17.** Accepted. The panel is now spliced (`src/panel.py`): 2,028 events, 256 performers. The 51 missing performers got split draw 2 (seed 20261130), and draw 1 was verified unchanged. Never differencing across sources is a rule (D-027 items 1, 2 and 4).
3. **The "thin" verdict is stricter than the literal rule.** Accepted. Both readings are reported ("estimable on the literal rule, effectively thin"), the 100-pairs-a-week threshold is logged as a programme choice for Loick's review, and the memo's claim about the 212-concert history is softened to a labelled rough estimate (D-027 item 5).
4. **AQ cents rule too broad.** Accepted. It is restricted to the three `aq_listing*` tables; `ticker_snapshots.aq_*` and `section_snapshots` AQ B2B rows are confirmed in dollars (D-027 item 6).
5. **The package rule misses the priced duplicates.** Accepted. All priced events are kept (each has its own Ticker id), the add-on list is widened, and flagged names are excluded from the main sample with a robustness check (D-027 item 7).
6. **Register statuses.** Accepted: S12 is 2.1% of priced events; S05 is kept with a missingness flag; S25 to S27 are held to the data-found standard (D-027 item 8).
7. **Reproducibility.** Accepted:
   - every number in v0.2 is in `qc_facts.json`;
   - the manifest stores full SHA-256 values;
   - `scripts/verify_snapshot.py` re-verifies all files (25 of 25 OK);
   - `docs/DATA_DICTIONARY.md` exists.

## Factual errors
All 14 were corrected in v0.2. Where the panel change moved a number, the new value is used:
- Canada: 167 priced events, 119 with a 1-week target.
- The archive: from shows of Nov 23; 137 of 163.
- `aq_listings`: 153,063 listings.
- Price vs quantity changes: 162,914 vs 68.
- Started events: 334, by snapshot time.
- Duplicates: 514 groups and 1,066 rows, with the groups definition used consistently.
- The section row field: empty on every row.
- The Eurostat title: "Prices Indices".
