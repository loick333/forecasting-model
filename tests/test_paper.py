import pandas as pd

from src import paper


def shows(day, sugg="buy_candidate", pred=10.0, missing=0):
    return pd.DataFrame([{"horizon": "1w", "dataiq_event_id": "E1", "company_event_id": "1", "artist": "A", "event_name": "A live",
                          "event_date": "2027-03-01T20:00:00", "suggestion": sugg, "ref_sale_price_7d": 100.0, "ask_get_in_sg": 80.0,
                          "pred_change_pct": pred, "p_beat_hurdle": 0.7, "outside_training_range": 1, "reason_text": "r",
                          "inputs_missing": missing}])


def test_opens_once_and_holds_first_week():
    book, led = paper.step(pd.DataFrame(), shows("2026-12-01"), "2026-12-01", "m")
    assert list(led["action"]) == ["open"] and len(book) == 1 and book.iloc[0]["quantity"] == 10.0
    book, led = paper.step(book, shows("2026-12-03"), "2026-12-03", "m")
    assert led.empty and len(book) == 1


def test_sells_at_check_when_prediction_falls_or_missing():
    book, _ = paper.step(pd.DataFrame(), shows("2026-12-01"), "2026-12-01", "m")
    b2, led = paper.step(book, shows("2026-12-08", "neutral", -1.0), "2026-12-08", "m")
    assert list(led["action"]) == ["close"] and b2.empty
    b3, led = paper.step(book, shows("2026-12-08", "neutral", 5.0, missing=1), "2026-12-08", "m")
    assert list(led["action"]) == ["close"]
