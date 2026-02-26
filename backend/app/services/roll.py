from datetime import date

from app.schemas.schemas import RollAlternative, RollDecision, RollInput, StrategyConfigSchema
from app.services.market import get_provider


class RollEngine:
    def __init__(self, config: StrategyConfigSchema):
        self.config = config
        self.provider = get_provider()

    def decide(self, payload: RollInput) -> RollDecision:
        intrinsic = max(0, payload.current_spot - payload.strike)
        extrinsic = payload.current_option_price - intrinsic
        deep_itm = payload.current_spot > payload.strike * 1.03
        gamma_risk = payload.days_to_expiry <= 5 and deep_itm

        alternatives = self._find_rolls(payload)

        if payload.days_to_expiry <= 2 and deep_itm and extrinsic < 0.2:
            if alternatives and alternatives[0].net_credit >= 0:
                return RollDecision(
                    action="Roll up & out" if alternatives[0].strike > payload.strike else "Roll out",
                    explanation="Near expiry deep ITM with little extrinsic, rolling only because net credit is available.",
                    chosen_roll=alternatives[0],
                    alternatives=alternatives,
                )
            return RollDecision(
                action="Accept assignment",
                explanation="Deep ITM with minimal extrinsic near expiry; assignment is economically efficient.",
                alternatives=alternatives,
            )
        if gamma_risk and alternatives:
            return RollDecision(
                action="Roll out",
                explanation="Gamma risk elevated near expiry while ITM; extending duration lowers assignment pressure.",
                chosen_roll=alternatives[0],
                alternatives=alternatives,
            )
        if payload.current_option_price <= payload.sold_price * 0.2:
            return RollDecision(
                action="Close",
                explanation="Most premium captured; close to de-risk and recycle capital.",
                alternatives=alternatives,
            )
        return RollDecision(action="Hold", explanation="Position remains within risk budget.", alternatives=alternatives)

    def _find_rolls(self, payload: RollInput) -> list[RollAlternative]:
        chain = self.provider.get_option_chain(payload.symbol, date.today())
        alts: list[RollAlternative] = []
        for c in chain:
            dte = (c.expiry - date.today()).days
            if dte <= payload.days_to_expiry or dte < 7:
                continue
            premium = (c.bid + c.ask) / 2
            net_credit = premium - payload.current_option_price
            if net_credit < -self.config.max_roll_debit:
                continue
            if not (self.config.target_delta_min <= abs(c.delta) <= self.config.target_delta_max):
                continue
            reason = "Improves strike" if c.strike > payload.strike else "Extends time"
            alts.append(
                RollAlternative(
                    expiry=c.expiry,
                    strike=c.strike,
                    premium=round(premium, 2),
                    net_credit=round(net_credit, 2),
                    delta=abs(c.delta),
                    reason=reason,
                )
            )
        alts.sort(key=lambda a: (a.net_credit, a.strike), reverse=True)
        return alts[:3]
