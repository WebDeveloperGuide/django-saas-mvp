from __future__ import annotations

from django.core.management.base import BaseCommand

from apps.workspace.models import OrganizationSubscription


class Command(BaseCommand):
    help = "Enqueue Celery tasks to create Stripe customers for subscriptions missing a customer id."

    def add_arguments(self, parser):
        parser.add_argument(
            "--limit",
            type=int,
            default=0,
            help="Optional limit on number of subscriptions to enqueue (0 = all)",
        )

    def handle(self, *args, **options):
        limit = options.get("limit", 0)
        qs = OrganizationSubscription.objects.filter(stripe_customer_id__in=["", None])
        if limit > 0:
            qs = qs[:limit]

        total = qs.count()
        enqueued = 0
        for sub in qs:
            try:
                # Import here to avoid circular imports at module load
                from apps.workspace.tasks import create_stripe_customer_for_subscription

                create_stripe_customer_for_subscription.delay(sub.id, sub.organization.created_by.email if sub.organization.created_by else "")
                enqueued += 1
            except Exception as exc:
                self.stderr.write(f"Failed to enqueue for subscription {sub.pk}: {exc}")
                continue

        self.stdout.write(f"Enqueued {enqueued}/{total} subscription(s) for Stripe customer creation.")
