# What Moves Resale Concert Ticket Prices?

## A pre-registered study of the Bas-Canada market data. Research report, Stages 0 to 4

**Bas-Canada Research Unit** · Principal investigator: Loick · Prepared by the lead researcher (Claude Code), with an independent referee at every stage
**Version 1.0 draft · 2026-12-04** · Data snapshot of 2026-11-29 · Repository `loick333/forecasting-model`

This report replaces Working Papers 1 to 3 as the document to read. They stay in `papers/` with their referee reports, as the record of how each stage was reviewed (Appendix F). Every number in this report is produced by code in the repository and can be regenerated with the commands in Appendix G.

---

## Abstract

We ask which data signals explain or predict changes in the resale prices of concert tickets, using the market data collected by the Recherche Bas-Canada platform. The price we study is the median asking price on Vivid Seats, before fees, for each show and day. It is measured by the data vendor Ticker for 2,028 shows by 256 headlining artists, mostly between September and November 2026. The research follows a pre-registered programme: 27 candidate signals and their expected effects were written down and approved before any relationship was examined, and the artists were split at random into an exploration half and a confirmation half.

**Stage 1** documents the data. The daily price comes from two Ticker products that measure it differently, so they are spliced without ever mixing them within a price change. The history is wide (about 2,000 shows) but short: about 90% of observations fall in three months.

**Stage 2** describes how prices behave on the exploration half:
- the median ask falls about 11.5% from 30 days before the show to show day;
- completed sales sit at about two thirds of the median ask, mostly because cheaper seats sell first;
- front rows sell about 8.5% above their section.

**Stage 3** tests the registered signals formally on both halves, with panel regressions, three kinds of clustered standard errors and a correction for testing 55 hypotheses at once. Sixteen tests are significant.
- **The robust result:** a wide gap between the median and the cheapest ask predicts that the median falls, by about 2 points per standard deviation over a week. The cheapest ask also rises, by about 1 point, but that half of the result is weaker: it is an uncorrected robustness result, outside the 55-test family.
- **Provisional results** (the programme's earlier run had already seen them):
  - Spotify listener growth predicts slightly higher prices;
  - recent price rises partly reverse (borderline: it fails a stricter count of independent weeks, and it does not show up in the cheapest ask);
  - more listings move together with lower prices in the same week.
- **What fails:** most attention, calendar and venue signals.

**Stage 4** turns the surviving signals into eight model inputs. An automated test, built to catch any use of future data, found and corrected a flaw in the completed-sales signal, which was then rejected.

Nothing yet shows that these signals beat a "no change" forecast on unseen data. That is the job of Stages 5 and 6.

---

## Summary for the team (plain language)

- **The question.** What makes resale concert ticket prices go up or down, and can we see it coming?
- **The data.**
  - **Prices:** daily asking prices on Vivid Seats for about 2,000 concerts from about 250 artists, mostly from September to November 2026, plus completed sales and seat locations.
  - **Artists' audiences:** Spotify, Instagram, YouTube, TikTok, Wikipedia and Google searches.
- **What we found so far.**
  1. **The clearest pattern is inside the market itself.** When a show's typical asking price sits far above its cheapest ticket, the typical asking price tends to drop over the next days and weeks. There is also some evidence, weaker and less certain, that the cheapest ticket gets dearer.
  2. **Artists gaining Spotify listeners** see their shows' prices rise a little more than others.
  3. **Shows whose price just jumped** tend to give some of it back in the typical asking price. This result is borderline, and it doesn't appear in the cheapest ticket's price, so it may be a shift in which listings are on offer rather than a reversal anyone could use.
  4. **When more tickets are listed for a show, its price drops** in the same week. That explains moves but comes too late to act on.
  5. **Seat location matters, but the evidence is thin.** Within the same section on the same day, front rows sold for about 8.5% more than the section's typical sale (compared across sections, about 3%). Floor standing (general admission) sold for much more than the day's typical sale, but whether that is the location or the ticket type can't be told yet. Both seat results rest on few artists.
  6. **Most other ideas didn't hold:** Wikipedia views, Google searches, follower counts, venue size, weekend shows and competing shows in the same city.
- **What it means for buying and selling.** Nothing yet that clears the roughly 7.5% needed to break even on a quick resale; the largest forecasting effect is about 2% a week for a typical difference between shows (one same-week effect, which can't be traded, is larger). The value will come from combining signals in a model, and that model must first prove itself on data it hasn't seen.
- **How sure we are.**
  - The median half of point 1 holds in every check we ran; the cheapest-ticket half is weaker, and in the live-collection-only check (11 days) the median result is too thin to tell.
  - Points 2 to 4 were also seen by an earlier analysis, so only new data (after 29 November 2026) can confirm them.
  - Most of the data covers one autumn.
- **What's next.** Build the smallest model that explains price changes (Stage 5), then test it once on data collected after 29 November (Stage 6). The end goal is a daily ranking of shows by expected price change.

---

## Contents

- **Section 0. Introduction and pre-registration (Stage 0)**
  - 0.A The question; 0.B The business setting; 0.C The research programme; 0.D How the data is split, and the fair test; 0.E The signal register; 0.F Related literature
- **Section 1. The data (Stage 1)**
  - 1.A Data sources; 1.B The database and the snapshot; 1.C The tables; 1.D Building the daily price panel; 1.E Depth of the history; 1.F Seat-level, wholesale and sales data; 1.G Audience and attention data; 1.H Venues and size tiers; 1.I Data traps and handling rules; 1.J The exploration/confirmation split; 1.K What the data can support, and its limits
- **Section 2. How prices behave, and a first look at the signals (Stage 2)**
  - 2.A Design; 2.B The lifecycle of a price; 2.C How much prices move; 2.D Asks and completed sales; 2.E The signals, explored; 2.F Seat quality; 2.G What went to Stage 3; 2.H Limitations
- **Section 3. Hypothesis tests (Stage 3)**
  - 3.A Design; 3.B Results; 3.C Robustness; 3.D Segmentation by genre and artist size; 3.E Discussion; 3.F Gate G3; 3.G Limitations
- **Section 4. Features (Stage 4)**
  - 4.A Methods; 4.B The default feature set; 4.C Gate G4; 4.D The look-ahead the test found; 4.E Diagnostics; 4.F Limitations
- **Section 5. Conclusions and next steps**
- **References**
- **Appendices**
  - A. Glossary; B. What the tables look like; C. Table inventory; D. The signal register; E. Decisions and trials; F. Review history; G. Reproducibility

**Figures:**
- Figure 1. The lifecycle of the median ask (Section 2.B)
- Figure 2. Spread of daily price moves (Section 2.C)
- Figure 3. Exploration: rank correlation of each signal at one week (Section 2.E)
- Figure 4. Stage 3: one-week effect of each signal (Section 3.B)
- Figures B1 to B25. What each data table looks like (Appendix B)

---

## How to read this report

- **Each section is one stage** of the research programme and can be read on its own. It opens with a short abstract, then lettered subsections.
- **Terms** are defined the first time they are used, and again in the glossary (Appendix A). If you are new to ticket resale, read Section 0.B first.
- **Points** means percentage points of price change. "−2 points" means the price ends about 2% lower than it otherwise would.
- **Signal codes** (S02, S19, ...) refer to the signal register (Section 0.E, Appendix D).
- **Decision numbers** (D-027, ...) refer to the decision log, `DECISIONS.md` (Appendix E). D-001 to D-017 belong to the owner's earlier analysis (D-007 is its rule to lag audience data 7 days); the log here starts at D-018.
- **Question numbers** (Q-003, ...) refer to the open questions for the principal investigator in `QUESTIONS_FOR_LOICK.md`.
- **The constitution** is `CONSTITUTION.md`, the rulebook for the research agents (what counts as a fair test, how data may be accessed, when to stop and ask). **The brief** is the owner's earlier price-modelling brief (`docs/context/`).
- **Corrections are shown, not hidden.** Where a later stage found an error in an earlier one, the earlier section says so in a dated note.
