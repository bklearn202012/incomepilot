from datetime import date, timedelta

from app.schemas.schemas import RollInput, StrategyConfigSchema
from app.services.recommendation import RecommendationEngine
from app.services.roll import RollEngine


def cfg():
    return StrategyConfigSchema()


def test_recommendations_return_top_three():
    recs = RecommendationEngine(cfg()).recommend_for_symbol("TSLA")
    assert len(recs) == 3


def test_recommendation_sorted_by_score():
    recs = RecommendationEngine(cfg()).recommend_for_symbol("META")
    assert recs[0].score >= recs[1].score


def test_recommendation_filters_by_delta_cap():
    c = cfg()
    c.max_assignment_probability = 0.2
    recs = RecommendationEngine(c).recommend_for_symbol("AAPL")
    assert all(r.prob_itm_proxy <= 20 for r in recs)


def test_recommendation_dte_bounds():
    recs = RecommendationEngine(cfg()).recommend_for_symbol("AMZN")
    assert all(7 <= r.dte <= 30 for r in recs)


def test_recommendation_yield_positive():
    recs = RecommendationEngine(cfg()).recommend_for_symbol("QQQ")
    assert all(r.annualized_yield_pct > 0 for r in recs)


def test_roll_accept_assignment_deep_itm():
    engine = RollEngine(cfg())
    payload = RollInput(
        symbol="TSLA",
        strike=180,
        expiry=date.today() + timedelta(days=1),
        sold_price=6,
        current_option_price=30.1,
        current_spot=220,
        days_to_expiry=1,
    )
    result = engine.decide(payload)
    assert result.action in ["Accept assignment", "Roll out", "Roll up & out"]


def test_roll_close_when_premium_captured():
    engine = RollEngine(cfg())
    payload = RollInput(
        symbol="TSLA",
        strike=230,
        expiry=date.today() + timedelta(days=8),
        sold_price=3,
        current_option_price=0.4,
        current_spot=210,
        days_to_expiry=8,
    )
    assert engine.decide(payload).action == "Close"


def test_roll_hold_default():
    engine = RollEngine(cfg())
    payload = RollInput(
        symbol="QQQ",
        strike=460,
        expiry=date.today() + timedelta(days=14),
        sold_price=2,
        current_option_price=1.4,
        current_spot=440,
        days_to_expiry=14,
    )
    assert engine.decide(payload).action == "Hold"


def test_roll_alternatives_max_three():
    engine = RollEngine(cfg())
    payload = RollInput(
        symbol="META",
        strike=500,
        expiry=date.today() + timedelta(days=5),
        sold_price=5,
        current_option_price=7,
        current_spot=508,
        days_to_expiry=5,
    )
    assert len(engine.decide(payload).alternatives) <= 3


def test_roll_respects_max_roll_debit():
    c = cfg()
    c.max_roll_debit = 0.0
    engine = RollEngine(c)
    payload = RollInput(
        symbol="AAPL",
        strike=200,
        expiry=date.today() + timedelta(days=3),
        sold_price=1,
        current_option_price=4,
        current_spot=205,
        days_to_expiry=3,
    )
    assert all(a.net_credit >= 0 for a in engine.decide(payload).alternatives)


def test_roll_gamma_risk_can_roll():
    engine = RollEngine(cfg())
    payload = RollInput(
        symbol="TSLA",
        strike=190,
        expiry=date.today() + timedelta(days=3),
        sold_price=2,
        current_option_price=24,
        current_spot=220,
        days_to_expiry=3,
    )
    assert engine.decide(payload).action in ["Roll out", "Roll up & out", "Accept assignment"]
