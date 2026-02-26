from datetime import date

from app.schemas.schemas import Recommendation, StrategyConfigSchema
from app.services.market import get_provider


class RecommendationEngine:
    def __init__(self, config: StrategyConfigSchema):
        self.config = config
        self.provider = get_provider()

    def recommend_for_symbol(self, symbol: str) -> list[Recommendation]:
        spot = self.provider.get_quote(symbol)["price"]
        chain = self.provider.get_option_chain(symbol, date.today())
        earnings = self.provider.get_earnings_calendar(symbol)
        recs: list[Recommendation] = []
        for c in chain:
            dte = (c.expiry - date.today()).days
            if not (7 <= dte <= 30):
                continue
            premium = (c.bid + c.ask) / 2
            premium_yield = premium / (spot * 100)
            annualized = premium_yield * (365 / dte)
            prob = abs(c.delta)
            if c.open_interest < self.config.min_open_interest or c.volume < self.config.min_volume:
                continue
            if annualized < self.config.min_annualized_yield or prob > self.config.max_assignment_probability:
                continue
            earnings_safety = 1.0
            if earnings:
                ed = (earnings - c.expiry).days
                if -self.config.avoid_earnings_after_days <= ed <= self.config.avoid_earnings_before_days:
                    earnings_safety = 0.0
            moneyness = (c.strike - spot) / spot
            delta_mid = (self.config.target_delta_min + self.config.target_delta_max) / 2
            delta_fit = max(0, 1 - abs(prob - delta_mid) / delta_mid)
            liquidity = min(1.0, (c.open_interest / 1000 + c.volume / 100) / 2)
            distance = max(0, 1 - abs(moneyness - 0.04) / 0.1)
            yscore = min(1, annualized / 0.25)
            w = self.config.score_weights
            score = (
                yscore * w["yield"]
                + delta_fit * w["delta_fit"]
                + liquidity * w["liquidity"]
                + distance * w["distance"]
                + earnings_safety * w["earnings_safety"]
            )
            recs.append(
                Recommendation(
                    contract=c,
                    spot=spot,
                    dte=dte,
                    premium=round(premium, 3),
                    premium_yield_pct=round(premium_yield * 100, 3),
                    annualized_yield_pct=round(annualized * 100, 2),
                    moneyness_pct=round(moneyness * 100, 2),
                    prob_itm_proxy=round(prob * 100, 1),
                    score=round(score, 4),
                    explanation=(
                        f"Selected for balanced annualized yield ({annualized*100:.1f}%), "
                        f"delta proxy {prob*100:.1f}% and liquidity OI {c.open_interest}/vol {c.volume}."
                    ),
                )
            )
        recs.sort(key=lambda r: r.score, reverse=True)
        return recs[:3]
