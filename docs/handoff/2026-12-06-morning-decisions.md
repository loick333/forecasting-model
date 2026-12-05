# Decisions for Loick, morning of 2026-12-06

What happened overnight is in `research/006-data-v2/REPORT.md`. Below, one decision at a time, each with what I found, the options and my recommendation.

## 1. What price do we assume we can sell at? (Q-015)
**What I found.** I tested your co-worker's idea on 1,987 one-week cases where enough tickets sold.
- When the ask moves, the price tickets actually sell for moves **about half as much**.
- Applying the full ask change, as the idea suggests, is **not more accurate than assuming no change** on the confirmation half.
- The **cheapest ask** follows sale prices most closely (correlation 0.29 to 0.36). The median ask does worst.

**Options.**
- (a) **Cheapest ask, half its change** (recommended). Use it as the working rule for paper trading, and score it fairly in the forward test. It can't be tested again on the old data, which has already been looked at.
- (b) Median ask, full change (the co-worker's version): not supported by the data.
- (c) First build a better sale-price yardstick, comparing only sales in the same section. More work, but the best long-term answer.

## 2. Fees (Q-014)
You said about 6.5% plus 1% interest.
- **Fee basis:** is the 6.5% taken from the sale price? If so, the price must rise 6.95% to break even, and about 8% with the interest. The register uses 7.5%.
- **Interest period:** is the 1% per holding period or per year?

## 3. What do we really pay on AQ?
**What I found.**
- **Asks:** AQ asks are about 24% above Vivid's cheapest.
- **Trades:** in DataIQ's sales, **actual AQ trades are about 3.5% cheaper than retail trades** for the same show and zone (696 shows; AQ cheaper in 59% of cases).
- **So:** buying on AQ saves about 3.5%, less than the 7.5% to 8% cost. Profit has to come from prices rising, which is exactly what the forecasts are for.

**Decision.** May I read the owner's own purchase costs (Indy, read-only, through the existing Stage 1 pull)? It is the only way to know what he actually pays.

## 4. DataIQ: the incident and the next pull
- **Incident (D-056):** for 19 minutes, two copies of the pull ran at once. That made 307 duplicate calls and averaged one call every 1.7 seconds, faster than the 3-second rule. DataIQ sent no error. Fixed: the pull now refuses a second copy.
- **Status:** the 3,000-call cap was reached at 01:34 UTC and the pull stopped by itself. We now hold daily price history for 8,953 shows and sales for 10,387 shows: the three artists, all 1,379 of our panel shows, then other shows of artists we track.
- **Decision:** ask the owner the Q-012 questions (price, limits, terms, whether sharing inside the team is allowed) before any further pull?

## 5. Paper trading
The Bas Canada app is the company's Streamlit dashboard, in its private repository. The constitution says we don't touch company systems without the owner's approval.
- (a) **Build a standalone paper-trading simulator in our repository first** (recommended). It would buy at the AQ ask plus fees, mark at the rule from decision 1, keep a ledger and score daily. It can become a dashboard page once the owner agrees.
- (b) Ask the owner now for access to add it to the dashboard.

## 6. The three artists (forward test)
- **The Eagles:** 10 of 12 shows have DataIQ history since mid-July and 20,289 sales by 29 Nov. Enough to make honest predictions.
- **P!NK:** on sale since 20 Nov, with 10 days of history and 10,558 sales by 29 Nov.
- **Ella Langley:** listed on 4 Dec, so nothing before the cutoff. She can only be watched and scored going forward.

**Decision:** may I commit predictions for their shows each morning, starting from the Stage 5 model, and score them as outcomes arrive?

## 7. Go-ahead for Stage 5
- **New signals:** none of the new ones (SeatGeek gap, TicketNetwork gap, DataIQ sales pace) passed confirmation. The default 8 features stay.
- **Sales pace (N3):** strong in exploration (IC 0.11) and not confirmed. I suggest scoring it in the forward test.
- **Decision:** go ahead with Stage 5 (in-sample models) on the 8 features?

## 8. Small items
- **Currency:** Ticker rows labelled CAD (97 shows, rate about 0.71): native CAD or already USD? Price changes are unaffected; price levels are.
- **Name matching:** P!NK did not link to our shows because we write "P!NK" and DataIQ writes "Pink". I'll fix the name matching unless you object.
