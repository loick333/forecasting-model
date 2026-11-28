---
type: synthesis
tags: [bas-canada, econometrics, risk, var, bootstrap, methods, reference]
created: 2026-11-21
updated: 2026-11-21
sources: []
---

# Bas Canada: Methods Primer (plain-language guide)

Companion to [[Price Modelling Brief]]. It explains, without assuming any statistics background, what each method in the brief does, why it's there, and where it comes from. Save it in the repo as `docs/MODELLING_PRIMER.md`.

Each method follows the same pattern: **what it is**, an **everyday picture**, and **why we use it here**. Formulas are kept out; the brief and the sources (Part 6) have them. "D. ch. X" refers to Danielsson (2011), *Financial Risk Forecasting*, the main reference for the risk part.

---

## Part 1. The project on one page

**Two goals.**
1. **Forecast ticket prices** 1 week and 1 month ahead: how much will the price move, and what's the chance it clears break-even or reaches the +20% sell point?
2. **Measure the risk of the tickets currently held:** how much could the inventory lose on a bad day or week, and which shows drive that?

**The approach.**
- Start from the owner's experience. Each hunch ("small venues do better") becomes a statement the data can confirm or reject.
- Keep the models simple enough that every result reads as a sentence ("a 10% jump in Spotify listeners comes with prices about 2% higher a month later").
- Judge every model only on forecasts it made without seeing the future, and compare it with a simple rule of thumb. If it doesn't beat the rule, say so.
- Write down every judgment call so it can be checked later.

**Scope.** The 150 artists the platform monitors, always including every artist the owner has traded; up to 500 for the parts that only need prices (Part 2.8).

---

## Part 2. The key ideas

### 2.1 Event time: the show's own clock
Every show has a life: tickets go on sale, prices move, the show happens, the ticket is worth nothing the next day. Instead of comparing shows by calendar date, we count each show's life backwards from the concert: day 0 is the show, day -30 is a month before. That way a show in March and a show in October can be compared at the same stage of their life.

### 2.2 Why the median price can lie, and the real estate fix
**The problem (composition bias).** Say a show has 100 tickets listed and the front rows sell first. The median listed price drops, even though no remaining seat got cheaper. It's like average house prices "falling" in a month when mostly small flats sold.

**The fix (hedonic model).** Price a ticket like a house: the show's value that day, plus a premium or discount for the row, section, general admission, obstructed view or accessible seating. The model estimates those premiums ("rows 1 to 5: +18%") and gives a **price index that holds seat quality fixed**. That index is what the models forecast. *Sources:* Rosen (1974); Eurostat (2013).

**Alternative (repeat sales).** Follow the same seats over time and look at how their own price changes, the way Case-Shiller house indices track the same house. Only possible if listings can be followed day to day; the agent checks this. *Sources:* Bailey, Muth and Nourse (1963); Case and Shiller (1987).

### 2.3 Testing fairly
**Walk-forward test.** The model is used the way it would be in real life:
1. Train it on weeks 1 to 20, forecast week 21.
2. Move one week: train on weeks 1 to 21, forecast week 22.
3. Repeat to the end.

*Everyday picture:* you judge a weather forecaster on tomorrow's weather, not on how well they "predict" last week. *Source:* Hyndman and Athanasopoulos (2021).

**Embargo.** A 1-month forecast made in week 18 only finds out if it was right in week 22. So when forecasting week 21, that week-18 outcome can't be used yet. Otherwise the model quietly peeks at the future.

**Locked holdout.** The most recent ~20% of the data is set aside and used only once, at the very end. *Everyday picture:* an exam paper kept in a locked drawer; if you practise on it, your exam score means nothing (D. ch. 8.5).

### 2.4 The benchmark: "prices follow their usual path"
Tickets tend to follow a typical path as the show approaches (a kind of seasonality, but counted in days before the show). The **lifecycle-curve benchmark** forecasts every show using only that path: "an arena show 30 days out usually moves +4% in the next month, so forecast +4%".

The models also include this path. The benchmark answers a different question: **once you know the usual path, do Spotify, supply, added dates and the rest add anything?** Without this test, a model could look impressive while all its skill comes from the calendar.

Two other simple rules are also checked: "no change" (forecast 0%), and for probability models, "always predict the historical share of shows that rose".

### 2.5 Overfitting: memorizing instead of learning
With many signals, a model can find patterns that were pure coincidence in the past and fail on new data. *Everyday picture:* a student who memorizes last year's exam answers instead of learning the subject. The brief guards against it by keeping models small, tying every variable to a hypothesis, and judging everything on the walk-forward test.

### 2.6 Scoring the forecasts
- **MAE (mean absolute error):** the average size of a miss. Forecast +5%, actual -3%: an 8-point miss. MAE 6% means forecasts are off by 6 points on average. Lower is better.
- **Brier score** (for probabilities): the average squared miss. Say 70% and it happens: small penalty (0.09). Say 70% and it doesn't: big penalty (0.49). Always saying 50% scores 0.25, so a useful model must do better. Lower is better.
- **AUC:** take a show that rose and one that didn't. AUC is the chance the model rated the riser higher. 0.5 is a coin flip, 1 is perfect; 0.6 to 0.7 is already useful in noisy markets. It measures ranking (which shows to buy first).
- **Calibration:** does "70%" really happen about 70% of the time? This matters most when money is on the line.
- **Diebold-Mariano test:** a check of whether one model's misses are smaller than another's by more than luck would explain. *Source:* Diebold and Mariano (1995).

### 2.7 The bootstrap: error bars for the test results
The walk-forward gives numbers like "model misses by 6.1%, benchmark by 6.8%". The bootstrap answers: **if we had observed a different stretch of weeks, would the model still win?**

How it works:
1. The walk-forward produces a list of forecast records. One record = one show, one week, one horizon: the forecast, what happened, and the miss.
2. Cut the timeline into runs of consecutive weeks (blocks), keeping every show's record from those weeks together and in order.
3. Draw blocks at random, with replacement, and lay them end to end until you have a timeline as long as the original. Recompute the score.
4. Repeat about 2,000 times. The spread of scores is the error bar. The share of rounds where the model beats the benchmark tells you how reliable its edge is (94% = solid, 55% = basically a tie).

Why blocks and not single records: records from the same week (and neighbouring weeks) are related. Shuffling them one by one breaks those links and makes the error bars look far too tight. Block lengths are random (mostly short, a few long), which makes the result less sensitive to the exact length chosen.

What it is not: it doesn't make the model better or create new information. It shows how uncertain the result is, and usually that it's less certain than it looks. For risk, the same idea reshuffles **price changes**, never price levels: a $400 stadium price means nothing for an $80 club show. *Sources:* Politis and Romano (1994); Politis and White (2004); Lahiri (2003).

### 2.8 Which artists, and how they're chosen
Analysing every tracked artist would be slow and expensive. And Spotify, social and Wikipedia numbers only exist for the **150 artists the platform monitors**: the others have prices but no audience signals. So there are two sets:
- **Models that use audience signals** work on the monitored artists plus every artist the owner has traded. Traded artists who aren't monitored (in November 2026: Oasis, Sasha Keable, Ashe) are modelled with prices only, until the owner adds them to the monitor list.
- **Parts that only need prices** (the usual price path, how jumpy prices are, how shows move together) can use up to 500 artists, picked like this:
1. Every artist the owner has held or bought (always in).
2. Every artist on the Favorites list.
3. The rest: artists with the most usable price history, spread evenly across small, medium and large venues so small-venue acts aren't crowded out.

The one thing it must not do is choose artists **because of how their prices turned out**. That would build the answer into the sample, like judging a fund manager only on the stocks that went up.

---

## Part 3. The forecasting models

### 3.1 Regression
**What:** estimates how much each factor moves the price, holding the others fixed. "Shows at small venues rise 3% more over a month than at large venues, for the same artist popularity and days to show."
**Why here:** the clearest way to test each hypothesis and read its size in plain English. *Source:* Wooldridge (2010).

Two kinds:
- **What makes a show expensive** (A1): compares shows at the same stage (e.g. 30 days out).
- **How prices move** (A2): forecasts the change over the next week or month.

### 3.2 Probability models (logit / probit)
**What:** instead of "how much will it move?", they answer "what's the chance of X?". Here, three versions:
1. The chance the price **clears break-even** by the horizon (about 7.5% in a week, 8.4% in a month, after the 6.8% fee and loan interest).
2. The chance the price **touches +20%** at any point in the week or month, since that's when the owner sells.
3. The chance it simply rises, for reference.

Results read as "each extra 10% of Spotify growth adds 3 points to the chance of clearing break-even". Logit and probit are two nearly identical ways of doing this; both are run as a cross-check. *Source:* Wooldridge (2010), ch. 15.

### 3.3 Weekly feedback model (VAR, vector autoregression)
**What:** follows several weekly series per artist together (their price index, Spotify growth, Wikipedia attention, number of listings) and lets each one help forecast the others.
**Everyday picture:** a set of gears turning each other. Does a Spotify jump turn the price gear a few weeks later? Does a price jump bring more listings?
Three outputs:
- **"Does X help predict Y?"** (Granger test): does knowing last week's Spotify growth improve the price forecast?
- **"If X jumps, what happens next?"** (impulse response): the path of prices over the following weeks after a sudden Spotify jump.
- **"What explains the surprises?"** (variance decomposition): the share of unexpected price moves traced back to each series.

Not to be confused with **VaR** (value at risk), the risk measure. *Sources:* Lütkepohl (2005); Hamilton (1994).

### 3.4 Summarizing many signals: PCA, and the versions that look at prices
**The problem.** The platform collects many audience signals per artist: Spotify listeners and followers, TikTok, Instagram, YouTube, Wikipedia views, Google Trends. Many of them rise and fall together. Putting them all in a model is like asking ten people who read the same newspaper for their opinion: it sounds like ten voices, but it's closer to one.

**What PCA does (principal component analysis).** It turns many signals that move together into a few summary scores (the "components"). The first score captures the biggest shared movement, the second the next biggest that the first one missed, and so on. Each signal gets a weight in each score, and those weights tell you what the score means: if Spotify, TikTok and Instagram growth all weigh heavily on the first score, call it "overall audience momentum".

*Everyday picture:* a school report with fifteen grades. PCA might find that most of the variation comes down to two things, "good at sciences" and "good at languages". Two numbers summarize fifteen, and you can see which grades are really telling you the same thing.

**What it's used for here (a check in the data audit).**
- Spot signals that duplicate each other (listeners vs followers, Wikipedia vs Google Trends), so the models don't count the same news twice (3.5).
- Check that the signals fall into the groups the hypotheses assume: audience, attention, supply.
- Set the weights of a single "demand score" that combines a group of signals. If the weights come out nearly equal, a plain average is used: it's easier to explain.

**What it can't do: tell you which signals predict prices.** PCA only looks at how the signals move with each other. It never looks at ticket prices. The biggest shared movement can be useless for forecasting, and a small leftover movement can be the one that matters (Jolliffe 1982). *Everyday picture:* sorting job applicants by what most of their CVs have in common tells you nothing about who will do the job well.

**How it's done properly.**
- **On weekly changes, not levels.** Audience numbers mostly grow over time, so on levels the first score would just be "time passing".
- **Each signal put on the same scale first.** Otherwise followers counted in millions would drown out a growth rate counted in percent.
- **Only on data available at the time,** re-done for each training period of the walk-forward test (2.3). Done once on all the data, it would quietly use the future.
- **Missing data handled openly.** Google Trends stops on Nov 16, 2026, and many small acts have no Wikipedia page. The agent reports what's left out instead of filling gaps silently.
- **Checked for stability.** If the weights change a lot from one period to the next, the scores aren't reliable enough to use.

**The versions that do look at prices (Model A3, a cross-check).** To find out which signals actually help forecast, the brief tests three published methods that build the summary scores with the price in mind:
- **Targeted predictors:** first keep only the signals that showed some forecasting power for the price, then summarize those (Bai and Ng 2008). *Everyday picture:* shortlist candidates on relevant experience before comparing them.
- **Scaled PCA:** before summarizing, give each signal a weight that depends on how well it forecast prices on its own, so useless signals fade out (Huang et al. 2022).
- **Three-pass regression filter / partial least squares:** builds the scores directly to forecast the price (Kelly and Pruitt 2015).

All of them are judged like every other model: on forecasts made without seeing the future, against the "usual path" benchmark (2.4) and against the simple hypothesis regression (A2). Two possible outcomes, both useful:
- **A cross-check wins:** the simple model is missing something, and the agent names the signals behind the gain so they can be added in an explainable way.
- **None wins:** the handful of signals chosen from the owner's hunches is enough. This is the more likely outcome.

These scores never become the main model: "component 2 rose by 1" doesn't read as a sentence the owner can act on. *Sources:* Jolliffe (2002); Jolliffe and Cadima (2016); Stock and Watson (2002); Bai and Ng (2002, 2008); Huang et al. (2022); Kelly and Pruitt (2015).

### 3.5 Keeping the models honest
- **Signals that say the same thing (multicollinearity).** Spotify listeners and Spotify followers rise together, so the model can't tell which one matters, and its estimates swing wildly. *Everyday picture:* two thermometers in the same room; you learn nothing extra from the second. Fix: keep one, or combine them into a single demand score (3.4 shows how PCA helps set it up).
- **Counting the same news twice (serial correlation).** A 1-month change measured every week overlaps the next three weeks' measurements. Treating them as independent overstates confidence.
- **Uneven noise (heteroskedasticity).** Prices are much jumpier near the show than months before.
- **The fix for both: honest error bars** ("clustered" and "robust" standard errors). They don't change the estimates, only how sure we claim to be, and usually make us less sure. *Sources:* Cameron and Trivedi (2005); Newey and West (1987); Driscoll and Kraay (1998).
- **Trends that fool models (stationarity).** Two series that both drift upward look related even when they aren't. The agent checks for this and works with changes instead of levels.
- **Automatic second opinion (LASSO).** A method that tries all candidate signals and switches off the weak ones. Used only to challenge the hand-built models, not to replace them. *Source:* Tibshirani (1996).

### 3.6 Machine learning: deferred
Tools like XGBoost are still among the strongest for this kind of data, but they're hard to explain. They're left out for now. Later they could measure how much accuracy the simple models give up.

---

## Part 4. The risk model

### 4.1 VaR and ES, with an example
Suppose (for illustration) the inventory is worth $150,000, the 1-day **VaR** at 5% is $6,000 and the **ES** is $9,000:
- On 19 days out of 20, the loss is smaller than $6,000.
- On the worst 1 day in 20, it's bigger; on those days the loss averages $9,000.

VaR is a line in the sand; ES tells you how deep the bad days go. ES is also called CVaR. *Source:* D. ch. 4.

### 4.2 Treating shows like stocks, with four adjustments
Each show is like a company and each ticket like a share. But:
1. **Tickets expire.** Risk changes as the show gets closer, so price moves are compared between shows at the same days-to-show.
2. **Seats differ.** A front-row seat and a back-row seat are different "share classes".
3. **Prices are asking prices**, not completed sales, and some days have no listings.
4. **Getting stuck.** An unsold ticket near the show can only be dumped. A daily risk number misses this, so it gets its own "what if" scenario.

Interest on the loan is added to the losses (about 0.23% of cost per week).

### 4.3 How jumpy prices are (volatility)
**EWMA:** a running estimate of how much prices typically move, where recent days count more than old ones (yesterday counts 6%, older days fade away). Estimated separately for each stage of a show's life and each venue tier. *Source:* D. ch. 2.

### 4.4 The ways to estimate VaR and ES
- **Historical simulation (the "histogram"), headline.** Take every past day's price moves, apply them to today's tickets, and line up the resulting gains and losses from best to worst. The 5% VaR is the loss 1 in 20 of the way from the worst end. No assumptions about the shape of risk. *Source:* D. ch. 5.2.
  - **Filtered version:** past moves are first scaled to today's level of jumpiness for each ticket's stage of life, so a ticket 5 days out isn't treated like one 60 days out. *Sources:* Hull and White (1998); Barone-Adesi, Giannopoulos and Vosper (1999).
  - **Factor version:** most tickets don't have enough history of their own, so it replays past moves of the shared factors (market, city, artist; see 4.5) instead.
- **Student-t, headline.** Assumes losses follow a bell curve with "fat tails": big moves happen more often than in a normal bell curve. Its tail thickness is estimated from the data. *Source:* D. ch. 5.3.
- **Comparison methods** (reported alongside):
  - *Normal bell curve:* likely to understate risk; the gap to the Student-t shows how much fat tails matter.
  - *Age-weighted history:* like the histogram, but recent days count more. *Source:* Boudoukh, Richardson and Whitelaw (1998).
  - *Adjusted bell curve (Cornish-Fisher):* a normal bell curve bent to match the lopsidedness and fat tails seen in the data. *Source:* Favre and Galeano (2002).
  - *Extreme value theory:* specialized for very rare disasters; needs far more history than exists now, so not used yet (D. ch. 9).
- **Monte Carlo, last, flagged as expensive.** Simulate 100,000 possible tomorrows from a fitted model, value the tickets in each, and count the losses. Flexible but slow, and only as good as the model behind it. *Source:* D. ch. 7.

### 4.5 How shows move together (correlation), with little shared history
**The problem.** Many tickets in the inventory haven't been on sale at the same time for long, so you can't measure directly how each pair moves together.

**The solution: describe shows by what they share (factor model).** Every show has a date, a city, a country, an artist, a venue tier. The model learns from **all tracked shows** how much shows in the same city, by the same artist or in the same month tend to move together, then applies that to the tickets held. A show that went on sale yesterday already has a city and an artist, so it's covered from day one. Equity risk models handle newly listed stocks the same way.

The shared factors:
- **Market:** everything moving together on a given day.
- **Country** and **city**.
- **Artist** (if the artist has at least 2 shows).
- **City-month:** shows in the same city in the same month compete for the same buyers (this one could even pull prices in opposite directions).
- **Final fortnight** and **venue tier:** added only if they improve the risk test.

**The check.** For the few pairs of shows that *do* have a long shared history, compare how they actually moved together with what the factor model predicts. Big gaps mean a missing factor. *Sources:* Grinold and Kahn (2000); Connor (1995); Higham (2002).

**Simpler fallbacks reported alongside:** assume all shows by one artist move together and pick one number for everything else; and two extremes, everything moves together (worst case) or nothing does (best case).

### 4.6 What else is in the risk report
- **Which shows drive the risk:** each show's share of the losses on the bad days. These shares add up to the total. *Source:* McNeil, Frey and Embrechts (2015).
- **"What if" scenarios (stress tests):** a show cancelled (refunded by the marketplace, so mostly the interest is lost), an added date announced, the worst week the market has seen, being stuck with tickets near the show, and a whole run of one artist's shows hit at once (in November 2026, P!NK's Las Vegas dates are about 72% of the inventory at cost). *Source:* Berkowitz (2000); D. ch. 8.6.
- **The loan:** inventory at cost against the $200,000 limit, interest per week, and whether a bad week would eat the remaining room.

### 4.7 Checking the risk model against reality
A 5% VaR should be exceeded on about 1 day in 20. The owner's own trading history only starts in November 2026, too short to test on. So the agent takes **today's inventory**, replays it through the market's past price moves, and counts:
- **Too many breaches:** the model underestimates risk. **Too few:** it overestimates. Between 0.8 and 1.2 times the expected count is good (D. ch. 8.1.4).
- **Breaches bunched together** mean the model reacts too slowly when markets turn.
- On breach days, the actual average loss should roughly match ES.
*Sources:* Kupiec (1995); Christoffersen (1998); D. ch. 8.

---

## Part 5. Costs and break-even, in numbers
- **Seller fee:** 6.8% of the resale price.
- **Loan:** $200,000 facility at 1% per month on what's drawn; at least 25% ($50,000) is always charged, so at least $500 a month. Above that, each ticket's cost carries 1% per month.
- **Break-even:** a ticket must sell about **7.3% above cost** to break even immediately, **7.5%** after a week, **8.4%** after a month.
- **Sell rule:** the owner sells at about 20 to 25% above cost. Careful with the dashboard: its "margin %" is a share of the **sale price**, before fees, so a 20% dashboard margin is 25% above cost. If that's before fees, he nets about 11% (at 20%, after a month); if it's after fees, the price needs to rise about 30%. The agent asks which.

---

## Part 6. Sources

### Textbooks
- **Danielsson, J. (2011). *Financial Risk Forecasting*. Wiley.** Main risk reference: stylized facts (ch. 1), volatility models (ch. 2 to 3), VaR and ES (ch. 4), historical simulation and bell-curve methods (ch. 5), Monte Carlo (ch. 7), backtesting and stress testing (ch. 8), extreme value theory (ch. 9), endogenous risk (ch. 10).
- **Wooldridge, J. M. (2010). *Econometric Analysis of Cross Section and Panel Data*, 2nd ed. MIT Press.** Regressions on panels, honest error bars, probability models.
- **Wooldridge, J. M. *Introductory Econometrics: A Modern Approach*. Cengage.** The gentlest introduction to the regression ideas used here.
- **Hamilton, J. D. (1994). *Time Series Analysis*. Princeton University Press.** VARs, trends, error bars for time series.
- **Lütkepohl, H. (2005). *New Introduction to Multiple Time Series Analysis*. Springer.** VARs, Granger tests, impulse responses.
- **Cameron, A. C. and Trivedi, P. K. (2005). *Microeconometrics: Methods and Applications*. Cambridge University Press.** Bootstrap, clustered error bars, probability models.
- **Stock, J. H. and Watson, M. W. (2019). *Introduction to Econometrics*, 4th ed. Pearson.** Accessible treatment of forecasting tests and time-series error bars.
- **Enders, W. (2014). *Applied Econometric Time Series*, 4th ed. Wiley.** Accessible time-series methods.
- **Jolliffe, I. T. (2002). *Principal Component Analysis*, 2nd ed. Springer.** The standard book on PCA, including its use in regression (ch. 8).
- **Hastie, T., Tibshirani, R. and Friedman, J. (2009). *The Elements of Statistical Learning*, 2nd ed. Springer.** LASSO, cross-validation, shrinkage.
- **Efron, B. and Tibshirani, R. (1993). *An Introduction to the Bootstrap*. Chapman & Hall.** Bootstrap foundations.
- **Lahiri, S. N. (2003). *Resampling Methods for Dependent Data*. Springer.** Block bootstraps.
- **McNeil, A. J., Frey, R. and Embrechts, P. (2015). *Quantitative Risk Management*, revised ed. Princeton University Press.** Fat-tailed risk, factor models, risk contributions.
- **Jorion, P. (2006). *Value at Risk*, 3rd ed. McGraw-Hill.** Risk mapping, risk contributions.
- **Eurostat (2013). *Handbook on Residential Property Price Indices*. Publications Office of the European Union.** Hedonic and repeat-sales price indices, composition bias.
- **Grinold, R. C. and Kahn, R. N. (2000). *Active Portfolio Management*, 2nd ed. McGraw-Hill.** Characteristics-based factor risk models.
- **Hyndman, R. J. and Athanasopoulos, G. (2021). *Forecasting: Principles and Practice*, 3rd ed. OTexts.** Walk-forward testing (free online).

### Papers
- Arellano, M. and Bover, O. (1995). Another look at the instrumental variable estimation of error-components models. *Journal of Econometrics*, 68(1).
- Bai, J. and Ng, S. (2002). Determining the number of factors in approximate factor models. *Econometrica*, 70(1), 191-221.
- Bai, J. and Ng, S. (2008). Forecasting economic time series using targeted predictors. *Journal of Econometrics*, 146(2), 304-317.
- Bailey, M. J., Muth, R. F. and Nourse, H. O. (1963). A regression method for real estate price index construction. *Journal of the American Statistical Association*, 58(304).
- Barone-Adesi, G., Giannopoulos, K. and Vosper, L. (1999). VaR without correlations for portfolios of derivative securities. *Journal of Futures Markets*, 19(5).
- Berkowitz, J. (2000). A coherent framework for stress testing. *Journal of Risk*, 2.
- Boudoukh, J., Richardson, M. and Whitelaw, R. (1998). The best of both worlds. *Risk*, 11(5).
- Cameron, A. C., Gelbach, J. B. and Miller, D. L. (2011). Robust inference with multiway clustering. *Journal of Business and Economic Statistics*, 29(2).
- Campbell, J. Y. and Thompson, S. B. (2008). Predicting excess stock returns out of sample. *Review of Financial Studies*, 21(4).
- Case, K. E. and Shiller, R. J. (1987). Prices of single-family homes since 1970: new indexes for four cities. *New England Economic Review*, September/October.
- Christoffersen, P. F. (1998). Evaluating interval forecasts. *International Economic Review*, 39.
- Connor, G. (1995). The three types of factor models: a comparison of their explanatory power. *Financial Analysts Journal*, 51(3).
- Dickey, D. A. and Fuller, W. A. (1979). Distribution of the estimators for autoregressive time series with a unit root. *Journal of the American Statistical Association*, 74.
- Diebold, F. X. and Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business and Economic Statistics*, 13(3).
- Driscoll, J. C. and Kraay, A. C. (1998). Consistent covariance matrix estimation with spatially dependent panel data. *Review of Economics and Statistics*, 80(4).
- Engle, R. (2002). Dynamic conditional correlation. *Journal of Business and Economic Statistics*, 20(3).
- Engle, R. and Kelly, B. (2012). Dynamic equicorrelation. *Journal of Business and Economic Statistics*, 30(2).
- Fama, E. F. and MacBeth, J. D. (1973). Risk, return, and equilibrium: empirical tests. *Journal of Political Economy*, 81(3).
- Favre, L. and Galeano, J.-A. (2002). Mean-modified value-at-risk optimization with hedge funds. *Journal of Alternative Investments*, 5(2).
- Harvey, A. C. (1976). Estimating regression models with multiplicative heteroscedasticity. *Econometrica*, 44(3).
- Harvey, D., Leybourne, S. and Newbold, P. (1997). Testing the equality of prediction mean squared errors. *International Journal of Forecasting*, 13(2).
- Higham, N. J. (2002). Computing the nearest correlation matrix: a problem from finance. *IMA Journal of Numerical Analysis*, 22(3).
- Holtz-Eakin, D., Newey, W. and Rosen, H. S. (1988). Estimating vector autoregressions with panel data. *Econometrica*, 56(6).
- Huang, D., Jiang, F., Li, K., Tong, G. and Zhou, G. (2022). Scaled PCA: a new approach to dimension reduction. *Management Science*, 68(3), 1678-1695.
- Hull, J. and White, A. (1998). Incorporating volatility updating into the historical simulation method for value-at-risk. *Journal of Risk*, 1(1).
- Johansen, S. (1991). Estimation and hypothesis testing of cointegration vectors in Gaussian vector autoregressive models. *Econometrica*, 59(6).
- Jolliffe, I. T. (1982). A note on the use of principal components in regression. *Journal of the Royal Statistical Society C (Applied Statistics)*, 31(3), 300-303.
- Jolliffe, I. T. and Cadima, J. (2016). Principal component analysis: a review and recent developments. *Philosophical Transactions of the Royal Society A*, 374, 20150202.
- Kelly, B. and Pruitt, S. (2015). The three-pass regression filter: a new approach to forecasting using many predictors. *Journal of Econometrics*, 186(2), 294-316.
- Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *Annals of Statistics*, 17(3).
- Kupiec, P. (1995). Techniques for verifying the accuracy of risk measurement models. *Journal of Derivatives*, 3(2).
- Kwiatkowski, D., Phillips, P., Schmidt, P. and Shin, Y. (1992). Testing the null hypothesis of stationarity against the alternative of a unit root. *Journal of Econometrics*, 54.
- Ledoit, O. and Wolf, M. (2004). A well-conditioned estimator for large-dimensional covariance matrices. *Journal of Multivariate Analysis*, 88(2).
- Love, I. and Zicchino, L. (2006). Financial development and dynamic investment behavior: evidence from panel VAR. *Quarterly Review of Economics and Finance*, 46(2).
- Meinshausen, N. and Bühlmann, P. (2010). Stability selection. *Journal of the Royal Statistical Society B*, 72(4).
- Newey, W. K. and West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. *Econometrica*, 55(3).
- Nickell, S. (1981). Biases in dynamic models with fixed effects. *Econometrica*, 49(6).
- Politis, D. N. and Romano, J. P. (1994). The stationary bootstrap. *Journal of the American Statistical Association*, 89(428).
- Politis, D. N. and White, H. (2004). Automatic block-length selection for the dependent bootstrap. *Econometric Reviews*, 23(1). (Correction: Patton, Politis and White, 2009.)
- Rosen, S. (1974). Hedonic prices and implicit markets: product differentiation in pure competition. *Journal of Political Economy*, 82(1).
- Stock, J. H. and Watson, M. W. (2002). Macroeconomic forecasting using diffusion indexes. *Journal of Business and Economic Statistics*, 20(2), 147-162.
- Tibshirani, R. (1996). Regression shrinkage and selection via the lasso. *Journal of the Royal Statistical Society B*, 58(1).
