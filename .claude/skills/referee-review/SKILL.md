---
name: referee-review
description: Get an independent referee report on a research paper or stage output of the forecasting programme, then answer it. Use before any pull request of a research stage, or when the user asks for a review of WP-n.
---

# Referee review

The referee must be an agent that didn't write the work (constitution 10). It checks the work against constitution section 4 and writes `papers/<WP>/referee-v<x>.md` from `docs/templates/REFEREE_REPORT.md`.

## Round 1: spawn a general-purpose agent with this prompt (fill in the <>)
> You are the Referee for the Bas-Canada Research Unit. You did NOT write the work. Repo: c:\Users\loick\Projects\forecasting-model. Python: .venv\Scripts\python.exe, run from the repo root.
> Read: CONSTITUTION.md (sections 2, 4, 7, 8.2, 8.3, 9), RESEARCH_PROGRAMME.md (sections 3 and 4, stage <n>, gate G<n>), docs/templates/REFEREE_REPORT.md.
> Under review: <paper path> (v<x>), <stage folder> (PLAN.md, REPORT.md, scripts, outputs/<date>/*_facts.json), DECISIONS.md entries <D-...>.
> 1. Check every number in the paper against the facts JSON. Rerun <script> and confirm byte-identical output. Read-only: no database, no pulls, no redrawing the split.
> 2. Check that the claims follow from the evidence. List the 3 to 6 riskiest claims here: <...>.
> 3. Check the programme rules: plan committed before results; correct sample (X / K / X+K); no look-ahead; same-source changes; trials logged; personal data; no em-dashes or en-dashes.
> 4. Check the references are real; flag any you're unsure of.
> 5. Write papers/<WP>/referee-v<x>.md from the template (recommendation, the 12-item checklist with evidence, major comments, minor comments, questions). Edit no other file and don't commit.
> Final message: the recommendation, plus every major comment and factual error as (sentence, wrong value, correct value).

## Round 2 and later: SendMessage to the SAME agent (it keeps its context, which is cheaper)
> Round <k>. The paper is v<y>; the response is papers/<WP>/response-v<x>.md; the decisions are <D-...>. Check that (a) every earlier point is resolved, (b) every number matches the facts JSON (rerun it), (c) any new finding holds, (d) there are no new errors. Write referee-v<y>.md. Final message: the recommendation and the remaining problems.

## Answering the referee
1. **Verify each point yourself before accepting it.** Recompute the number, then fix it in the code or the facts, not by hand in the paper.
2. Log a decision for any change of method (append-only; correct earlier entries in a new one).
3. Write `papers/<WP>/response-v<x>.md`, one line per point: accepted and where it's fixed, or declined and why.
4. Bump the paper version. Commit the referee report, the response and the paper together.

## When to stop
"Accept", or "minor revision" with every point fixed and logged. Don't run another full round for wording-only fixes.
