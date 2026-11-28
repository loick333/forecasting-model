# WP-<n>: <Title>

**Bas-Canada Research Unit, Working Paper <n>** · Version <0.x draft | 1.0 approved> · <YYYY-MM-DD>
**Principal investigator:** Loick · **Prepared by:** <lead agent> · **Referee report:** `referee-v<x>.md`
**Data:** snapshot <date> (manifest `docs/snapshots/<date>.md`) · **Code:** commit `<hash>` · **Rerun:** `<one command>`

---

## Non-technical summary (for the team, one page maximum)
- **The question**, in one sentence.
- **The answer**, in three sentences, with no jargon.
- **What it means for buying and selling tickets.**
- **How sure we are**, and why.
- **What's next.**

---

## Abstract
150 words maximum: question, data, method, main result with its size and uncertainty, and the main caveat.

## 1. Introduction
The question, why it matters for the business, what this paper adds, and the main result in one paragraph.

## 2. Related literature
What economics and finance already say (resale markets, hedonic pricing, perishable goods, return predictability) and where this paper sits. Cite properly.

## 3. Data
- Sources, snapshot, window and collection mode.
- Sample (X / K / X+K / holdout), with rows, distinct events and distinct artists.
- Exclusions, and how many rows each one removes.
- Known traps (constitution and brief section 3.4).

## 4. Hypotheses
A table of the register IDs tested here: the mechanism, expected sign, base measure, source and track (driver or forecast).

## 5. Methodology
Models written as equations, e.g.

$$\Delta \log P_{i,t+h} = \alpha_{d(i,t)} + \beta' x_{i,t} + \gamma_{\text{tier}(i)} + \delta_{m(t)} + \varepsilon_{i,t+h}$$

Then the estimators, the standard-error type and why, the multiple-testing procedure, and the evaluation design (walk-forward, embargo, holdout). Cite the source of each method.

## 6. Results
Tables with coefficients, standard errors, confidence intervals, raw and adjusted p-values, and a **plain-English reading of every coefficient**. Label each result "driver (not tradable)" or "forecast". Charts with titles, labelled axes and units.

## 7. Robustness
Alternative specifications, segments (venue tier, country, lifecycle stage, collection mode), and alternative standard errors. Report all of them, not just the ones that agree.

## 8. Discussion
What the results say about **why** prices move. Tie each result to its mechanism, and say where the evidence is strong, weak or silent.

## 9. Limitations
Data limits (asks vs trades, coverage, about one year of history), threats to validity, and what this paper can't answer.

## 10. Conclusion
The answer to the paper's question, and the next steps, ranked.

## References

## Appendices
- **A. Decisions:** the decision-log IDs that shaped this paper, one line each.
- **B. Trials:** the number of specifications and tests run (from `research/TRIALS.md`) and how the adjustments used them.
- **C. Reproducibility:** command, commit, snapshot hash and runtime.
- **D. Extra tables and charts.**
