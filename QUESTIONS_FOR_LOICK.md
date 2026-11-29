# Questions for Loick

Each entry gives the question, why it matters, the default used meanwhile and the related decision ID. Move answered questions to "Answered", with the answer and the date.

## Open

### Q-001 | 2026-11-28 | Data access
Question: how does data get from the company's platform to this repository?
Answered (2026-11-29): a read-only connection to the company database (`recherche_bas_canada`, role `research_loick_ro`) over NordVPN Meshnet. Pull rules are in constitution 8.2. Files in `data/inbox/` remain a second channel.
Update (2026-11-29, later): Meshnet never connected (Loick was on a phone hotspot, and the peer showed offline). It was replaced by a Cloudflare Access tunnel. **The connection works:** read-only session, 66 readable tables, column-level grants, no personal-identity columns readable (`scripts/check_connection.py`).
Status: resolved.
Related: D-018, D-023, D-024

### Q-002 | 2026-11-28 | Prior-run questions still open
Question: the prior run left questions open in the company's repository (`code/modelling/QUESTIONS_FOR_LOICK.md`), including Q-02 (history backfill), Q-03 (storing daily series for the owner's shows), Q-04 (payment dates) and Q-05 (Soundcharts charts pull). That file wasn't in the shared folder. Can the owner send it, along with any answers?
Why it matters: Q-03 unblocks risk, and Q-05 would need paid queries.
Default meanwhile: treat them as unanswered.
Related: D-019

## Constitution proposals

None yet.

## Answered

None yet.
