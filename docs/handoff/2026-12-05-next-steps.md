# Next steps after Stage 6 (2026-12-05)

Written for Loick after the walk-forward (study 008). Answers his questions of the evening, then the proposed order of work. Numbers come from `data/derived/008/predictions_h7.parquet` (3,637 show-weeks, May to November 2026, every prediction made by a model fitted only on earlier months).

## 1. Your questions

### 1.1 Were the 25 trades made on Mondays? Could we test other days?
**Yes, Mondays only.** The 1-week outcome was only computed on Mondays (`build.py`: 1-week rows exist only when the origin is a Monday).

**"Serial correlation" is the right idea.** The more precise name is **overlapping observations**.
- A 1-week change measured on Monday and one measured on Tuesday share 6 of their 7 days, so they are almost the same number.
- Counting both as separate evidence would overstate how sure we are. That is the serial correlation (correlation between consecutive observations).
- Mondays only also stops one trade being counted seven times (the same show flagged Monday, Tuesday, Wednesday...).

**Yes, we can test every day, and we should.** It checks that Monday is not a lucky choice. How:
- Rebuild the 1-week outcome for every day, not only Mondays.
- Count a **trade** once per show: the show is bought the first day it is flagged, and is not bought again while held.
- Keep the errors honest: block bootstrap by week, Newey-West with 6 lags.
- Expect more trades, but not seven times more evidence: many flags are the same show on consecutive days.
- It is a new test, so it is written into the 008 plan as an amendment before it runs.

### 1.2 Can the formula be used this week, when the new Eagles, P!NK and Ella Langley dates go on sale?
**Not on the day they go on sale. From the second week, yes, on paper.**

**What the formula is.** It predicts the change in the sale price of the same seats over the next 7 days:

predicted change = lifecycle average for the days-to-show group, minus 2.3 points per SD of **listing change**, minus 1.5 points per SD of **sale vs cheapest ask**

- **Listing change** (R5): how much the number of tickets listed grew in the past week. Example: listings go from 2,000 to 2,600, so more supply is coming, and prices tend to soften.
- **Sale vs cheapest ask** (P19): how far last week's typical sale sat above the cheapest ticket on offer. Example: tickets sold at $500 while the cheapest was $400. Those sales tend to fall back.
- **SD** (standard deviation): a typical-sized move of that signal across all shows that day.
- Both signals need **a past week of resale data for that show**.

**On on-sale day there is no past week.** Both signals are missing, so the formula falls back to the lifecycle average, which is close to zero. It has nothing to say about whether to buy at the drop. Our on-sale base rate agrees: across fresh artists, the same seats rose +0.7% in the first week after the on-sale rush and -0.2% by week 4. That is far below 7.5%. Buying at the drop is not supported by anything we have tested.

**From about a week after the on-sale**, the formula can score each show. That matches where the trades came from: 21 of the 25 trades were 91 to 180 days before the show. That is roughly where the Eagles' March dates and Ella's spring dates sit.

**Three conditions before we use it on them:**
1. **Fresh data.** We need sales and listings after 29 November: a company-database snapshot (the tunnel) or a DataIQ pull (your approval and a call cap).
2. **Your OK to score them.** D-059 says their data after the cutoff is "view only". Scoring them with the frozen formula is not estimation, and nothing is refitted. It still changes how we use that data, so it is your call. My recommendation: allow it, **paper only**.
3. **It is still a paper bet.** The test assumed you buy at the sale price. In reality you buy at an ask, which is higher.

### 1.3 Can it tell us which section or which ticket to buy?
**No, not as a tested tool.**
- The section model (a section priced above comparable sections at the same venue falls back relative to its show) passed in sample. It **failed out of sample** (Stage 6). We should not pick sections with it.
- What we have is **descriptive**, not a forecast. At the Sphere, the 200s and 300s held their value better than the 100s and 400s in past batches.
- Picking a specific ticket (row, seat, quantity) is below the level of our data: the outcome is measured per section.

### 1.4 What kinds of recommendations can it make?

| Use | What it would say | Tested? |
|---|---|---|
| **Rank shows** | "These 10 shows are likelier to rise next week than those 10" | **Yes.** Rank correlation 0.30 out of sample. When it predicted more than +3% (632 show-weeks), the average realized change was +5.0% |
| **Buy candidate** | "Predicted rise above 7.5%" | **Yes, but thin.** 25 trades, median +5.8% after costs, assuming you buy at last week's sale price |
| **Avoid / sell warning** | "Predicted fall of more than 5%" | **Partly.** 642 show-weeks. They fell 5.0% on average, and 63% of them fell. Never tested as a sell rule |
| **Which section** | | **No** (section model failed) |
| **When to buy inside the on-sale** | | **No** |
| **When to sell** | | **Not yet** (see 1.5) |

### 1.5 It says what may rise, but when do we exit?
You are right that it could: the formula also predicts falls.

**Once you hold a ticket, the bar changes.**
- **Buying:** the price must rise more than the 7.5% costs.
- **Holding one more week:** the question is only whether next week's predicted change is above the cost of waiting (interest, about 1%, depending on whether that 1% is per holding or per year: Q-014). The selling fee is paid whichever week you sell.
- So a natural exit rule is: **hold while the predicted 1-week change stays above the weekly cost of waiting; sell the first week it drops below.**

**This is untested.** It needs its own pre-registered test on the development months:
- **Entry:** predicted change above 7.5%.
- **Exit:** the rule above, or a forced sale a set number of days before the show.
- **Compared against:** a fixed one-week hold.

## 2. Next steps, in recommended order

You listed three: the UI, live paper trading, and more exploration. I agree with all three. I would put two short tests first, because they change what the UI shows.

| # | Step | Why now | Needs from you | Size |
|---|---|---|---|---|
| 1 | **Every-day test** (1.1). Amendment to the 008 plan, then run | Checks the 25 Monday trades were not a Monday accident | Nothing, unless you object | Half a day |
| 2 | **Exit-rule test** (1.5). Same amendment | Without an exit rule there is no trading rule, only an entry signal | Answer Q-014 (is the 1% per holding or per year?) | Half a day |
| 3 | **Fresh data.** Finish the tunnel: you complete the Cloudflare login, then I run the read-only snapshot. Decide on a DataIQ refresh for all shows (calls and cap) | Everything live depends on it: UI, paper trading, the holdout | The login; a yes or no and a cap for DataIQ | One hour once logged in |
| 4 | **UI data contract** for the other agent. A daily file per show: predicted 1-week change, chance of beating 7.5%, the breakdown (lifecycle part, listing-change part, sale-vs-ask part), the flag (buy candidate, hold, avoid), the data date, and the label "walk-forward tested, holdout pending". Sections shown as history only | The UI agent can build against it now, even before live data | Where the UI agent expects files (`research/UI`) | Half a day |
| 5 | **Paper trading.** Each day, log the flagged shows, **the ask you could actually have bought at**, then the sale price a week later | Tests the biggest unknown (ask vs sale price). The same data feeds the holdout | Your OK to include the three artists (1.2) | Runs for 4 to 8 weeks |
| 6 | **Holdout HO-001 (gate G6).** Score the frozen formula once on everything after 29 November | The final verdict. No changes after | You open it, after 4 to 8 weeks of data | One run |
| 7 | **Exploration (study 009).** Spotify growth over 1 week and 4 weeks, Spotify acceleration, and the failed signals on other windows | Could add signal | See caveats below | Days |

**Two caveats on step 7.**
- **Spotify coverage.** In 007, Spotify could only be tested on the explore half. My reading is that the company tracks Spotify only for the artists it follows, but I need to check the coverage before planning. If coverage is thin, the test has little power.
- **We need a fresh sample to confirm on.** The confirm half (K2) has been used once. Testing a new family of signals there again is allowed only with a stricter correction for the extra tests. The alternative is to confirm on data after the cutoff, once the holdout is done. Exploration is worth doing, but it does not make money until steps 1 to 5 work. So it comes last.

**The one decision needed now:** may I write the amendment for steps 1 and 2 and run them? Recommended: yes.

## Update (same evening): steps 1 and 2 done
Results in `research/008-walk-forward/REPORT.md`, section "Amendment 1 results".
- **Every day (step 1):** the formula still beats all three rules when scored on every day of the week. Counting each show once, there are 77 positions instead of 25; median +3.6% after costs. Friday and Saturday are its weak days.
- **Exit rule (step 2):** "hold while the predicted next-week change is above 0" beat a fixed one-week hold on the same positions: median +8.7% against +3.0% after costs. The market fell over the same dates, so this is not drift. Big caveats: 27 of 77 holdings couldn't be measured at exit, and 31 were cut short by the end of the data. This makes it a candidate rule for paper trading, not a proven one.
