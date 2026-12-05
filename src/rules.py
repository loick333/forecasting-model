"""Buy and sell rule, as tested in 008 amendment 1 (plan b0757fd, results 6cdf552). Pure functions, no data access.

Entry (show level, 1-week horizon): a buy candidate when the frozen 1-week formula predicts a rise in the sale price
of the same seats above the 1-week break-even (log 1.075), or the 1-week logit gives a chance above 0.5 of that rise.
Exit (a held position): checked every 7 days from purchase. At a check, hold another week while the predicted 1-week
change is above HOLD_THRESHOLD; otherwise sell. Always sell at the last check before the show from which another week of holding would end less than 7 days before it
(a position bought less than two weeks before the show is sold at its first check, as in the test).
The "top fifth" and "bottom fifth" labels are descriptive only (untested as rules)."""
from __future__ import annotations

import math
from dataclasses import dataclass

RULE_VERSION = "rule-v1 (008 amendment 1, b0757fd)"
HURDLE_1W = math.log(1.075)      # constitution section 11: break-even about 7.5% at 1 week
HOLD_THRESHOLD = 0.0             # tested primary (E-1199); +1%/week also tested (E-1200)
MIN_DAYS_BEFORE_SHOW = 7
CHECK_EVERY = 7


@dataclass(frozen=True)
class Entry:
    suggestion: str   # buy_candidate | watch | neutral | avoid | no_view
    reason: str


def entry(pred_1w: float | None, p_beat: float | None, inputs_missing: bool, days_to_show: int,
          linked: bool = True, top_fifth: float | None = None, bottom_fifth: float | None = None) -> Entry:
    if not linked:
        return Entry("no_view", "event not linked reliably")
    if inputs_missing:
        return Entry("no_view", "fewer than 5 sales last week: outside the tested population")
    if pred_1w is None or not math.isfinite(pred_1w):
        return Entry("no_view", "outside the model's range (e.g. under 15 days to the show)")
    if days_to_show < CHECK_EVERY:
        return Entry("no_view", "less than a week to the show")
    if pred_1w > HURDLE_1W or (p_beat is not None and p_beat > 0.5):
        return Entry("buy_candidate", "predicted rise above the 7.5% break-even")
    if bottom_fifth is not None and pred_1w <= bottom_fifth:
        return Entry("avoid", "bottom fifth of today's predictions (label only)")
    if top_fifth is not None and pred_1w >= top_fifth:
        return Entry("watch", "top fifth of today's predictions, below break-even (label only)")
    return Entry("neutral", "no signal either way")


@dataclass(frozen=True)
class Exit:
    suggestion: str   # hold | sell_now | no_view
    next_check_in_days: int | None
    reason: str


def exit_(days_held: int, days_to_show: int, pred_1w: float | None) -> Exit:
    if days_held < 0 or days_to_show < 0:
        return Exit("no_view", None, "invalid dates")
    if days_held < CHECK_EVERY:
        return Exit("hold", CHECK_EVERY - days_held, "first week: the rule holds at least 7 days")
    if days_held % CHECK_EVERY:
        return Exit("hold", CHECK_EVERY - days_held % CHECK_EVERY, "between weekly checks")
    if days_to_show - CHECK_EVERY < MIN_DAYS_BEFORE_SHOW:
        return Exit("sell_now", None, "last check at least a week before the show")
    if pred_1w is None or not math.isfinite(pred_1w):
        return Exit("no_view", None, "no prediction at this check")
    if pred_1w > HOLD_THRESHOLD:
        return Exit("hold", CHECK_EVERY, "predicted rise next week")
    return Exit("sell_now", None, "predicted fall next week")
