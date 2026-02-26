import csv
import io

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.db.session import Base, engine, get_db
from app.models.entities import Holding, JournalEntry, StrategyConfig
from app.schemas.schemas import (
    HoldingCreate,
    HoldingOut,
    JournalCreate,
    JournalOut,
    RollDecision,
    RollInput,
    StrategyConfigSchema,
)
from app.services.analytics import delta_histogram, monthly_premium
from app.services.recommendation import RecommendationEngine
from app.services.roll import RollEngine

router = APIRouter()
Base.metadata.create_all(bind=engine)


def get_or_create_config(db: Session) -> StrategyConfig:
    cfg = db.query(StrategyConfig).first()
    if not cfg:
        cfg = StrategyConfig()
        db.add(cfg)
        db.commit()
        db.refresh(cfg)
    return cfg


@router.get("/health")
def health():
    return {"ok": True}


@router.get("/holdings", response_model=list[HoldingOut])
def list_holdings(db: Session = Depends(get_db)):
    return db.query(Holding).all()


@router.post("/holdings", response_model=HoldingOut)
def create_holding(payload: HoldingCreate, db: Session = Depends(get_db)):
    row = Holding(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.put("/holdings/{holding_id}", response_model=HoldingOut)
def update_holding(holding_id: int, payload: HoldingCreate, db: Session = Depends(get_db)):
    row = db.query(Holding).filter(Holding.id == holding_id).first()
    for k, v in payload.model_dump().items():
        setattr(row, k, v)
    db.commit()
    db.refresh(row)
    return row


@router.delete("/holdings/{holding_id}")
def delete_holding(holding_id: int, db: Session = Depends(get_db)):
    row = db.query(Holding).filter(Holding.id == holding_id).first()
    db.delete(row)
    db.commit()
    return {"deleted": True}


@router.post("/holdings/import")
async def import_holdings(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    rows = list(csv.DictReader(io.StringIO(content.decode("utf-8"))))
    for r in rows:
        db.add(
            Holding(
                symbol=r["symbol"],
                shares=int(r["shares"]),
                avg_cost=float(r["avg_cost"]),
                account_type=r["account_type"],
                tags=r.get("tags", "").split("|") if r.get("tags") else [],
            )
        )
    db.commit()
    return {"imported": len(rows)}


@router.post("/holdings/demo")
def load_demo(db: Session = Depends(get_db)):
    for s, sh, cost in [("TSLA", 200, 180), ("META", 100, 420), ("QQQ", 300, 390)]:
        db.add(Holding(symbol=s, shares=sh, avg_cost=cost, account_type="taxable", tags=["demo"]))
    db.commit()
    return {"loaded": 3}


@router.get("/settings", response_model=StrategyConfigSchema)
def get_settings(db: Session = Depends(get_db)):
    cfg = get_or_create_config(db)
    return StrategyConfigSchema(**{k: v for k, v in cfg.__dict__.items() if not k.startswith("_")})


@router.put("/settings", response_model=StrategyConfigSchema)
def update_settings(payload: StrategyConfigSchema, db: Session = Depends(get_db)):
    cfg = get_or_create_config(db)
    for k, v in payload.model_dump().items():
        setattr(cfg, k, v)
    db.commit()
    db.refresh(cfg)
    return payload


@router.get("/recommendations/{symbol}")
def recommendations(symbol: str, db: Session = Depends(get_db)):
    cfg = get_settings(db)
    return RecommendationEngine(cfg).recommend_for_symbol(symbol)


@router.post("/roll", response_model=RollDecision)
def roll(payload: RollInput, db: Session = Depends(get_db)):
    cfg = get_settings(db)
    return RollEngine(cfg).decide(payload)


@router.get("/journal", response_model=list[JournalOut])
def list_journal(db: Session = Depends(get_db), symbol: str | None = None):
    q = db.query(JournalEntry)
    if symbol:
        q = q.filter(JournalEntry.symbol == symbol)
    return q.order_by(JournalEntry.created_at.desc()).all()


@router.post("/journal", response_model=JournalOut)
def create_journal(payload: JournalCreate, db: Session = Depends(get_db)):
    row = JournalEntry(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.put("/journal/{entry_id}", response_model=JournalOut)
def update_journal(entry_id: int, payload: JournalCreate, db: Session = Depends(get_db)):
    row = db.query(JournalEntry).filter(JournalEntry.id == entry_id).first()
    for k, v in payload.model_dump().items():
        setattr(row, k, v)
    db.commit()
    db.refresh(row)
    return row


@router.delete("/journal/{entry_id}")
def delete_journal(entry_id: int, db: Session = Depends(get_db)):
    row = db.query(JournalEntry).filter(JournalEntry.id == entry_id).first()
    db.delete(row)
    db.commit()
    return {"deleted": True}


@router.get("/analytics/monthly-premium")
def analytics_monthly(db: Session = Depends(get_db)):
    return monthly_premium(db)


@router.get("/analytics/delta-histogram")
def analytics_delta(db: Session = Depends(get_db)):
    return delta_histogram(db)
