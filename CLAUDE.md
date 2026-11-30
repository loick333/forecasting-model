# Instructions for Claude Code

This repository is governed by its research constitution. Follow it in every session.

@CONSTITUTION.md

## At the start of every session, read
1. `RESEARCH_PROGRAMME.md`: the problem statement, the stage you're in and its gate.
2. `docs/STATUS.md`: where the research stands and the ranked next items.
3. The last ten entries of `DECISIONS.md`.
4. `QUESTIONS_FOR_LOICK.md`: answered questions change defaults.
5. `research/SIGNAL_REGISTER.md`, and the `PLAN.md` of the research item you are working on, if there is one.

## Skills (in `.claude/skills/`; use them instead of re-deriving workflows)
- `research-stage`: run a programme stage end to end (plan first, shared `src/` code, facts JSON, trials, referee, PR).
- `snapshot-refresh`: take in new data (a database pull or files from the owner) and refresh everything downstream.
- `referee-review`: independent referee rounds and how to answer them.
- `pi-memo`: papers, memos, decisions one at a time, and French messages for the owner.
- `karpathy-guidelines`: coding discipline (constitution section 7).
