# IncomePilot

IncomePilot is a local-first decision intelligence app for managing covered calls and roll decisions for NASDAQ holdings.

## Monorepo Structure
- `backend/` FastAPI + Pydantic v2 + SQLAlchemy.
- `frontend/` React + TypeScript + Vite + Tailwind + Recharts.
- `data/` sample CSV for portfolio import.
- `shared/` reserved for shared types/contracts.

## Prerequisites
- Python 3.11
- Node 20+
- MySQL 8+

## One-command local setup
```bash
make setup
```

## Configure environment
1. Copy env template:
```bash
cp backend/.env.example backend/.env
```
2. Create DB and update `DATABASE_URL` as needed.

## Run backend
```bash
make backend
```
Backend at http://localhost:8000, docs at `/docs`.

## Run frontend
```bash
make frontend
```
Frontend at http://localhost:5173.

## Run tests
```bash
make test
```

## Demo mode + seed
- Click **Load demo portfolio** in Portfolio page (TSLA/META/QQQ).
- Data provider set via `.env` (`MARKET_DATA_PROVIDER=mock`).

## Financial formulas
- Premium uses midpoint: `premium = (bid + ask)/2`.
- `premium_yield_pct = premium/(spot*100)`.
- `annualized_yield_pct = premium_yield_pct*(365/dte)`.
- `moneyness_pct = (strike-spot)/spot`.
- Assignment proxy: `abs(delta)`.
- Composite score with weights from strategy config:
  - `yield: 0.35`
  - `delta_fit: 0.25`
  - `liquidity: 0.20`
  - `distance: 0.10`
  - `earnings_safety: 0.10`

## API Overview
- Holdings CRUD + CSV import + demo load.
- Recommendations by symbol.
- Roll decision engine with alternatives.
- Journal CRUD.
- Analytics: monthly premium and delta histogram.
- Settings get/update.

## How to add a real MarketDataProvider
1. Create new class in `backend/app/providers/` implementing `MarketDataProvider`.
2. Implement `get_quote`, `get_option_chain`, and `get_earnings_calendar`.
3. Normalize option fields into `OptionContract` schema.
4. Handle provider credentials via env vars.
5. Add provider selection branch in `app/services/market.py`.
6. Add provider-specific tests with deterministic fixtures.
7. Keep engine logic untouched; it consumes normalized contracts.
8. Add retry/rate-limit handling at provider layer only.
9. Add logging/telemetry around request latency + failures.
10. Document provider setup in README.

