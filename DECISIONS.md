# Decision log (append-only)

Format and rules: constitution section 5. The prior run's decisions D-001 to D-017 are in `docs/context/prior-run-2026-11-22/DECISIONS.md`; this log continues from D-018.

### D-018 | 2026-11-28 | Setup
Decision: the research moves into this repository (`loick333/forecasting-model`, private), run by Loick with Claude Code, separate from his Obsidian vault.
Why: Loick wants to do the research himself and keep the git repository out of the vault.
Reversible: yes.
Loick review: no

### D-019 | 2026-11-28 | Setup / context
Decision: the brief v6, the methods primer, the company's platform document (converted from .docx to Markdown) and the prior run's shared outputs are copied into `docs/context/` as read-only background.
Why: agents need them, and Loick approved putting the company's platform document on GitHub (in this private repository).
Evidence: `docs/context/README.md` lists each file and where it came from.
Reversible: yes.
Loick review: no

### D-020 | 2026-11-28 | Setup / holdout
Decision: the prior run's holdout (the 12 weeks before 2026-11-22) is recorded as burned (HO-000). The new locked holdout is data arriving after the first development snapshot (HO-001).
Why: the prior run already reported results on that window, so it can no longer count as out of sample.
Reversible: no.
Loick review: recommended

### D-021 | 2026-11-28 | Constitution v1.1
Decision: added section 7 (engineering discipline). The Karpathy guidelines are installed verbatim as a skill (`.claude/skills/karpathy-guidelines/`, pinned to commit 2c60614). The loop-engineering article's principles are adapted into rules: cheap checks first, small verified steps, and an autonomy level per step.
Why: Loick asked for both, to reduce mistakes.
Departure: the guidelines' "if unclear, stop and ask" is replaced by "write the assumption down and continue", except for the stop conditions in section 6. This keeps autonomous runs possible while Loick reviews in batches.
Reversible: yes.
Loick review: recommended
