from __future__ import annotations

import stripe
from celery import shared_task
from django.conf import settings
from django.utils import timezone

from .models import OrganizationSubscription, BillingStatus


@shared_task(bind=True, acks_late=True)
def sync_subscription_status(self, subscription_id: str):
    stripe.api_key = getattr(settings, "STRIPE_SECRET_KEY", None)
    if not stripe.api_key:
        return

    try:
        sub = stripe.Subscription.retrieve(subscription_id)
    except stripe.error.InvalidRequestError:
        return

    try:
        org_sub = OrganizationSubscription.objects.get(stripe_subscription_id=subscription_id)
        org_sub.status = sub.get("status", org_sub.status)
        current_period_end = sub.get("current_period_end")
        if current_period_end:
            try:
                org_sub.current_period_end = timezone.datetime.fromtimestamp(int(current_period_end), tz=timezone.utc)
            except Exception:
                pass
        org_sub.plan = sub.get("items", {}).get("data", [{}])[0].get("plan", {}).get("id", org_sub.plan)
        org_sub.save(update_fields=["status", "current_period_end", "plan"])
    except OrganizationSubscription.DoesNotExist:
        return


@shared_task(bind=True, acks_late=True)
def sync_all_subscriptions(self):
    """Periodically sync all known subscriptions from Stripe.

    Iterates OrganizationSubscription records that have a
    `stripe_subscription_id` and dispatches `sync_subscription_status` for each.
    """
    subs = OrganizationSubscription.objects.exclude(stripe_subscription_id__isnull=True).exclude(stripe_subscription_id__exact="")
    for sub in subs:
        try:
            sync_subscription_status.delay(sub.stripe_subscription_id)
        except Exception:
            # swallow per-subscription errors to let the loop continue
            continue



@shared_task(bind=True)
def create_stripe_customer_for_subscription(self, subscription_id: int, email: str | None = None):
    """Create a Stripe Customer for an OrganizationSubscription.

    This runs asynchronously to avoid blocking org creation.
    """
    stripe.api_key = getattr(settings, "STRIPE_SECRET_KEY", None)
    if not stripe.api_key:
        return

    try:
        sub = OrganizationSubscription.objects.get(pk=subscription_id)
    except OrganizationSubscription.DoesNotExist:
        return

    # Idempotent: skip if already has a customer id
    if sub.stripe_customer_id:
        return

    try:
        customer = stripe.Customer.create(
            email=email or "",
            metadata={"organization_id": str(sub.organization.id)},
        )
        sub.stripe_customer_id = customer.get("id")
        sub.save(update_fields=["stripe_customer_id"])
    except Exception:
        # swallow errors; they can be retried via admin or a periodic job
        return
