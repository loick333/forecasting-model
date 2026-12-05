---

# Section 5. Conclusions and next steps

**Where the answer stands.** Against the problem statement (Section 0.A):
1. **Statistically relevant signals.** One market-structure signal is robust: the gap between the median and the cheapest ask, which predicts that the gap closes. Spotify listener growth, short-term reversal, same-week listing growth and same-week follower growth pass but await confirmation in time (reversal and follower growth are also borderline). Most attention, calendar and venue signals are not relevant to price *changes*.
2. **Explainable models.** The eight inputs are ready. No model exists yet.
3. **Underlying reasons.**
   - **The likeliest mechanism** is that sellers adjust an over-stretched ask distribution as the show approaches. The data fits it but doesn't observe it directly.
   - **Demand (audience growth)** and **supply (new listings)** leave smaller or same-week traces.
   - **Seat location** matters for price levels.

**What it means for the business today.** Nothing clears the 7.5% break-even on its own: the largest forecasting effect is about 2% a week for a typical difference between shows. A seller should read the gap result as "an ask far above the cheapest ticket tends not to hold". For a buyer there is weaker evidence that the entry price tends to rise when the gap is wide, which still needs confirming. Whether combining the signals clears break-even for the best-ranked shows is the question for Stages 5 to 7.

**Next steps, in order:**
1. **Stage 5, in-sample models.** The smallest explainable model on the default features:
   - fitted walk-forward with the embargo;
   - compared with three benchmarks: "no change", the lifecycle curve and an autoregressive benchmark (D-039);
   - with an explicit rule for missing values.
2. **Stage 6, out-of-sample.** The principal investigator opens the holdout of data after 2026-11-29, once. This is also where the provisional signals are confirmed or rejected.
3. **Stage 7, robustness and the forward test.** Decay, stability by segment and collection mode, a fetch-time look-ahead test, and the **daily ranking**. Each morning, after the data delivery, every live show is scored and the ranking committed before outcomes are known, in shadow mode until G7.
   - **Still open:** which buy price and which sell price define the gain (Q-011). Stage 3 shows the two asks can move in opposite directions.
4. **Data that would change the answer:**
   - the 212-concert history (Q-003);
   - venue capacities (Q-004);
   - longer and Canadian price histories (Q-008);
   - seat-level asks over time (Q-009);
   - possibly DataIQ (Automatiq), whose sales feed and cross-marketplace price history are under assessment (Q-012).
