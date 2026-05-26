# Billing & Deployment Notes

This document covers environment variables, webhook setup, backfill strategies, and production deployment considerations for Stripe billing.

## Environment variables

- `STRIPE_SECRET_KEY` (required in production for billing integration): your Stripe secret API key (starts with `sk_`).
- `STRIPE_WEBHOOK_SECRET` (required to verify incoming webhook signatures): configure this in Stripe dashboard and set to the webhook endpoint's signing secret.
- `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND`: Redis or other broker URLs used by Celery.

These variables are listed in `.env.example` at the repo root. Never commit production secrets to source control.

## Webhook endpoint

- Endpoint: `/api/workspace/stripe/webhook/` (DRF `APIView`).
- Stripe should be configured to POST events to that URL over HTTPS.
- The app verifies events using `STRIPE_WEBHOOK_SECRET` via `stripe.Webhook.construct_event`.
- Deploy the webhook endpoint behind a TLS-terminating proxy (nginx, load balancer) and ensure the endpoint is publicly reachable.

## Idempotency and retries

- Webhook handlers are written to be idempotent where possible (e.g., updating `OrganizationSubscription` by `stripe_customer_id` or `stripe_subscription_id`).
- Celery tasks for billing (e.g., `sync_all_subscriptions`, `create_stripe_customer_for_subscription`) are safe to retry; errors are swallowed to avoid blocking main request flows. Consider adding structured logging/Sentry for observability.

## Backfill and recovery

- If you have existing organizations and want to create missing Stripe customers, implement a management command to iterate organizations without `stripe_customer_id` and enqueue `create_stripe_customer_for_subscription` for each. Keep tasks idempotent.
- The repo includes a periodic `sync_all_subscriptions` task (configured in `config/settings/base.py`) to reconcile subscription state hourly.

## Deployment checklist

- Ensure `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET` are set in the environment or secret manager.
- Run database migrations and ensure Celery workers + beat are running to process billing tasks.
- Configure rate limiting and a firewall to protect the webhook endpoint.
- Validate webhook delivery in Stripe dashboard after deployment.

## Monitoring

- Add Sentry or structured logging to surface failures when creating customers or syncing subscriptions.
- Monitor failed webhook deliveries and retry logs in Stripe dashboard.

## Security

- Keep your `STRIPE_SECRET_KEY` restricted and rotated regularly.
- Verify webhook signatures on every inbound request.
- Use HTTPS everywhere for webhooks and API endpoints.

If you want, I can add a management command to backfill missing customers and a small Sentry integration snippet. Which would you prefer next?"}
