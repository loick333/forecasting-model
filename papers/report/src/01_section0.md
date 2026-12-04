---

# Section 0. Introduction and pre-registration (Stage 0)

**Abstract.** This section states the question, describes the business it serves and sets out the research programme that answers it:
- seven stages, each closed by a gate;
- a sample design that keeps exploration and confirmation apart;
- a register of 27 candidate signals with their expected effects, approved before any relationship was examined (gate G0, 2026-11-29).

The pre-registration is what lets the later sections tell a real pattern from one found by searching.

## 0.A The question

The problem statement, as set by the principal investigator:

> **What data signals are statistically relevant to be turned into explainable mathematical models to understand the underlying reasons behind price changes in ticket prices?**

The programme reads it as three requirements (`RESEARCH_PROGRAMME.md`, section 1):
1. **Statistically relevant.** A signal counts only if three things hold:
   - it is significant after accounting for how many signals were tried;
   - it is economically material (large enough to matter against the cost of trading);
   - it is stable across time and market segments.
2. **Explainable mathematical models.** Parametric models whose every coefficient reads as one sentence: log-linear regressions, logit and probit models, panel vector autoregressions. Machine learning is out of scope.
3. **Underlying reasons.** Each result must name a mechanism (demand, supply, attention, the countdown to the show, competition between shows), not only a correlation.

The programme splits every result into two **tracks**:
- **Driver track:** what moves *together with* the price (explains, can't be traded on).
- **Forecast track:** what moves *before* it (could be acted on).

A signal can be a valid answer on the driver track while failing the forecast track.

## 0.B The business setting

The research serves a ticket broker (the "owner") who buys concert tickets and resells them.
- **Where he buys and sells:** he buys mainly on **AQ (Automatiq)**, a wholesale marketplace where brokers trade with each other, and resells on **retail** marketplaces where fans buy: Vivid Seats, StubHub, SeatGeek, Gametime and Ticketmaster resale.
- **What a resale costs:** the seller pays a fee of **6.8% of the sale price**. So a ticket bought and resold at once must sell about **7.3% above cost** to break even, and about **7.5%** if it is financed for a week. That is the hurdle any trading signal must clear.

**The words the rest of the report uses:**
- **Listing:** one seller's offer, e.g. "2 tickets, Section 104, Row F, $180 each".
- **Ask:** the price on a listing, what the seller wants.
- **Sale:** a listing that sold, at the price actually paid.
- **Section and row:** where the seat is. A section is an area of the venue (Floor 1, Section 333); a row is a line of seats within it. **General admission (GA)** tickets have no assigned seat, often standing on the floor near the stage.
- **The cheapest ask** (Ticker calls it the "floor" or "get-in" price): the lowest asking price for a show at a moment.
- **The median ask:** line up all asking prices for one show at one moment and take the middle one. **This is the price the research studies** (D-030). It is not any one ticket's price. Because it is a middle value, it moves when the mix of listings changes even if no seller changes a price: if the cheap tickets sell first, the median rises. This is the **composition effect**, and it matters for several results.
- **Days to show:** how many days before the concert a price is observed (0 is show day). A show's price path from on-sale to show day is its **lifecycle**.

## 0.C The research programme

Each stage ends at a **gate**:
- **Supervised** gates are signed by the principal investigator.
- **Unattended** gates pass on automated or referee checks.

At every stage, an independent referee (an agent that did not do the work) checks the numbers against the code's outputs and the claims against the evidence (Appendix F).

| Stage | What it does | Gate | Gate rule | Status |
|---|---|---|---|---|
| 0 Framing | Register the candidate signals, their mechanisms and expected signs; fix the thresholds | G0, supervised | Register and thresholds approved | Passed 2026-11-29 |
| 1 Data | Pull an immutable snapshot, check its quality, draw the sample split | G1, unattended | Quality checks pass; availability of every signal marked | Passed |
| 2 Identification | Explore the signals on the exploration half only | G2, unattended | Each candidate has a mechanism, expected sign and one base measure | Passed 2026-11-30 |
| 3 Hypothesis tests | One pre-committed test per signal on all artists, corrected for multiple testing | G3, supervised | Significant after correction, expected sign, material | Passed 2026-12-04 |
| 4 Features | Turn passing signals into clean, non-redundant, point-in-time model inputs | G4, unattended | Point-in-time and embargo tests pass, VIF ≤ 10, traceable | Passed 2026-12-04 |
| 5 In-sample models | The smallest explainable model, fitted walk-forward | G5, supervised | Stable signs, diagnostics pass, ≤ 12 regressors | Next |
| 6 Out-of-sample | Score the model once on the locked holdout | G6, the PI only | Beats the benchmarks (forecast) or holds (driver) | Not started |
| 7 Robustness and forward test | Decay, stability, tradability; commit forecasts before outcomes arrive | G7, supervised | Synthesis approved | Not started |

## 0.D How the data is split, and the fair test (the "sample design")

This is not sampling to save effort: all the data is used. It is a **split**, to keep the data that is used to find patterns apart from the data used to check them. Exploring data to find signals and then testing them on the same data guarantees false discoveries: with enough ideas tried, some will fit by luck. So the data is split once, before any relationship is computed (`research/SAMPLE_SPLIT.md`):
1. **By artist, into two halves,** stratified by venue size and country, because shows by the same artist share demand shocks:
   - the **exploration half (X)**, used in Stage 2 to look for patterns;
   - the **confirmation half (K)**, kept aside.
2. **A locked holdout in time (HO-001):** everything after the cutoff of 2026-11-29. It is opened once, at Stage 6, by the principal investigator only.
3. **A prospective forward test** (Stage 7): forecasts committed to the repository before their outcomes are known.

**Which signals are tested where:**
- **Pre-registered signals** (written down before the data arrived) are tested on both halves (X+K).
- **Data-found signals** (proposed after seeing the data) are tested on K only, at a stricter bar (|t| ≥ 3).
- **Signals seen by an earlier run.** The owner's earlier analysis of 2026-11-22 had already examined three of them (Spotify listener growth, falling supply, mean reversion) on data that covers every artist. K cannot confirm those; only the holdout or the forward test can.

**The fair test** (constitution, section 4):
- forecasts are scored walk-forward;
- training uses only outcomes realized by the forecast date (the **embargo**);
- every model is compared with "no change" and with the average price path for the show's point in its lifecycle, on the same rows.

## 0.E The signal register

The register (`research/SIGNAL_REGISTER.md`; full table in Appendix D) lists 27 candidate signals. Each has a family, a hypothesis, a mechanism, an expected sign, a base measure and a source:
- **the owner's hunches,** from calls on 2026-11-21 and 2026-11-22: Spotify growth, venue size, added dates, seat quality, hit songs;
- **economic theory:** the lifecycle, supply, attention, competition between shows;
- **the earlier run.**

**What G0 fixed (2026-11-29, D-029 to D-032):**
- **Horizons:** 1 day and 1 week, with 2 weeks secondary. A 1-month horizon was dropped because the history cannot test it fairly (Section 1.E).
- **Price target:** the change in the log of the Vivid Seats median ask before fees, between two dates, always from the same Ticker product (Section 1.D).
- **Materiality:** a one-standard-deviation move in a signal must shift the expected price change by at least **0.25 points**, or the probability of clearing break-even by at least 1 point.
- **Three further signals** (S25 to S27), proposed after the data structure was seen, are held to the data-found standard.

## 0.F Related literature

- **Resale markets** are a standard setting for perishable goods:
  - Courty (2003) sets out the economics of ticket resale: underpriced primary sales, broker arbitrage and the timing of demand;
  - Leslie and Sorensen (2014) estimate the welfare effects of resale in concert markets;
  - Sweeting (2012) finds that sellers of Major League Baseball tickets cut prices as the game approaches, consistent with a declining option value of waiting to sell. That is the lifecycle every test here controls for.
- **Seat differences** are handled with hedonic methods (Rosen 1974), with the composition problem familiar from house-price indices (Eurostat 2013).
- **Short-horizon price reversal** in financial markets (Jegadeesh 1990; Lehmann 1990), often read as temporary liquidity pressure (Grossman and Miller 1988), is the analogue of signal S18.
- **The statistical standards follow** Petersen (2009) and Cameron, Gelbach and Miller (2011) for clustered errors, Driscoll and Kraay (1998) for dependence within dates, Benjamini and Hochberg (1995) for multiple testing, and Harvey, Liu and Zhu (2016) for the stricter bar on data-found signals.
