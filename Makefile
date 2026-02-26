.PHONY: setup backend frontend test

setup:
	python3 -m venv .venv && . .venv/bin/activate && pip install -e backend[dev]
	cd frontend && npm install

backend:
	cd backend && uvicorn app.main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

test:
	cd backend && pytest
	cd frontend && npm test -- --run

format:
	cd backend && black app && ruff check app --fix
