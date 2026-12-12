# Resale ticket prices: what we built, what we tested, what comes next

**Handover report, 12 December 2026.** Written for readers who are not modellers. Every term is explained the first time it appears, and again in the glossary (Appendix A).
**Principal investigator:** Loick. **Work done by:** Claude Code research sessions, under the rules in `CONSTITUTION.md`, from 21 November to 6 December 2026.
**Repository:** `loick333/forecasting-model`. The technical entry point is `README.md`. This report is the plain-language account of everything done.

---

## Contents
1. [The outcome: the model we have](#1-the-outcome-the-model-we-have)
2. [The models we tested](#2-the-models-we-tested)
3. [How we chose the inputs (from 40+ ideas down to 2)](#3-how-we-chose-the-inputs-from-40-ideas-down-to-2)
4. [Tests on past data (back-tests)](#4-tests-on-past-data-back-tests)
5. [Tests going forward (on data the model has never seen)](#5-tests-going-forward-on-data-the-model-has-never-seen)
6. [Next steps](#6-next-steps)
7. [Risks](#7-risks)
- [Appendix A. Glossary](#appendix-a-glossary)
- [Appendix B. Every signal we tested, and what happened to it](#appendix-b-every-signal-we-tested-and-what-happened-to-it)
- [Appendix C. Data sources](#appendix-c-data-sources)
- [Appendix D. Where to find things](#appendix-d-where-to-find-things)

---

## 1. The outcome: the model we have

### 1.1 In one paragraph
We have a **simple, tested formula that predicts whether the price tickets actually sell for will go up or down over the next week**, show by show. It uses only two pieces of market information: whether the number of tickets listed for a show is shrinking or growing, and whether last week's sales happened close to the cheapest ticket on offer or well above it. On seven months of past data it never saw, it sorted shows well: the fifth it expected to rise most rose 3.6% on average the next week, and the fifth it expected to fall most fell 6.0%. **But on its own it does not make money as a buy signal**, because when you buy you pay the seller's asking price, which sits above what tickets sell for, and the typical rise is smaller than the roughly 7.5% that fees cost. Its real uses today are (1) **telling us what not to hold**, (2) **deciding when to sell** tickets we already own, and (3) combined with a "is this ticket cheap for its section?" check, a buy filter that made money in a first, very short test.

![1-week formula by prediction fifth](docs/handover/fig_fifths_1w.png)

*How to read the chart: every week, all shows were sorted by the formula's prediction into five equal groups. The bars show what actually happened to sale prices the next week in each group. The formula ranks shows correctly (the bars rise from left to right), but even the best group sits well below the dashed break-even line.*

### 1.2 What exactly it predicts
- **The thing predicted:** the change in the **average sale price of the same seats** over the next 7 days, compared with the past 7 days.
  - **"Sale price"** means what a buyer actually paid, taken from DataIQ's record of completed sales across marketplaces (StubHub, Vivid Seats, SeatGeek, Ticketmaster resale and others). It is not an asking price.
  - **"Same seats"** means we compare like with like: the same show, the same section and the same marketplace, before and after. *Example: if section 102 at a show sold for $150 on average last week and sells for $165 next week, that section's change is +10%. Sales in the cheap 400s do not get mixed in.*
- **The name of the model:** `frozen-v1`. "Frozen" means its numbers were fixed on 5 December 2026 and are not changed, so that it can be tested honestly going forward.
- **A second, daily version** exists (1 day ahead, using only the second input). It passes our rules but only just, so it is shown as "informational" and is not used to make decisions.

### 1.3 The formula, in plain words
> **Predicted change next week** = a starting value for how far away the show is
> **minus 2.3 points** for each "typical move" by which listings grew faster than at similar shows,
> **minus 1.5 points** for each "typical move" by which last week's sales sat further above the cheapest ask than at similar shows.

Three ideas need explaining:
1. **"Similar shows"**: on each day, a show is compared only with shows at the same stage of their countdown (for example, all shows 31 to 60 days away). This removes the fact that prices naturally drift as a show approaches, and any move of the whole market that day.
2. **"Typical move"** (statisticians call it one standard deviation): the size of a normal difference between shows. *Example: if listings typically grow 5% a week and a normal difference between shows is 10 points, a show whose listings fell 5% is one typical move below average.* It lets us compare inputs measured in different units.
3. **The starting value** depends only on days to the show: about -1.9% for shows 15 to 30 days away, about 0% for 31 to 60 days, about +0.7% for 61 to 180 days, about -1.0% beyond 180 days.

**Worked example.** A show 75 days away. Its listings shrank by one typical move more than similar shows, and last week its tickets sold close to the cheapest ask (one typical move below similar shows). Prediction: +0.7% (starting value) + 2.3 + 1.5 = **about +4.5% next week**.

**The two inputs, and why they make sense:**
| Input | Code | What it measures | Direction | Why it makes economic sense |
|---|---|---|---|---|
| Listing change | R5 | Change in the number of tickets listed on SeatGeek over the past week | Fewer listings, higher prices next week | Less supply for the same buyers. A later test (Section 4.6) showed the mechanism: where listings shrink, sellers **cut their prices less**. |
| Sales against the cheapest ask | P19 | How far last week's typical sale price sat above today's cheapest asking price | Sales close to the cheapest ask, higher prices next week | When buyers are taking the cheapest tickets, cheap supply is running out, so the next sales happen higher up. When sales sit far above the cheapest ask, there is still cheap stock to fall back on. Normally sales sit about 35% to 40% above the cheapest ask. |

A **companion model** (`Model B`, a "logit") gives the **chance that the rise beats 7.5%**, using the same two inputs.

### 1.4 How it is used every day (the rule)
Each morning a job scores every live show and gives one of five labels (`rule-v1`, in `src/rules.py`):
| Label | When | Meaning |
|---|---|---|
| **Buy candidate** | Predicted rise above 7.5%, or a better-than-even chance of beating 7.5% | Worth a look. Not a profit promise (see 4.4). |
| **Watch** | Top fifth of the day's predictions, below 7.5% | Expected to rise, not enough to pay for a trade |
| **Avoid** | Bottom fifth | Expected to fall: don't buy, consider selling |
| **Neutral** | Everything else with a view | No signal either way |
| **No view** | Fewer than 5 sales last week, under 15 days to the show, or missing data | The model was never tested on such shows, so it says nothing |

**The exit rule for tickets held:** check every 7 days; **hold while the predicted next-week change is above zero, sell the first time it isn't**, and always sell at least a week before the show.

**On the first live run (4 December 2026)**, 6,155 live shows were scored: 15 buy candidates, 254 watch, 269 avoid, 805 neutral, and **4,812 "no view" (78%)**, mostly because they had fewer than 5 sales in the past week. All 15 buy candidates had unusual inputs, beyond what the model saw in 99% of its training data, so their predicted sizes deserve caution.

### 1.5 What it does not do
- It does **not** say which specific ticket or section to buy. It works at the level of the whole show.
- It does **not** promise profit on a purchase. It predicts sale prices; you buy at asking prices.
- It has **not yet passed its final exam** (the "holdout", Section 5.2), which needs a few more weeks of data.
- It says nothing about the roughly 78% of shows with thin trading, nor about the last two weeks before a show.

---

## 2. The models we tested

A **model** here is any rule that turns information known today into a prediction for later. We tested them against each other on the same data, always on periods the model had not been built on. The table lists them in the order they were tried.

| # | Model | What it is, in plain words | Verdict |
|---|---|---|---|
| 0 | **The earlier analysis** (company agent, 22 Nov, before this programme) | Regressions and a price-countdown curve on asking prices | **Nothing beat "no change"** at 1 week or 1 month. This is why the programme was set up with stricter rules. |
| 1 | **"No change"** (benchmark) | Next week's price = this week's price | The bar every model must clear. Surprisingly hard to beat. |
| 2 | **Countdown curve** (benchmark, "lifecycle") | Prices move by the average amount for shows this far from the date | No better than "no change" |
| 3 | **Own past** (benchmark, "autoregressive") | Next week's move is predicted from the show's own recent moves | No better than "no change" |
| 4 | **One-signal tests** (Stage 3) | Each idea tested alone: does it predict the move of the typical asking price? 55 tests. | 6 ideas passed (Section 3). Diagnostic, not a forecasting tool. |
| 5 | **Ask-to-sale rules** (Stage 2 rerun) | Can a change in asking prices stand in for a change in sale prices? | Only about **half** of an ask change shows up in sale prices. This led to switching to sale prices (Section 3.4). |
| 6 | **Formula A2, 1 week** (linear regression) | The formula in Section 1.3 | **Kept.** Beats all three benchmarks on unseen months, and passes a stricter test that corrects for having tried several models. |
| 7 | **Formula A2, 1 day** | Same idea, one day ahead, one input (P19) | Passes, but barely (1.9% lower error). Shown as informational only. |
| 8 | **Model B** (logit), 1 week and 1 day | Chance that the rise beats 7.5% | **1 week kept** (beats the base rate). 1 day: worse than the base rate. |
| 9 | **Section model** | Predicts which sections of a show beat the show, from how a section is priced against the same section at the same venue for other artists ("comparables") | **Dropped.** A real effect (passed Stage 3) but too small to predict with on unseen months. |
| 10 | **Machine learning** (gradient-boosted trees, as a challenger) | A flexible "black box" given all eight market signals plus days to show | **Adds nothing.** Worse than "no change" at 1 day, no better than the formula at 1 week. It ranks shows about as well but predicts sizes too large, so it would trigger too many trades. |
| 11 | **On-sale base rates** (for the Eagles, P!NK, Ella Langley) | For brand-new on-sales: what similar on-sales did in their first weeks | Predictions committed 5 Dec, **not yet scored** (Section 5.3). |
| 12 | **Trading rules on top of the formula** | Entry, exit and paying-the-ask rules; a section "fair value" filter | Covered in Section 4. |

**Why a simple formula and not machine learning?** Two reasons. First, the programme's rule is that every number in a model must read as one sentence a buyer can check ("fewer listings, higher prices"). Second, we tested a machine-learning challenger anyway, on exactly the same data, and it did not do better. The tree model leaned on the same market facts (asks lead, sales follow) but turned them into worse predictions.

**How "beats" was decided** (fixed before any result, never adjusted afterwards):
- **Walk-forward:** each month from May to November 2026 was predicted by a model built only on data before it, as if we had been running it live.
- **Error:** the average squared gap between prediction and outcome ("mean squared error"). Lower is better.
- **Two significance checks:** a Diebold-Mariano test (is the gap in errors bigger than chance?) and a bootstrap win share (re-draw the weeks 2,000 times: in what share of draws does the model win?). A model beats a benchmark if p < 0.05 or the win share is at least 0.90.
- **A correction for trying many models** (Hansen's SPA test): picking the best of several models is itself a source of luck, so the winner must pass this too. The 1-week formula did (p 0.005); the 1-day did not (p 0.24).

**Scores on unseen months** (mean squared error x 1,000; lower is better):
| | No change | Countdown | Own past | **Formula** | Machine learning |
|---|---|---|---|---|---|
| 1 day | 17.95 | 17.98 | 17.88 | **17.61** | 18.61 |
| 1 week | 16.51 | 16.60 | 16.61 | **15.61** | 16.49 |

The formula's ranking quality: a rank correlation of 0.30 between prediction and outcome, **positive in 100% of weeks**. (A rank correlation of 0 means no relation; 1 means it sorts shows perfectly.)

---

## 3. How we chose the inputs (from 40+ ideas down to 2)

### 3.1 The method, and why it matters
The main danger in this kind of research is **finding patterns that are just luck**. If you try 40 ideas on the same data, a few will look good by chance. So the programme used three protections, borrowed from medical trials:
1. **Write the ideas down first** ("pre-registration"). Every idea, the direction we expected and how we would measure it were locked and approved by Loick (gate G0, 29 Nov) before any price relationship was looked at.
2. **Split the artists in two, at random.** One half ("exploration") is used to look around. The other half ("confirmation") is used once, to confirm. An idea only passes if it holds on artists nobody had studied.
3. **Correct for the number of tests** (Benjamini-Hochberg). The more ideas tested at once, the stronger each must be to count.

Every test run, including the failures, is logged in `research/TRIALS.md` (about 1,200 entries). Nothing is deleted.

### 3.2 Where the ideas came from
| Source | Examples |
|---|---|
| **The owner's hunches** (call of 21 Nov) | Spotify growth, venue size, general admission, seat quality, added dates, hit songs |
| **Economics** | Supply (more listings, lower prices), the countdown to a perishable show, competing shows in the same city |
| **The earlier analysis** | Price reversal, falling supply, Spotify growth (these could only be confirmed on new data, since they had already been seen) |
| **The data itself** (held to a stricter bar) | Time to sell, price cuts, sales pace, real-estate style measures on sales |

### 3.3 Round 1: asking prices (Stages 0 to 4, 29 Nov to 4 Dec)
The first target was the **typical (median) asking price on Vivid Seats**, the only daily price available at first.
- **27 ideas registered** (S01 to S27), in families: audience (Spotify, followers), attention (Wikipedia, Google), supply (listings), market (price gap, momentum, sales volume), venue, calendar, seat, wholesale.
- **4 had no data** and were parked (added dates, hit songs, collaborations, seller concentration). **6 more had too little history** to test (status changes, face value, the wholesale discount, months, local Spotify listeners, price cuts).
- **55 formal tests; 6 ideas passed:**
  - **The gap between the typical ask and the cheapest ask** (S19): the most robust result. A wide gap predicts the typical ask falls, about 2 points per typical move.
  - **Spotify listener growth** (S02): slightly higher prices (+0.5 points).
  - **Price reversal** (S18): recent rises partly reverse (borderline).
  - **Listings and followers growing in the same week** (dS06, dS03): they move with prices but arrive too late to trade on ("drivers").
  - **General admission tickets** sell for much more than the day's typical sale (S14, a price level, not a change).
- **What failed:** Wikipedia views, Google searches, follower counts, venue size, weekend shows, country, competing shows in the same city, time to sell. And completed-sales volume (S20), after an automated test caught that it accidentally used future information (fixed and then rejected, decision D-049).
- **Stage 4** turned the survivors into **32 measured variants** and fixed a **default set of 8** by rule before any result.

### 3.4 The turning point: asking prices are not sale prices
On 5 December Loick raised the key point: **an asking price is not a sale**. We checked it on 1,987 one-week cases:
- when the asking price moves, the price tickets actually sell for moves **only about half as much**;
- sales sit at about **0.67 times the typical ask** and **1.41 times the cheapest ask**.

So a model of asking prices answers the wrong question. Loick decided (D-057) to **restart the tests on actual sale prices of the same seats**, using a new data source, DataIQ, which records completed sales across marketplaces (689,825 sales with section and zone before the cutoff). Fresh artists were drawn for a new confirmation half.

### 3.5 Round 2: sale prices (study 007, 5 Dec)
**3 new data-found ideas** (from DataIQ) were tested first: the SeatGeek gap, the TicketNetwork gap and the sales pace. **None passed.** Sales pace was strong in exploration but not confirmed, so it waits for the forward test.

Then **12 ideas were rebuilt on sale prices**, many borrowed from how house prices are studied:
| Code | Idea | Housing analogy | Result (1 week) |
|---|---|---|---|
| R1 | Sale-price momentum | Prices that rose keep rising | **Passed** (borderline) |
| R2 | Selling pace | Homes selling fast | Not significant |
| R3 | Listings per ticket sold | "Months of supply" | Not significant |
| R4 | Cheap-end sales vs cheapest ask | Selling above asking | Failed: opposite direction |
| **R5** | **Listing change** | **Shrinking inventory** | **Passed** (-2.8 points per typical move) |
| R6 | Selling speeding up | Demand picking up | Failed: opposite direction |
| P18 | Past change in the cheapest ask | (the reversal idea, on SeatGeek) | **Failed by rule, but strongest of all** (see below) |
| **P19** | **Typical sale vs cheapest ask** | (the gap idea, on sales) | **Passed** (-2.3) |
| Z1 | Demand shifting to a section | A neighbourhood heating up | Not significant |
| Z2 | Section momentum | Hot streets stay hot | Too few artists to tell |
| **Z3** | **Section priced above its comparables** | **A house above its comps catches down** | **Passed** (provisional) |
| Z4 | Premium sections rise more | Prime locations appreciate more | Not significant, sign opposite |

**The P18 lesson.** When SeatGeek's cheapest ask rose over the past week, sale prices rose the next week, by +3.9 points per typical move, the strongest relationship we found. But we had registered the **opposite** direction (we expected reversal). By the rules, a result in the wrong direction does not pass, however strong. It can only be confirmed on new data, so it is being watched in the forward test. This is the cost of honesty, and it is deliberate: changing the hypothesis after seeing the answer is how false discoveries are made.

### 3.6 From 4 survivors to 2 inputs (Stages 5 and 6)
- **Building the formula (Stage 5):** start with the countdown only, then add one input at a time, in order of strength. An input stays **only if it improves a score that rewards accuracy but charges a penalty for each extra input** (the BIC), and only if its direction matches the test.
  - **1 week:** R5 kept; R1 **dropped** (it added nothing once R5 was in, and is missing for 57% of shows, because it needs sales three weeks back); P19 kept. **Result: R5 + P19.**
  - **1 day:** P19.
  - **Sections:** Z3, in its own model.
- **Stability check:** both inputs kept the same direction in 100% of time windows tested.
- **Test on unseen months (Stage 6):** the 1-week formula survives; the 1-day is marginal; the section model fails (Section 2).

### 3.7 The funnel, in one table
| Step | Ideas left | What removed the others |
|---|---|---|
| Registered (asking prices) | 27 | |
| Testable with the data | 14 (+4 same-week drivers, +2 seat measures) | No data or too little history |
| Passed on the confirmation half | 6 | Failed the pre-registered test |
| New ideas from DataIQ | +3, of which 0 passed | Not confirmed |
| Rebuilt on sale prices | 12 (+2 described only) | Switch of target (D-057) |
| Passed on fresh artists | 4 (R1, R5, P19, Z3) | Failed, or passed in the wrong direction |
| Kept in the formula | 2 (R5, P19) | Added nothing once the others were in (R1); separate model (Z3) |
| Survived unseen months | 2, at 1 week | |

The full list, with every result, is in Appendix B.

---

## 4. Tests on past data (back-tests)

A **back-test** asks: "if we had used this rule in the past, what would have happened?" All of these use data up to 29 November 2026, except 4.5 and 4.6, which use the first days after it (see 5.2 for why that matters).

### 4.1 The core test: unseen months (walk-forward)
Covered in Section 2. **Result:** the 1-week formula beats every benchmark. **The main caveat:** its edge is concentrated in July to September. It ties in October and **loses in November**, the two busiest months. Whether the edge returns in December is exactly what the forward test will show.

| Month | No change | Formula |
|---|---|---|
| Jul | 24.2 | **20.4** |
| Aug | 21.3 | **19.7** |
| Sep | 20.4 | **17.0** |
| Oct | 13.3 | 13.4 |
| Nov | **15.3** | 16.4 |

### 4.2 Does it work every day, or only on Mondays?
The first tests used Mondays only, so that weekly windows did not overlap (overlapping windows share most of their data and exaggerate the evidence). We then scored every day: 25,814 show-days, 1,250 shows, 311 artists.
- **Yes, it still beats all three benchmarks**, with a smaller edge.
- It is uneven across the week: Sunday to Wednesday work best; **Friday and Saturday starts lose to "no change"** (perhaps because their next week starts on the busiest selling days; a guess, not tested).
- Counting each show once, it produced **77 trade signals** (instead of 25 on Mondays). Measured at sale prices, 60% beat the 7.5% cost, median **+3.6%** net.

### 4.3 When to sell: the exit rule
Instead of selling after exactly one week, **hold while the formula still predicts a rise, sell the first time it doesn't**.
- Same 77 signals: median **+8.7%** net with the rule against **+3.0%** with a fixed week. The rule won in 100% of re-draws.
- **Not just a rising market:** over the same dates the average other show **fell** 3.2%.
- **Caveats:** 27 of the 77 could not be measured at exit (too few sales in the same sections), 31 were cut short by the end of the data, and a few big winners (+65%, +56%) carry the average. Still measured at sale prices, not the prices you'd really pay.

### 4.4 Paying the asking price: the buy edge disappears
The tests above assumed we buy at last week's sale price. In reality **you buy at someone's asking price**. So we repeated the test buying at the show's cheapest SeatGeek ask and selling at the cheap-seat sale level.
| Same 77 signals | Median after costs | Share making money |
|---|---|---|
| Buying at the sale price, 1 week | +3.6% | 60% |
| **Buying at the ask, 1 week** | **-5.8%** | 36% |
| Buying at the sale price, exit rule | +8.7% | 66% |
| **Buying at the ask, exit rule** | **-0.5%** | 48% |

**Why:** the P19 input flags shows where sales run close to the cheapest ask, meaning the cheapest ask is expensive relative to what tickets sell for. That is exactly when buying at the ask costs the most. The formula predicts where sale prices go; it says nothing about whether today's ask is a good entry.

**Conclusion:** the formula is **not a stand-alone buy signal**. It remains useful for **tickets already owned** (when to sell, where the purchase price no longer matters) and as a "don't buy / don't hold" list.

### 4.5 A better buy idea: "is this ticket cheap for its section?" (first look)
If the problem is paying too much, the fix is to check the price against its own section. Using the company's wholesale (AQ) asks, section by section, from late November:
| Rule | Trades | Shows | Median after costs | Average | Share making money |
|---|---|---|---|---|---|
| **Buy only when the section's cheapest ask is below what that section has been selling for, after the fee, adjusted by the forecast** | 188 | 71 | **+2.0%** | +5.2% | 56% |
| Same check, without the forecast | 190 | 75 | +1.8% | +4.7% | 55% |
| Buy every section's cheapest ask | 864 | 169 | **-7.3%** | -7.4% | 26% |

**Reading:**
1. Buying blindly loses about 7%: asks sit above where those seats trade.
2. **Buying only when the ask is below the section's recent sale price made money** in this first week.
3. The forecast adds very little on top of that check. **The useful idea is valuation** ("is this listing cheap for its section?"), more than the predicted move.
4. **Very thin evidence:** 2 entry days in one week, outcomes still provisional. It must be repeated for several weeks before anyone trades on it. **Not yet built into the daily job** (Section 6).

### 4.6 What the forecast is really picking up (repricing, not mix)
A rise in a show's average sale price could mean two different things: (a) the **mix** changed, pricier seats started selling; or (b) sellers **repriced** the same listings. We followed 1,192 show-weeks of wholesale listings one by one.
- **Most listings don't change price in a week**; when sellers move, they mostly **cut**.
- **The forecast tracks how hard sellers cut:** where it predicts a rise, surviving listings fell only 0.8%; where it predicts a fall, they fell 4.4%. Mix did not line up with the forecast.
- **So the forecast is mostly about sellers discounting less**, not about pricier seats selling or sellers raising prices. This link comes mainly from the listing-change input (R5).

### 4.7 Earlier back-tests worth knowing
- **Can asking-price changes stand in for sale prices?** Only about half passes through (Section 3.4). The cheapest ask follows sale prices most closely.
- **Wholesale (AQ) trades vs retail trades:** for the same show and zone, AQ trades are about 3.5% cheaper (696 shows). That saving alone does not cover the 7.5% cost.
- **Seat level** (floor, lower, middle, upper): no level reliably beats its show week to week. Price against comparable sections matters more than the level.

---

## 5. Tests going forward (on data the model has never seen)

Back-tests can fool you, however careful. The only proof is a model **frozen in advance**, then judged on what happens next. Four forward tests are set up.

### 5.1 Paper trading (started 4 December 2026)
- **What it is:** a pretend portfolio. Every 1-week buy candidate is "bought" for $1,000 on paper and sold by the exit rule. Profit and loss are tracked on two bases side by side: at sale prices (the tested basis) and at asking prices (the realistic one).
- **Status at 12 Dec:** the first live run (4 Dec) opened **15 paper positions**. Their first week closed on 11 December, but **they have not been scored yet: the daily run has not been run since 4 December** (it needs a fresh company data snapshot, which needs Loick's login, then a DataIQ pull). A snapshot dated 6 December exists; the rest of that day's run was not completed.
- **Also produced daily:** suggestions for the owner's real inventory (sell, hold, no view), kept private and never put on GitHub.

### 5.2 The final exam: the holdout (HO-001)
- **What it is:** all data after 29 November 2026 was **locked** before any model existed. The frozen model gets judged on it **once** (gate G6), when 4 to 8 weeks of data exist (from late December to late January).
- **A nuance:** Loick chose on 5 December to show the paper portfolio's profit and loss live, which means looking at this period as it happens. That is allowed **as long as nothing in the model, the rule or the paper book is changed after looking**. Any such change is logged and restarts the forward-test clock.

### 5.3 The three artists (Eagles, P!NK, Ella Langley)
Their tickets went on sale during the study, so they were **kept out of all model building**. On 5 December, before seeing any outcome, we committed predictions based on what similar on-sales did (for example, P!NK at the Sphere: +7.5% after one week; Eagles added dates: -3.4% after one week, -12.5% after four). **Not yet scored**: it needs their sales after the cutoff, which waits on a DataIQ pull.

### 5.4 The daily pipeline and the company terminal
- **Built and working:** each morning a job pulls the data, scores every show, updates the paper book and publishes the files to the `predictions` branch of the repository (one dated folder per day).
- **The company terminal:** a separate session drafted three screens for the owner's trading terminal: `HOLD` (sell or hold, for each ticket we own), `IDEAS` (buy ideas, with an honest warning about paying the ask) and `TRACK` (track record). The brief for the terminal's own developer is `research/UI/INTEGRATION.md` on branch `ui/app`. **The owner has not yet approved the change.** The terminal only displays; nothing is bought or sold automatically.

---

## 6. Next steps

In order. "Who" says whose decision or work it is.

| # | Step | Why | Who |
|---|---|---|---|
| 1 | **Restart the daily run** and score the first closed paper week (4 to 11 Dec) | Paper trading is stalled since 4 Dec; the forward test only counts if it runs | Loick opens the database tunnel; the successor runs the job (README, "Daily run") |
| 2 | **Add the section "cheap for its section" check to the daily job** (`section_values.csv`) and repeat the test of 4.5 every week | It's the most promising buy idea, and the terminal brief already expects the file | Successor |
| 3 | **Score the three-artist predictions** | Committed on 5 Dec; free evidence | Successor, after a DataIQ pull |
| 4 | **Settle the open money questions:** the exact fees and financing (Q-014); DataIQ's price, limits and whether data may be shared inside the team (Q-012); how the wholesale listing tables are collected (Q-013) | The 7.5% break-even and the legality of the daily pull depend on them | Loick and the owner |
| 5 | **Open the holdout (gate G6)** once 4 to 8 weeks of data after 29 Nov exist | The final, one-time verdict on frozen-v1 | Loick decides when |
| 6 | **Get the owner's approval for the terminal screens** | So the suggestions reach the people who trade | Loick, with the owner |
| 7 | **Merge the work to the main branch** | The main branch stops at Stage 4; Stages 5 and 6 and the live pipeline sit on later branches (see README) | Loick (merges the open pull request) |
| 8 | **Finish the research report**: Sections 5 and 6 of `papers/report/report.md` | The academic report stops at Stage 4; later stages are only in study reports | Successor, reviewed by a referee |
| 9 | **New studies, each pre-registered first:** speculative selling (sellers listing tickets they don't hold yet); "sister shows" (other dates of the same artist and venue, to predict a new show's first weeks); the cheapest-ask momentum (P18) and sales pace (N3) on new data; Spotify growth variants | Ideas raised but not yet tested | Loick chooses; successor plans |
| 10 | **Risk on the owner's book** (how much could the inventory lose in a bad week) | Was the second goal of the original brief; not started | Later |

---

## 7. Risks

| # | Risk | Why it matters | How serious | What limits it |
|---|---|---|---|---|
| 1 | **Paying the ask kills the edge** | The formula alone doesn't make money as a buy signal (4.4) | High | Use it for selling and avoiding; test the section check (4.5) before any buying |
| 2 | **The edge may have faded** | It was strong July to September, absent in October and November (4.1) | High | The holdout decides; nothing should be sized up before G6 |
| 3 | **Small, single-season sample** | About 7 months, one autumn, a few hundred artists; the section check rests on 2 entry days | High | Repeat weekly; treat all profit figures as early evidence |
| 4 | **Most shows get no view** | 78% of live shows have too few sales to score | Medium | The model only speaks where it was tested; that is a feature, not a bug |
| 5 | **Late-recorded sales** | 10% of sales are recorded more than 18 days late, so recent outcomes change | Medium | Outcomes are marked "provisional" for 21 days |
| 6 | **Unusual inputs on buy candidates** | All 15 candidates of 4 Dec had inputs beyond 99% of training data | Medium | Flagged on screen; treat the size of those predictions with caution |
| 7 | **Peeking at the holdout** | Looking at live results then tweaking the model would spoil the final exam | Medium | Model, rule and paper book are frozen; any change is logged and restarts the clock (`docs/HOLDOUT_LEDGER.md`) |
| 8 | **Data access depends on people and terms** | The company database needs Loick's login each time; DataIQ's price, limits and sharing terms are unknown; there was one rate-limit breach (D-056) | Medium | Daily cap of 1,200 calls, one runner, logs of every call; Q-012 open |
| 9 | **Fees not confirmed** | The 7.5% break-even (6.8% seller fee plus about 1% a month financing) is the bar for every profit claim | Medium | Q-014 open; easy to rerun with corrected numbers |
| 10 | **Unmeasurable and cut-short trades** | A third of exit-rule trades couldn't be measured at exit; some were cut by the end of the data | Medium | Reported, not hidden; the paper book measures them live |
| 11 | **Back-filled history** | Much of the data before 17 Nov was collected after the fact, so "known at the time" is checked on data dates, not collection dates | Low to medium | A test on collection times is planned for the robustness stage |
| 12 | **Private data leaking** | The owner's inventory and database credentials must never reach GitHub | Low (controlled) | `data/` and `.env` are excluded from git; inventory files are never published |
| 13 | **Work done by AI sessions** | Continuity depends on the written record | Low to medium | Every decision (`DECISIONS.md`), test (`research/TRIALS.md`) and rule (`CONSTITUTION.md`) is written down; this report and the README are the handover |

---

## Appendix A. Glossary

| Term | Plain meaning | Tiny example |
|---|---|---|
| **Ask (asking price)** | The price a seller lists a ticket at | A seller lists two tickets at $120 each |
| **Sale price** | What a buyer actually paid | They sold for $105 after a price cut |
| **Cheapest ask ("get-in")** | The lowest listed price for a show | The cheapest seat for the show is $54 |
| **Same seats** | Comparing the same show, section and marketplace before and after | Section 102 on StubHub this week vs last week |
| **Days to show / countdown / lifecycle** | How far away the show is; prices drift as it approaches | A show 75 days away |
| **Break-even (7.5%)** | How much the price must rise to cover the 6.8% seller fee and financing | Buy at $100, need to sell above about $107.50 |
| **Signal / input / feature** | A piece of information used to predict | "Listings shrank 10% this week" |
| **Typical move (standard deviation)** | The size of a normal difference between shows | Listings growth differs between shows by about 10 points normally |
| **Neutralized** | Compared only with shows at the same stage on the same day | A show 40 days out vs all shows 31 to 60 days out today |
| **Points** | Percentage points of price change | "-2.3 points": about 2.3% lower |
| **Model / formula** | A rule turning today's information into a prediction | Section 1.3 |
| **Benchmark** | A simple model every real model must beat | "No change" |
| **Back-test** | Testing a rule on past data | "Had we used it in September..." |
| **Walk-forward** | Predicting each month with a model built only on earlier months | Build on May to August, predict September |
| **Holdout** | Data locked away before modelling, used once as a final exam | Everything after 29 Nov 2026 |
| **Pre-registration** | Writing down ideas and tests before looking at results | The 27 signals locked on 29 Nov |
| **Exploration / confirmation halves** | Artists split at random: one half to look around, the other to confirm | Taylor Swift in one half, Drake in the other (invented) |
| **Rank correlation (IC)** | Does the prediction put shows in the right order? 0 = no, 1 = perfectly | 0.30: clearly better than random sorting |
| **Mean squared error** | Average size of prediction errors (squared). Lower is better | |
| **Significance test (p-value)** | How likely a result this strong is by chance alone. Below 0.05 counts | p 0.004: very unlikely by chance |
| **Bootstrap win share** | Re-draw the weeks many times; share of draws the model wins | 0.97: wins in 97% of re-draws |
| **Logit** | A model that gives a probability | "62% chance the rise beats 7.5%" |
| **Machine learning (gradient-boosted trees)** | A flexible model that learns patterns itself, harder to explain | |
| **Paper trading** | Pretend trades, tracked as if real | "Bought" $1,000 of a show on paper |
| **Shadow mode** | Suggestions are produced and tracked, but nobody acts on them yet | |
| **AQ (Automatiq B2B)** | The wholesale marketplace where the company buys | |
| **DataIQ** | Automatiq's data service: sales and daily prices across marketplaces | |
| **Ticker** | The vendor behind the company's Vivid Seats price data | |
| **Gate (G0 to G7)** | A checkpoint where a stage is reviewed and signed off before the next | G5 signed by Loick on 5 Dec |

---

## Appendix B. Every signal we tested, and what happened to it

**Round 1: asking prices (Vivid Seats typical ask), registered 29 Nov.** "Passed" means passed on the confirmation half after the correction for many tests.
| Code | Signal | Family | Outcome |
|---|---|---|---|
| S01 | Days to show | Countdown | Used as a control in every model |
| S02 | Spotify listener growth | Audience | **Passed** (provisional); not testable on the sale-price data (only 174 of 2,947 DataIQ artists have Spotify data) |
| S03 | Follower growth (Spotify, Instagram, YouTube, TikTok) | Audience | Rejected (same-week version passed as a driver) |
| S04 | Wikipedia page-view growth | Attention | Rejected |
| S05 | Google Trends change | Attention | Rejected |
| S06 | Listing-count change | Supply | Rejected as a forecast on asks (too small); same-week version passed as a driver. **Its sale-price cousin R5 is in the final model** |
| S07 | Listings relative to venue capacity | Supply | Rejected |
| S08 | Added date spotted | Supply | Parked: no data |
| S09 | Venue size tier | Venue | Rejected |
| S10 | Weekend show | Calendar | Rejected |
| S11 | Postponed or rescheduled | Event risk | Not testable: too little history |
| S12 | Face value | Primary market | Not testable: 2% coverage |
| S13 | Country (US vs Canada) | Market | Rejected |
| S14 | General admission | Seat | **Passed** as a price level (+54%); whether it's the ticket type or the location is unresolved |
| S15 | Row within section | Seat | Can't tell (too few artists); front rows sold about 8.5% above their section |
| S16 | Recent hit song | Audience | Parked: no data |
| S17 | Recent collaboration | Audience | Parked: no data |
| S18 | Past price momentum (reversal) | Market | **Passed** (borderline) |
| S19 | Gap between typical and cheapest ask | Market | **Passed** (most robust). **Its sale-price cousin P19 is in the final model** |
| S20 | Completed-sales volume | Market | Rejected after a look-ahead fix (D-049, D-050) |
| S21 | Wholesale discount | Wholesale | Not testable: too little history |
| S22 | Seller concentration | Market | Parked: no data |
| S23 | Other shows in the same city and month | Competition | Rejected |
| S24 | Month and holidays | Calendar | Not testable: about 3 months of data |
| S25 | Spotify listeners in the show's city | Audience | Not testable yet |
| S26 | Time to sell | Market | Rejected |
| S27 | Price-cut intensity | Market | Not testable: 4 days of data then |
| dS02, dS04 | Same-week Spotify and Wikipedia changes | Drivers | Rejected |

**Stage 4:** the 6 survivors became 32 measured variants (for example the 1-day, 7-day and 14-day versions of momentum) and a default set of 8, fixed by rule.

**Round 1b: new DataIQ signals (5 Dec).**
| Code | Signal | Outcome |
|---|---|---|
| N1 | SeatGeek gap | Not confirmed |
| N2 | TicketNetwork gap | Not confirmed |
| N3 | DataIQ sales pace | Strong in exploration, not confirmed; watch in the forward test |

**Round 2: sale prices of the same seats (study 007).** See the table in Section 3.5. Also described but not tested: P02 (Spotify growth, data on too few artists) and Z5 (seat level: no level beats its show). At 1 day, P19 and Z3 passed; P18 again failed by its direction.

---

## Appendix C. Data sources

| Source | What it gives | History | Used for |
|---|---|---|---|
| **Company database** (Recherche Bas-Canada platform, read-only) | Shows, venues, artists; Vivid Seats and StubHub asks and sales (via Ticker); wholesale AQ listings and their daily prices; section snapshots; audience data (Spotify, Instagram, YouTube, TikTok via Soundcharts; Wikipedia; Google Trends); the owner's inventory | Daily prices mostly Sep to Nov 2026; AQ section data from 26 Nov | Round 1 tests; AQ section asks (4.5); repricing (4.6); inventory suggestions |
| **DataIQ** (Automatiq), by API, capped | Completed sales across marketplaces with section and zone; daily price and listing history (SeatGeek, TicketNetwork) | Sales from Sep 2025; history median from Sep 2026 | Round 2 tests, the final model, the daily job |
| **The earlier analysis** (`docs/context/prior-run-2026-11-22/`) | The company agent's results before this programme | | Starting hypotheses; its test period counts as used |

The split of the data: **development** = everything up to 29 November 2026; **holdout** = after it. Inside development, artists were split at random into exploration and confirmation halves (twice: once for asks, once for sales).

---

## Appendix D. Where to find things

| You want | Look at |
|---|---|
| How to run and continue the work | `README.md` |
| The rules every agent follows | `CONSTITUTION.md` |
| The academic report (Stages 0 to 4, with data tables and referee history) | `papers/report/report.md` |
| Study reports for later stages | `research/006-data-v2/REPORT.md` (DataIQ, ask vs sale), `research/007-sales-target/REPORT.md` (sale-price signals, in-sample models), `research/008-walk-forward/REPORT.md` (unseen months, every day, exit rule, paying the ask, section check, repricing) |
| Every decision, with reasons | `DECISIONS.md` |
| Every test ever run | `research/TRIALS.md` |
| Every signal and its status | `research/SIGNAL_REGISTER.md` |
| Questions waiting for Loick or the owner | `QUESTIONS_FOR_LOICK.md` |
| The frozen model's numbers | `models/frozen_v1.json` |
| The daily outputs | branch `predictions` |
| The terminal screens and their brief | branch `ui/app`, `research/UI/` |

*Figure produced by `docs/handover/make_figures.py` from `research/008-walk-forward/outputs/wf_facts.json`.*
