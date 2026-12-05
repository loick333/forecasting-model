# Research Programme: what drives resale ticket prices?

**Status:** v1.0, 2026-11-29. Set up by Loick; governed by `CONSTITUTION.md`.
**Applies to:** every research item and paper produced under this programme.

---

## 1. Problem statement

> **What data signals are statistically relevant to be turned into explainable mathematical models that explain the underlying reasons behind changes in resale ticket prices?**

### 1.1 What the question asks
It asks for three things, and the programme answers each one:
1. **Which signals are relevant.** A signal is relevant only if it is *statistically* significant after accounting for how many signals were tried, *economically* material (big enough to matter against the roughly 7.5% weekly break-even hurdle), and *stable* across time and market segments.
2. **Explainable mathematical models.** These are parametric models whose every coefficient reads as one sentence: log-linear regressions, logit and probit models, and panel VARs. Machine learning is out of scope (constitution, principle 1).
3. **The underlying reasons.** The answer must name a mechanism (demand, supply, attention, the lifecycle, competition between dates), not just report a correlation.

### 1.2 Two tracks
"Explaining" a price change and "forecasting" one are different questions. The prior run showed the difference matters: some signals explain price moves in sample but forecast nothing beyond "no change". So every signal is tested on two tracks, and every result says which track it belongs to.

| | **Driver track** | **Forecast track** |
|---|---|---|
| Question | What moves *together with* price changes? | What *predicts* the next price change? |
| Timing of signals | The same window as the price change, but never later | Known at the forecast origin, under point-in-time rules |
| What it's good for | Understanding the mechanism | Acting on it (deciding what to buy) |
| Out-of-sample test | The relationship holds on new periods and events: same sign, magnitude within its confidence interval | Beats "no change" and the lifecycle curve out of sample (constitution 4.1) |
| Label in every table | "driver (not tradable)" | "forecast" |

A signal that passes the driver track but fails the forecast track is still a valid answer to the problem statement. It explains the price, it just arrives too late to trade on.

### 1.3 Sub-questions
- **Q1.** Which signal families (audience, attention, supply, market microstructure, primary market, calendar and venue, added dates, wholesale) carry information about price changes beyond the lifecycle curve?
- **Q2.** Do the owner's hunches (H1 to H17) hold, and how big are their effects?
- **Q3.** How fast does each signal's information decay: is it reflected the same day, within a week, or within a month?
- **Q4.** Do the relationships differ by venue tier, country, seat type and stage of the lifecycle?
- **Q5.** What is the smallest explainable model that captures most of what the relevant signals explain?

---

## 2. The Research Unit

| Role | Who | Does |
|---|---|---|
| **Principal investigator (PI)** | Loick | Sets the questions, signs off supervised gates, opens holdouts, approves papers for release to the team |
| **Lead researcher** | The main Claude Code session for a stage | Owns the stage's `PLAN.md`, the register entries and the paper draft |
| **Data engineer** | Subagent | Stage 1: ingestion, manifests, data checks |
| **Signal analyst** | Subagent | Stages 2 and 3: exploration and hypothesis tests |
| **Econometrician** | Subagent | Stages 4 to 6: features and models |
| **Referee** | A fresh agent that didn't write the work | Writes a referee report at every gate (template: `docs/templates/REFEREE_REPORT.md`) |
| **Readers** | Loick and the team (the owner, Mathieu) | Read the working papers; the non-technical summary at the top of each is written for them |

Authority and agent rules are in constitution sections 1, 6 and 10.

---

## 3. Sample design: three samples, set once, before any analysis

Exploring the data to find signals, and then testing those signals on the same data, guarantees false discoveries. So the data is split once, at the start, and the split is committed before anyone looks at the data.

1. **Development window:** all data up to a cutoff date *C*, fixed when the first snapshot is ingested. Inside it, the **artists** are split at random (fixed seed, stratified by venue tier and country) into two halves:
   - the **exploration set (X)**, 50% of artists, used in Stage 2 to look for signals;
   - the **confirmation set (K)**, the other 50%, used in Stage 3 to test the signals found on X.

   The split is by artist, not by event, because shows by the same artist share demand shocks.
2. **Locked holdout (HO-001):** everything after *C*, in time. It is opened once, at Stage 6, and only with Loick's go-ahead (constitution 4.3).
3. **Prospective forward test:** after the model is frozen, predictions are committed to git *before* outcomes arrive and are scored as new deliveries land (Stage 7). This is the programme's version of paper trading.

**Which hypotheses need which sample:**
- **Pre-specified hypotheses** (the owner's hunches and theory, registered before the data arrives) are tested on the whole development window (X + K).
- **Data-found signals** (found in Stage 2) are tested on K only.
- **Signals the prior run already saw** (mean reversion, falling supply, Spotify listener growth) were found on data that overlaps the development window. K can't confirm them, because the prior run saw every artist. They can only be confirmed on the time holdout or in the forward test.

The split is recorded in `research/SAMPLE_SPLIT.md` (seed, artist lists, commit hash) and never changed. Changing it would need a new holdout.

---

## 4. The pipeline

Every stage has the same parts: **inputs → work → outputs → gate**. At a gate, the referee writes a report, and the gate's autonomy level (constitution 7.6) decides whether Loick must sign off. A signal that fails a gate isn't deleted: its status in the register changes to `rejected at Gx`, with the reason. Negative results are results.

### Stage 0. Framing and pre-registration (added before your Stage 1)
- **Why first:** the article's first stage is hypothesis formation, before any data mining ("pure data mining without a hypothesis produces signals that fail in live trading"). This is the only point at which hypotheses can be registered before anyone has seen the data.
- **Work:** seed the signal register (`research/SIGNAL_REGISTER.md`) with every candidate signal, its hypothesis, mechanism, expected sign and source (owner, theory, prior run). Write the sample-split procedure. Fix the materiality thresholds (section 5).
- **Output:** the register, committed. Plus `research/SAMPLE_SPLIT.md` with its procedure (the split itself is drawn in Stage 1, when the artist list exists).
- **Gate G0 (supervised):** Loick approves the register and the thresholds.

### Stage 1. Data pull and quality control (your Stage 1)
- **Inputs:** deliveries in `data/inbox/`.
- **Work:** ingest each delivery as an immutable snapshot with a manifest (constitution 8.2). Run the quality checks: coverage over time, duplicates, currency and time zones, stale event status, missing days, collection mode (backfill vs live, prior-run D-006), join rates between sources, and the point-in-time status of every signal (does it have a collection timestamp?). Draw the X/K split and fix the cutoff *C*.
- **Output:** a data dictionary (`docs/DATA_DICTIONARY.md`), a coverage table for every signal in the register, and the committed sample split. These feed **Working Paper 1**.
- **Gate G1 (unattended; automated checks):** the manifest hashes match, the checks pass, and every register signal is marked *available*, *partial* (with its coverage) or *unavailable*. Unavailable signals are parked with the reason.

### Stage 2. Signal identification (your Stage 2, on the exploration set only)
- **Work, on X only:**
  - stylized facts: the lifecycle curve, volatility by days to show, the ask-to-trade gap;
  - for every available signal, its univariate relationship with subsequent price changes: rank correlation per week (the article's information coefficient), quintile spreads, binned plots;
  - correlations between signals, and PCA as a diagnostic only, to find redundant signals and signal families (brief, audit item 16);
  - decay profiles: the same relationship at lags of 0, 1, 7, 14 and 28 days.
- **Rule:** a new candidate found here enters the register only with a written mechanism. No mechanism, no candidate.
- **Output:** an exploration report; new register entries marked `source: data-found`; the list of hypotheses that go to Stage 3. These feed **Working Paper 1** (stylized facts) and **Working Paper 2** (candidates).
- **Gate G2 (unattended):** every candidate going to Stage 3 has a mechanism, an expected sign and a single pre-specified **base measure** (e.g. 4-week log growth, lagged 7 days). The base measure is committed before Stage 3 runs.

### Stage 3. Hypothesis testing (your Stage 3)
- **Work:** one test per hypothesis, with the base measure fixed at G2:
  - a panel regression of the price change on the signal, controlling for the lifecycle (days-to-show buckets), venue tier and month;
  - clustered standard errors (by artist, and two-way by artist and week; the most conservative is the headline);
  - run on both tracks.
  - Pre-specified hypotheses run on X + K; data-found ones on K only (section 3).
- **Multiple testing** (the article doesn't mention it, but it matters here because many signals are tested at once):
  - Pre-specified family: Benjamini-Hochberg false discovery rate at q = 0.10.
  - Data-found signals: |t| ≥ 3.0 (Harvey, Liu and Zhu 2016), **and** the same sign on K at p < 0.05.
  - Every test counts as a trial in `research/TRIALS.md`, including the ones that failed.
- **Output:** a test table: hypothesis, track, coefficient, plain-English effect, SE, p-value, adjusted p-value, verdict. This is **Working Paper 2**.
- **Gate G3 (supervised):** a signal passes only if it is statistically significant (after adjustment), has the expected sign (or a documented reason the sign flipped), and is **material** (section 5). Loick signs off the list of signals that pass.

### Stage 4. Feature engineering (your Stage 4)
- **Why after testing:** Stage 3 tests the idea in its simplest, pre-committed form. Stage 4 then turns the survivors into good model inputs. Testing many feature variants first would be data mining under another name.
- **Work, only on signals that passed G3** (the article's practices, adapted):
  - **Normalize:** standardize each signal within its days-to-show bucket and calendar week, so it doesn't secretly encode the lifecycle or a market-wide move.
  - **Neutralize:** regress the signal on the lifecycle, the market factor and venue tier, and keep the residual. This tests whether the signal is just a known factor in disguise (the article's factor neutralization).
  - **Smooth and difference:** trailing windows and growth rates. For each signal, its decay profile from Stage 2 picks a small set of lags.
  - **Autoregressive variants of S18** (D-039), if S18 passes G3: the median's own log change over the last 1, 7 and 14 days entered together (an AR(p) form), and the median's level against its own trailing 4-week average. Every variant counts as a trial.
  - **Combine:** build family indices where signals are redundant (e.g. an equal-weight audience-base index, prior-run D-012).
  - **Interact:** only where a hypothesis says so (e.g. growth × venue tier, H6).
- **Output:** a feature catalogue (definition, formula, point-in-time rule, hypothesis ID, coverage). Every variant counts as a trial.
- **Gate G4 (unattended; automated checks):** point-in-time and embargo tests pass, VIF ≤ 10, and every feature traces to a hypothesis that passed G3.

### Stage 5. In-sample modelling (your Stage 5)
- **Work:** build the smallest explainable model on the development window:
  - Model A2 (log-change regression), Model B (logit/probit), Model C (panel VAR) where the data allow, following the brief;
  - start from the lifecycle-only model and add signal families one at a time; a family stays only if it improves BIC and keeps a stable sign;
  - check coefficient stability in rolling and expanding windows;
  - run the diagnostics in brief section 7 (serial correlation, heteroskedasticity, stationarity);
  - for the forecast track, run the article's checks: rank correlation and its consistency over time, quintile spreads, and the economic test after the 6.8% fee with the median trade shown.
- **Output:** model cards (brief section 12.2), with a plain-English reading of every coefficient. These feed **Working Paper 3**.
- **Gate G5 (supervised):** each kept coefficient has the same sign in at least 80% of estimation windows and passes its diagnostics, and the model has at most 12 regressors.

### Stage 6. Out-of-sample testing (your Stage 6)
- **Work:** walk-forward evaluation over the development window (constitution 4.1). Then, **once**, the locked holdout HO-001.
  - Forecast track: beat "no change", the lifecycle curve **and an autoregressive benchmark** (each show's own past changes at 1, 7 and 14 days, with the lifecycle buckets; D-039) on the same rows; Diebold-Mariano test; block-bootstrap win share. With more than 3 competing models, also run Hansen's (2005) test for superior predictive ability, so that picking the best model doesn't count as evidence.
  - Driver track: the coefficients estimated on development keep their sign on the holdout, and each holdout estimate falls within the development confidence interval.
- **The article's 5 to 10 years can't be had here.** The data spans about a year. The substitute is to report results by segment (venue tier, country, lifecycle stage, collection mode, season), and to say plainly that the evidence covers about one year of market conditions.
- **Output:** **Working Paper 3**, with in-sample and out-of-sample results side by side.
- **Gate G6 (Loick only):** Loick opens the holdout. Then the referee checks that the forecast track beats its benchmarks (DM p < 0.05, or a bootstrap win share ≥ 0.90), or that the driver track's relationships held.

### Stage 7. Robustness and forward test (added after your Stage 6)
- **Why:** the article says passing out of sample is "necessary... but it is not sufficient". Its post-validation filters translate as follows:
  - **Decay:** the useful life of each signal (from Stage 2 and the out-of-sample results).
  - **Incremental value:** does the signal add anything beyond the signals already accepted (the article's correlation with the existing library)?
  - **Regime stability:** results by segment and by collection mode.
  - **Tradability:** does the forecast-track signal still work where the owner actually trades (on-sale week, AQ entry)? This replaces the article's capacity analysis.
  - **Forward test:** each week, commit predictions before outcomes arrive, and score them as deliveries land.
  - **Daily ranking (the operational goal, D-039):** each morning, after the day's data delivery, score every live show with the frozen model and commit a ranked list of expected price changes, and of the probability of clearing break-even, before the outcomes are known. The forward test is this ranking, scored. It starts in shadow mode (logged, not acted on) and is used for buying only after G7. Its target (buy price vs sell price) is Q-011.
- **Output:** **Working Paper 4**, then the **Synthesis paper**, which answers the problem statement.
- **Gate G7 (supervised):** Loick approves the Synthesis for release to the team.

### Gates at a glance
| Gate | After stage | Autonomy level | Pass rule (short) |
|---|---|---|---|
| G0 | 0 Framing | Supervised | Register and thresholds approved |
| G1 | 1 Data | Unattended | Manifests and quality checks pass; availability marked |
| G2 | 2 Identification | Unattended | Mechanism, expected sign and base measure committed per candidate |
| G3 | 3 Hypothesis tests | Supervised | Significant after adjustment, expected sign, material |
| G4 | 4 Features | Unattended | Point-in-time tests pass, VIF ≤ 10, traceable |
| G5 | 5 In-sample | Supervised | Stable signs, diagnostics pass, ≤ 12 regressors |
| G6 | 6 Out-of-sample | Loick only (opens the holdout) | Beats benchmarks (forecast track) or holds (driver track) |
| G7 | 7 Robustness | Supervised | Synthesis approved for the team |

---

## 5. Statistical standards (defaults; changing one is a logged decision)

| Standard | Default | Source |
|---|---|---|
| Standard errors | Cluster by artist; two-way by artist and week, or Driscoll-Kraay; the most conservative is the headline | Cameron, Gelbach and Miller (2011); Driscoll and Kraay (1998) |
| Multiple testing, pre-specified family | Benjamini-Hochberg FDR, q = 0.10 | Benjamini and Hochberg (1995) |
| Multiple testing, data-found signals | \|t\| ≥ 3.0, and replicated on K | Harvey, Liu and Zhu (2016) |
| Materiality | A one-standard-deviation move in the signal shifts the expected log price change by at least 0.25 percentage points (about 1/30 of the break-even hurdle), or the probability of clearing break-even by at least 1 point. The same bar applies at 1 day, 1 week and 2 weeks | Loick, at G0 (D-031) |
| Model comparison vs benchmark | Diebold-Mariano with HAC variance; Hansen's SPA test when there are more than 3 models | Diebold and Mariano (1995); Hansen (2005) |
| Economic-test performance after many trials | Report the number of trials; deflate the reported performance for it | Bailey and López de Prado (2014) |
| Coefficient stability | Same sign in at least 80% of estimation windows | Programme default |
| Every trial counted | `research/TRIALS.md`: every specification, feature variant and test, with its result | Constitution 4.1 |

---

## 6. Publications: one research report, by stage (D-052)

From 2026-12-04, the research is written up as **one report**, `papers/report/report.md`. It replaces the working-paper series as the document to read. Its structure, at Loick's request:
- an **abstract for the whole report**, then a plain-language **summary for the team**;
- **one section per stage**, numbered by stage (Section 1 = Stage 1, and so on). Each opens with **its own abstract**, then lettered subsections (1.A, 1.B ...);
- **descriptive data sources**: vendor, website, what each table holds, granularity, history and quirks;
- **appendices**: a glossary, **pictures of what each table looks like**, the table inventory, the signal register, decisions and trials, the review history, and reproducibility.

**How it is built.** The report is assembled by `scripts/build_report.py` from section sources in `papers/report/src/`. Tables are copied from the stage outputs and verified papers by placeholders, never retyped. The table pictures and figures come from `scripts/table_pictures.py` and `scripts/report_figures.py`. Each new stage adds a section (and updates the front abstract and summary), and a referee report comes with every version.

**The working papers** (`papers/WP-1-data`, `WP-2-tests`, `WP-3-models`) stay as the record of how each stage was reviewed, with their referee reports and responses.
- **Versions:** v0.x are drafts, and **v1.0 is the version Loick signs off** for the team.
- **Format:** Markdown with LaTeX equations (GitHub renders them), exportable to the vault or to PDF on request.

---|---|---|---|
| **WP-1** | The resale ticket market in the Bas-Canada data: sources, coverage and stylized facts | 1, 2 | What the data can and can't tell us; the lifecycle, volatility and the ask-to-trade gap |
| **WP-2** | Which signals move resale prices? Pre-registered hypothesis tests | 2, 3 | Q1, Q2 |
| **WP-3** | Explainable models of resale price changes: in-sample and out-of-sample evidence | 4, 5, 6 | Q3, Q4, Q5 |
| **WP-4** | Robustness, decay and a prospective forward test | 7 | Whether the answer holds up |
| **Synthesis** | What drives resale ticket prices: answer to the problem statement | all | The problem statement, in two pages, for the team |

- **Location:** `papers/WP-<n>-<slug>/paper.md`, with `referee-v<x>.md` next to it.
- **Versions:** v0.x are drafts, and **v1.0 is the version Loick signs off** for the team.
- **Format:** Markdown with LaTeX equations (GitHub renders them), so papers read well in the repo and can be exported to the vault or to PDF on request.

---

## 7. How this maps to research items

Each stage runs as one or more research items (constitution 3), numbered in order: `research/001-framing`, `research/002-data-pull`, `research/003-signal-identification`, and so on. The live status of each item is in `docs/STATUS.md`.

---

## 8. References (for this programme; the brief and primer list the rest)
- Bailey, D. H. and López de Prado, M. (2014). The deflated Sharpe ratio: correcting for selection bias, backtest overfitting and non-normality. *Journal of Portfolio Management*, 40(5).
- Benjamini, Y. and Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society B*, 57(1).
- Hansen, P. R. (2005). A test for superior predictive ability. *Journal of Business and Economic Statistics*, 23(4).
- Harvey, C. R., Liu, Y. and Zhu, H. (2016). ... and the cross-section of expected returns. *Review of Financial Studies*, 29(1).
- Quant Enthusiasts (2026). How quant hedge funds actually build and vet trading signals. Substack, 13 April 2026. https://youngandcalculated.substack.com/p/how-quant-hedge-funds-actually-build (a secondary source: its process shaped this pipeline; its unsourced firm-level figures are not relied on).
- White, H. (2000). A reality check for data snooping. *Econometrica*, 68(5).
