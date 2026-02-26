from collections import defaultdict

from sqlalchemy.orm import Session

from app.models.entities import JournalEntry


def monthly_premium(db: Session):
    entries = db.query(JournalEntry).all()
    bucket = defaultdict(float)
    for e in entries:
        key = e.created_at.strftime("%Y-%m")
        bucket[key] += e.estimated_premium
    return [{"month": k, "premium": round(v, 2)} for k, v in sorted(bucket.items())]


def delta_histogram(db: Session):
    entries = db.query(JournalEntry).all()
    bins = {"0-10": 0, "10-20": 0, "20-30": 0, "30-40": 0, "40+": 0}
    for e in entries:
        d = abs(e.delta * 100)
        if d < 10:
            bins["0-10"] += 1
        elif d < 20:
            bins["10-20"] += 1
        elif d < 30:
            bins["20-30"] += 1
        elif d < 40:
            bins["30-40"] += 1
        else:
            bins["40+"] += 1
    return [{"bin": k, "count": v} for k, v in bins.items()]
