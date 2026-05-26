# Multi-Tenant SaaS MVP Architecture

## Goals

- Production-grade Django + DRF SaaS MVP
- Multi-tenant by organization/workspace
- JWT + refresh, Google OAuth
- RBAC, projects/tasks/comments, notifications, realtime updates
- Stripe billing, email invites, audit logs
- Modular, scalable, secure, measurable

## Backend Structure

- `backend/config/` - Django settings, ASGI/WGI, environment loading
- `backend/apps/` - Django apps organized by domain
  - `accounts` - auth, users, orgs, RBAC, invites
  - `workspace` - organizations, memberships, billing
  - `projects` - workspaces, projects, tasks, comments, attachments
  - `notifications` - realtime events, notification records
  - `audit` - audit logging and event tracking
  - `core` - shared models, base mixins, repositories/selectors, permissions
- `backend/services/` - service layer and orchestration logic
- `backend/tests/` - pytest-driven integration/unit tests

## Frontend Structure

- `frontend/` - Next.js app for web UI and admin dashboard
- API consumers will use OpenAPI-driven contract

## Infrastructure

- Docker-based local and production configuration
- PostgreSQL for transactional multi-tenant data
- Redis for caching, Channels, Celery broker, rate limiting
- Celery for background jobs (email, billing sync, file processing)
- Channels + WebSocket consumers for live updates
- Nginx + Gunicorn for deployment gateway
- S3-compatible storage for uploads

## Architectural Principles

- UUID primary keys everywhere
- env-based secrets and settings per environment
- strict type hints + MyPy where useful
- ORM query optimization via selectors/repositories
- structured JSON logging
- rate limiting at API layer
- security hygiene: CSP, X-Frame-Options, secure cookies, CORS
- OpenAPI docs for backend APIs
- modular apps with clear boundaries

## Incremental Delivery Plan

1. Architecture design and layout
2. Setup / dependency config
3. Docker + deployment scaffolding
4. Auth / tenant modeling
5. REST APIs and serializers
6. Async jobs + email/billing workflows
7. Websocket notifications
8. Stripe payments integration
9. Tests and validation
10. CI/CD pipelines
11. Production deployment config
