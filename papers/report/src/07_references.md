---

# References

- Benjamini, Y. and Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society, Series B*, 57(1), 289-300.
- Cameron, A. C., Gelbach, J. B. and Miller, D. L. (2011). Robust inference with multiway clustering. *Journal of Business and Economic Statistics*, 29(2), 238-249.
- Courty, P. (2003). Some economics of ticket resale. *Journal of Economic Perspectives*, 17(2), 85-97.
- Driscoll, J. C. and Kraay, A. C. (1998). Consistent covariance matrix estimation with spatially dependent panel data. *Review of Economics and Statistics*, 80(4), 549-560.
- Eurostat (2013). *Handbook on Residential Property Prices Indices (RPPIs)*. Publications Office of the European Union.
- Grossman, S. J. and Miller, M. H. (1988). Liquidity and market structure. *Journal of Finance*, 43(3), 617-633.
- Harvey, C. R., Liu, Y. and Zhu, H. (2016). ... and the cross-section of expected returns. *Review of Financial Studies*, 29(1), 5-68.
- Jegadeesh, N. (1990). Evidence of predictable behavior of security returns. *Journal of Finance*, 45(3), 881-898.
- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *Quarterly Journal of Economics*, 105(1), 1-28.
- Leslie, P. and Sorensen, A. (2014). Resale and rent-seeking: an application to ticket markets. *Review of Economic Studies*, 81(1), 266-300.
- Petersen, M. A. (2009). Estimating standard errors in finance panel data sets: comparing approaches. *Review of Financial Studies*, 22(1), 435-480.
- Quant Enthusiasts (2026). How quant hedge funds actually build and vet trading signals. Substack, 13 April 2026. A secondary source, cited only for the rule of thumb that an IC of about 0.05 is meaningful in equity research; the programme's stage design draws on it.
- Rosen, S. (1974). Hedonic prices and implicit markets: product differentiation in pure competition. *Journal of Political Economy*, 82(1), 34-55.
- Sweeting, A. (2012). Dynamic pricing behavior in perishable goods markets: evidence from secondary markets for Major League Baseball tickets. *Journal of Political Economy*, 120(6), 1133-1172.

Page ranges are cited from memory and not verified against the journals.

---

# Appendices

## Appendix A. Glossary

| Term | Meaning |
|---|---|
| AQ (Automatiq) | A wholesale, broker-to-broker ticket marketplace, where the owner buys. Its listing tables store prices in cents |
| Ask | The price a seller asks on a listing |
| Busy week | A forecast Monday with at least 100 scoreable forecasts (Section 1.E) |
| Backfill | History fetched after the fact (most of it on 2026-11-17), as opposed to collected day by day ("live", from 2026-11-18) |
| Benjamini-Hochberg (BH) | A correction for testing many hypotheses at once. Among results called significant, on average at most q (here 10%) are false alarms |
| Break-even | The price rise needed to cover the 6.8% seller fee: about 7.3% for an immediate resale, about 7.5% with a week of financing |
| Cheapest ask | The lowest asking price for a show at a moment ("floor" or "get-in" in Ticker's terms) |
| Composition effect | A median that moves because the mix of listings changed, not because any seller changed a price |
| Driver vs forecast | A driver moves in the same window as the price (explains, not tradable); a forecast is known before the price change |
| Embargo | In a fair forecast test, a model is fitted only on past examples whose answer was already known at the forecast date |
| Embargo-testable | A busy Monday with at least 4 earlier busy Mondays whose answers were known by then |
| Exploration (X) / confirmation (K) | The two random halves of the artists: X to look for patterns, K kept aside to check them |
| Feature | A signal turned into a model input, with an exact formula and a rule on which data it may use |
| Gate (G0 to G7) | The check that closes each stage; supervised gates are signed by the principal investigator |
| GA (general admission) | Tickets without an assigned seat, often standing on the floor near the stage |
| Holdout (HO-001) | All data after 2026-11-29, locked until Stage 6 and opened once |
| IC (information coefficient) | The weekly rank correlation between a signal and the later price change, averaged over weeks |
| Knife-edge | A result that passes the multiple-testing correction normally but fails when only the weeks holding most of the data are counted as independent |
| Forecast origin | The day a forecast is made from. For 1-week and 2-week horizons, one origin a week (Mondays) keeps each week's forecasts separate |
| Lifecycle | A show's price path from on-sale to show day, measured by days to show |
| Listing | One seller's offer of one or more tickets |
| Log change | The change in the logarithm of a price; 0.05 is about a 5% change |
| Materiality | Whether an effect is big enough to matter: here, at least 0.25 points per standard deviation |
| Median ask | The middle asking price across a show's listings at one moment. **The price this research studies** |
| Neutralized / normalized | A feature compared only with shows observed on the same day (normalized: as a z-score within countdown buckets; neutralized: after removing countdown and venue-size effects) |
| Point in time | A value at date t uses only data dated on or before t |
| Points | Percentage points of price change |
| Prior-run signal | A signal the owner's earlier analysis (2026-11-22) had already examined; it can only be confirmed on later data |
| Scoreable | A forecast whose outcome can be checked: a same-source price exists one horizon later (a day either side accepted) |
| Section / row | Where a seat is: an area of the venue, then a line of seats within it |
| Snapshot (data) | An immutable, hashed copy of the database at one moment (here 2026-11-29 18:02 UTC) |
| Snapshot vs series (Ticker) | Ticker's intraday reading vs its end-of-day daily series; they round differently and are never mixed in one price change |
| Standard deviation | The usual spread of a signal across shows; effects are given per standard deviation |
| Ticker | The data vendor (findticker.com) that watches the resale marketplaces |
| t-ratio | An effect divided by its uncertainty; above 2 in absolute value is roughly "unlikely to be luck" |
| VIF (variance inflation factor) | How much of a feature is already explained by the others; 1 is none, above 10 is a red flag |
| Vivid Seats | The retail resale marketplace (vividseats.com) whose median ask is the research target |
| Winsorizing | Capping the most extreme 1% of values at each end, so a few wild moves can't drive a result |
