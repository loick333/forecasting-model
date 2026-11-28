# Questions for Loick

Each entry gives the question, why it matters, the default used meanwhile and the related decision ID. Move answered questions to "Answered", with the answer and the date.

## Open

### Q-001 | 2026-11-28 | Data access
Question: how does data get from the company's platform to this repository?
Partly answered (2026-11-29): the owner sends files over NordVPN Meshnet, landing automatically in `data/inbox/` (constitution 8.2).
Still open: which tables, in what format (CSV, Parquet, a database dump), and how often. The cadence sets when holdout HO-001 has enough data.
Default meanwhile: wait for the first delivery, then ingest it as snapshot `data/raw/<date>/` with a manifest.
Related: D-018

### Q-002 | 2026-11-28 | Prior-run questions still open
Question: the prior run left questions open in the company's repository (`code/modelling/QUESTIONS_FOR_LOICK.md`), including Q-02 (history backfill), Q-03 (storing daily series for the owner's shows), Q-04 (payment dates) and Q-05 (Soundcharts charts pull). That file wasn't in the shared folder. Can the owner send it, along with any answers?
Why it matters: Q-03 unblocks risk, and Q-05 would need paid queries.
Default meanwhile: treat them as unanswered.
Related: D-019

## Constitution proposals

None yet.

## Answered

None yet.
