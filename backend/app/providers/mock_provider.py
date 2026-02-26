from datetime import date, timedelta

from app.providers.base import MarketDataProvider
from app.schemas.schemas import OptionContract

SPOTS = {"TSLA": 210.0, "META": 505.0, "AAPL": 192.0, "AMZN": 180.0, "QQQ": 440.0}


class MockMarketDataProvider(MarketDataProvider):
    def get_quote(self, symbol: str) -> dict:
        return {"symbol": symbol, "price": SPOTS[symbol], "timestamp": date.today().isoformat()}

    def get_option_chain(self, symbol: str, as_of_date: date) -> list[OptionContract]:
        spot = SPOTS[symbol]
        contracts: list[OptionContract] = []
        for dte in [7, 14, 21, 30, 45]:
            expiry = as_of_date + timedelta(days=dte)
            for pct in [0.95, 1.0, 1.03, 1.06, 1.1]:
                strike = round(spot * pct, 2)
                moneyness = (strike - spot) / spot
                delta = max(0.05, min(0.55, 0.35 - moneyness * 2.2))
                mid = max(0.15, spot * 0.0025 * (35 / dte) * (1 + delta))
                bid = round(mid * 0.96, 2)
                ask = round(mid * 1.04, 2)
                contracts.append(
                    OptionContract(
                        symbol=symbol,
                        expiry=expiry,
                        strike=strike,
                        bid=bid,
                        ask=ask,
                        last=round(mid, 2),
                        iv=0.25 + (0.55 - delta) * 0.15,
                        delta=round(delta, 3),
                        gamma=round(0.01 + (30 - min(dte, 30)) * 0.001, 4),
                        theta=round(-0.02 * (30 / dte), 4),
                        open_interest=120 + int((1.2 - abs(moneyness)) * 200),
                        volume=15 + int((1.1 - abs(moneyness)) * 20),
                    )
                )
        return contracts

    def get_earnings_calendar(self, symbol: str) -> date | None:
        offsets = {"TSLA": 5, "META": 12, "AAPL": 18, "AMZN": 9, "QQQ": 999}
        days = offsets.get(symbol, 30)
        return None if days > 180 else date.today() + timedelta(days=days)
