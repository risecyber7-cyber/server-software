# AegisScan

Defensive AI-powered web vulnerability scanning SaaS with domain ownership verification, async scanning workers, risk classification, reports, and analytics dashboard.

## Architecture
- Frontend: Next.js + Tailwind + React Query + Chart.js
- API: FastAPI + SQLAlchemy + Alembic + JWT auth
- Queue: Redis + Celery workers
- Scanner: Async Python crawler + safe heuristic checks
- AI: sklearn severity classifier (with fallback)
- Storage: PostgreSQL
- Reverse proxy: Nginx

## Monorepo Layout
```text
aegisscan/
  frontend/
  backend/
  scanner_engine/
  workers/
  ai_engine/
  deployment/
  docs/
  tests/
```

## Key Safety Controls
- DNS TXT ownership verification before scanning target
- SSRF protections (no private/internal IP scan)
- Non-destructive scan checks only
- JWT auth and rate-limited auth endpoints

## Local Run (Docker)
```bash
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

cd deployment
docker compose --env-file ../.env up -d --build
```

App: `http://localhost`

## Live Deployment
- Main App: `http://16.170.208.222`
- Ubuntu Terminal: `http://16.170.208.222:7681/`
- Debian Terminal: `http://16.170.208.222:7682/`
- Amazon Linux Terminal: `http://16.170.208.222:7683/`

## Local Run (without Docker)
### Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Worker
```bash
cd /path/to/aegisscan
PYTHONPATH=. celery -A workers.celery_app:celery_app worker --loglevel=info
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## API Endpoints
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `GET /api/v1/users/me`
- `POST /api/v1/targets`
- `POST /api/v1/targets/{id}/verify`
- `GET /api/v1/targets`
- `POST /api/v1/scans`
- `GET /api/v1/scans`
- `GET /api/v1/scans/{id}`
- `POST /api/v1/scans/{id}/cancel`
- `GET /api/v1/scans/{id}/findings`
- `GET /api/v1/reports/{scan_id}`
- `GET /api/v1/dashboard/metrics`

## Tests
```bash
cd backend
pytest ../tests -q
```

## Notes
- This platform is for authorized, defensive security testing only.
- Configure strong secrets and TLS before internet exposure.
