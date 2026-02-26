from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class HoldingBase(BaseModel):
    symbol: str
    shares: int
    avg_cost: float
    account_type: str
    tags: list[str] = []


class HoldingCreate(HoldingBase):
    pass


class HoldingOut(HoldingBase):
    id: int

    model_config = {"from_attributes": True}


class StrategyConfigSchema(BaseModel):
    target_delta_min: float = 0.15
    target_delta_max: float = 0.30
    preferred_dte_min: int = 7
    preferred_dte_max: int = 21
    min_annualized_yield: float = 0.08
    max_assignment_probability: float = 0.35
    avoid_earnings_before_days: int = 7
    avoid_earnings_after_days: int = 2
    min_open_interest: int = 100
    min_volume: int = 10
    max_roll_debit: float = 0.25
    score_weights: dict = Field(
        default_factory=lambda: {
            "yield": 0.35,
            "delta_fit": 0.25,
            "liquidity": 0.20,
            "distance": 0.10,
            "earnings_safety": 0.10,
        }
    )


class OptionContract(BaseModel):
    symbol: str
    expiry: date
    strike: float
    bid: float
    ask: float
    last: float
    iv: float
    delta: float
    gamma: float
    theta: float
    open_interest: int
    volume: int


class Recommendation(BaseModel):
    contract: OptionContract
    spot: float
    dte: int
    premium: float
    premium_yield_pct: float
    annualized_yield_pct: float
    moneyness_pct: float
    prob_itm_proxy: float
    score: float
    explanation: str


class RollInput(BaseModel):
    symbol: str
    strike: float
    expiry: date
    sold_price: float
    current_option_price: float
    current_spot: float
    days_to_expiry: int


class RollAlternative(BaseModel):
    expiry: date
    strike: float
    premium: float
    net_credit: float
    delta: float
    reason: str


class RollDecision(BaseModel):
    action: str
    explanation: str
    chosen_roll: Optional[RollAlternative] = None
    alternatives: list[RollAlternative] = []


class JournalBase(BaseModel):
    decision_type: str
    symbol: str
    contract: dict
    rationale: str
    estimated_premium: float = 0
    delta: float = 0
    assigned: int = 0
    profit: float = 0


class JournalCreate(JournalBase):
    pass


class JournalOut(JournalBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}

