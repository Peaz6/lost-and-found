from datetime import date

from app.matching import score


def item(**kw):
    base = dict(category="Wallet", place="Library", event_date=date(2026, 12, 20), title="Black wallet", description="leather wallet")
    return base | kw


def test_same_item_scores_high():
    assert score(item(), item(event_date=date(2026, 12, 21))) >= 60


def test_different_item_scores_low():
    assert score(item(), item(category="Phone", place="Canteen", event_date=date(2026, 12, 1), title="iPhone", description="blue case")) < 60
