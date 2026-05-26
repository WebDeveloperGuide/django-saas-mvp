# Django SaaS MVP

Production-ready multi-tenant SaaS MVP with Django, DRF, Channels, Celery, Stripe, and Next.js.

## Setup

1. Copy `.env.example` to `.env` and fill values.
2. Install dependencies:
   - `python -m pip install -U pip`
   - `python -m pip install -e .[dev]`
3. Run migrations: `cd backend && python manage.py migrate`
4. Start development services using Docker Compose:
   - `docker-compose up --build`
   - `docker-compose up -d --build`

## Structure

- `backend/` — Django project and modular apps
- `frontend/` — Next.js UI

## Tools

- Ruff, MyPy, pytest for backend quality
- DRF Spectacular for OpenAPI docs
- Channels and Redis for realtime events
- S3-compatible storage for file uploads
- Stripe billing and email/invite workflows

## Celery

- Environment variables: `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND` (see `.env.example`).
- Start the worker and beat scheduler (local / Docker):

```bash
# from the repo root (using docker-compose)
docker-compose up -d celery worker
docker-compose up -d celery-beat

# or run worker locally from backend/ directory
cd backend
# run worker
celery -A config.celery worker -l info
# run beat for periodic tasks
celery -A config.celery beat -l info
```

The project includes a periodic task `apps.workspace.tasks.sync_all_subscriptions` which runs hourly (configurable in `config/settings/base.py`).

When creating a new Organization the project will now enqueue a background task to create a Stripe Customer (non-blocking). Ensure Celery workers are running to process billing tasks.

Further billing and deployment guidance is available in `docs/billing.md`.
