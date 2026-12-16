import math

from src import rules as R


def test_buy_candidate_above_hurdle():
    assert R.entry(math.log(1.08), 0.3, False, 60).suggestion == "buy_candidate"


def test_buy_candidate_by_probability():
    assert R.entry(0.01, 0.6, False, 60).suggestion == "buy_candidate"


def test_no_view_when_inputs_missing_or_unlinked_or_too_close():
    assert R.entry(0.2, 0.9, True, 60).suggestion == "no_view"
    assert R.entry(0.2, 0.9, False, 60, linked=False).suggestion == "no_view"
    assert R.entry(0.2, 0.9, False, 6).suggestion == "no_view"
    assert R.entry(0.2, 0.9, False, 7).suggestion == "buy_candidate"


def test_labels_only_below_hurdle():
    assert R.entry(-0.05, 0.1, False, 60, top_fifth=0.03, bottom_fifth=-0.04).suggestion == "avoid"
    assert R.entry(0.04, 0.1, False, 60, top_fifth=0.03, bottom_fifth=-0.04).suggestion == "watch"
    assert R.entry(0.0, 0.1, False, 60, top_fifth=0.03, bottom_fifth=-0.04).suggestion == "neutral"


def test_exit_holds_first_week_and_between_checks():
    assert R.exit_(3, 60, -0.5).suggestion == "hold"
    assert R.exit_(3, 60, -0.5).next_check_in_days == 4
    assert R.exit_(9, 60, -0.5).suggestion == "hold"


def test_exit_at_check_follows_prediction():
    assert R.exit_(7, 60, 0.01).suggestion == "hold"
    assert R.exit_(14, 60, -0.01).suggestion == "sell_now"
    assert R.exit_(7, 60, 0.0).suggestion == "sell_now"


def test_exit_forced_before_show():
    assert R.exit_(7, 13, 0.5).suggestion == "sell_now"
    assert R.exit_(7, 14, 0.5).suggestion == "hold"
    assert R.exit_(10, 10, 0.5).suggestion == "hold"  # sells only on check days, as tested
    assert R.exit_(7, 3, 0.5).suggestion == "sell_now"
