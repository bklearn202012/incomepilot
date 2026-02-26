from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class Holding(Base):
    __tablename__ = "holdings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    symbol: Mapped[str] = mapped_column(String(20), index=True)
    shares: Mapped[int] = mapped_column(Integer)
    avg_cost: Mapped[float] = mapped_column(Float)
    account_type: Mapped[str] = mapped_column(String(20))
    tags: Mapped[list[str]] = mapped_column(JSON, default=list)


class StrategyConfig(Base):
    __tablename__ = "strategy_config"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    target_delta_min: Mapped[float] = mapped_column(Float, default=0.15)
    target_delta_max: Mapped[float] = mapped_column(Float, default=0.30)
    preferred_dte_min: Mapped[int] = mapped_column(Integer, default=7)
    preferred_dte_max: Mapped[int] = mapped_column(Integer, default=21)
    min_annualized_yield: Mapped[float] = mapped_column(Float, default=0.08)
    max_assignment_probability: Mapped[float] = mapped_column(Float, default=0.35)
    avoid_earnings_before_days: Mapped[int] = mapped_column(Integer, default=7)
    avoid_earnings_after_days: Mapped[int] = mapped_column(Integer, default=2)
    min_open_interest: Mapped[int] = mapped_column(Integer, default=100)
    min_volume: Mapped[int] = mapped_column(Integer, default=10)
    max_roll_debit: Mapped[float] = mapped_column(Float, default=0.25)
    score_weights: Mapped[dict] = mapped_column(
        JSON,
        default={
            "yield": 0.35,
            "delta_fit": 0.25,
            "liquidity": 0.20,
            "distance": 0.10,
            "earnings_safety": 0.10,
        },
    )


class JournalEntry(Base):
    __tablename__ = "journal_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    decision_type: Mapped[str] = mapped_column(String(20), index=True)
    symbol: Mapped[str] = mapped_column(String(20), index=True)
    contract: Mapped[dict] = mapped_column(JSON)
    rationale: Mapped[str] = mapped_column(Text)
    estimated_premium: Mapped[float] = mapped_column(Float, default=0)
    delta: Mapped[float] = mapped_column(Float, default=0)
    assigned: Mapped[int] = mapped_column(Integer, default=0)
    profit: Mapped[float] = mapped_column(Float, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

