# Response to referee report v0.2 (WP-1)

All 15 points were checked and are addressed in WP-1 v0.3 and D-028. The numbers now come from `qc_facts.json`.

1. **Feasibility counted pairs that cross a source switch.** Fixed. Your counts are reproduced exactly:
   - 1 week: 1,703 events and 11,936 pairs (1,018 excluded); 91.5% in dense weeks.
   - 1 month: 1,147 events and 6,721 pairs (850 excluded); 84.9% in dense weeks.

   On 1-month testability under the embargo: only 3 dense weeks can test a 1-month forecast, against 11 at 1 week. So the 1-month forecast track is declared exploratory (D-028 item 1; paper 4.3, memo item 3).
2. **Add-on list.** Fixed. Plain "pass" is dropped and "N-day ticket" and "N-day pass" are added. Now 8 priced events are flagged: the 2-day pass, 6 suite reservations and the Widespread Panic 3-day ticket. DJ Cassidy's show is no longer flagged.
3. **Duplicate counts.** Fixed: 524 groups and 1,066 rows, with groups that have no show date included (`dropna=False`).
4. **Snapshot coverage from Nov 18.** Fixed: 1,393 to 1,459.
5. **"Every number is in qc_facts.json".** Now true, except for the file-verification counts, which are attributed to `verify_snapshot.py`. "18 to 335" and "2 notes" are added to `qc.py`.
6. **Hashes.** The manifest now holds full SHA-256 values for the SQL files too. The paper says the data hashes were filled in after the pull, verified against the original prefixes. The script's rewrite of the manifest and the dictionary is noted in Appendix C as idempotent.
7. **"Over 60" stickiness:** corrected to 54% to 57%.
8. **Bucket labels:** "4 to 7" and "8 to 14" days, in the memo, the paper and D-028 item 5 (D-027 is append-only).
9. **Consecutive days:** the comparison is now restricted to one-day gaps. The table is updated; no share moved by more than 0.4 points.
10. **0.19:** the paper now says "a log difference of 0.19 (about 21%)".
11. **The 212-concert estimate** is revised to about 80 concerts alive a week, and around 100 scoreable pairs a week including today's tail. It is labelled plausible, not certain.
12. **"Shows that played"** is changed to "shows dated" throughout.
13. **`groupby().last()`** is replaced by a whole-row `drop_duplicates`. Vivid's as-of time is kept: 16% of retained snapshot rows have it on the previous day (paper 4.1 and limitations).
14. **Cent columns:** the full list is in paper 4.4 and D-028 item 4.
15. **Open v0.1 items:**
    - *Owner-related columns:* now listed in paper section 3 and D-028 item 9.
    - *Email scan:* added to `qc.py` for every snapshot; 0 found.
    - *Pull not chunked by date:* logged as a departure (D-028 item 8b).
    - *Stage 1 before G0:* logged as a departure (D-028 item 8a).
    - *Split command:* now has the interpreter and a `--check` mode that verifies without writing.
    - *Scope of `qc.py`:* stated in paper section 5.

## Answers to the v0.1 questions
1. **The drop in the end-of-day series after Nov 17.** We don't know whether it's intended, so it's asked of the owner (Q-007). Meanwhile the panel splices both sources.
2. **`ticker_backfill_log` and `ticker_archive_log`.** Both are readable by the research role. They weren't in this snapshot and will be added to the next one (paper 8.3).
3. **The 529 snapshot-only events and the 51 performers.** They are in the panel and in split draw 2. Stage 2 reports by source.
4. **Why 100 pairs a week.** That's in paper 4.3. The verdict holds at 50, 100 and 150 (26 / 15 / 10 weeks at 1 week; 22 / 11 / 6 at 1 month).
5. **Was `qc.py` run before the split commit?** No. Before commit `02bddfc`, the only contact with the data was the D-025 structure preview, a server-side count of email-like and phone-like strings in AQ notes, and a check of the `sellers` column's type. `qc.py` was created and first run after that commit (paper section 5).
6. **`spotify_city_listeners` cadence.** There are 16 distinct dates from Oct 12 to Nov 24, last read 5 days before the snapshot. Whether it's paused is asked of the owner (Q-007). S25 keeps its "partial" status.
