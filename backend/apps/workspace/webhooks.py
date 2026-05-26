from __future__ import annotations

import stripe
from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone

from .models import OrganizationSubscription, BillingStatus


class StripeWebhookView(APIView):
    authentication_classes = []
    permission_classes = []

    @extend_schema(
        request=None,
        responses={200: None},
        description="Stripe webhook endpoint for subscription and invoice events.",
    )
    def post(self, request, *args, **kwargs):
        payload = request.body
        sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")
        webhook_secret = getattr(settings, "STRIPE_WEBHOOK_SECRET", None)

        if not webhook_secret:
            return Response({"detail": "Webhook secret not configured."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        try:
            event = stripe.Webhook.construct_event(payload=payload, sig_header=sig_header, secret=webhook_secret)
        except ValueError:
            return Response(status=status.HTTP_400_BAD_REQUEST)
        except stripe.error.SignatureVerificationError:
            return Response(status=status.HTTP_400_BAD_REQUEST)

        data = event.get("data", {}).get("object", {})
        event_type = event.get("type")

        if event_type in {
            "customer.subscription.updated",
            "customer.subscription.created",
            "customer.subscription.deleted",
        }:
            self._handle_subscription_event(data)
        elif event_type == "invoice.payment_succeeded":
            self._handle_invoice_event(data, succeeded=True)
        elif event_type == "invoice.payment_failed":
            self._handle_invoice_event(data, succeeded=False)

        return Response(status=status.HTTP_200_OK)

    def _handle_subscription_event(self, data: dict) -> None:
        customer_id = data.get("customer")
        subscription_id = data.get("id")
        status_val = data.get("status")
        current_period_end = data.get("current_period_end")

        try:
            sub = OrganizationSubscription.objects.get(stripe_customer_id=customer_id)
        except OrganizationSubscription.DoesNotExist:
            return

        sub.stripe_subscription_id = subscription_id
        sub.status = status_val if status_val in BillingStatus.values else BillingStatus.ACTIVE
        if current_period_end:
            try:
                sub.current_period_end = timezone.datetime.fromtimestamp(int(current_period_end), tz=timezone.utc)
            except Exception:
                pass
        sub.save(update_fields=["stripe_subscription_id", "status", "current_period_end"])

    def _handle_invoice_event(self, data: dict, succeeded: bool) -> None:
        customer = data.get("customer")
        try:
            sub = OrganizationSubscription.objects.get(stripe_customer_id=customer)
        except OrganizationSubscription.DoesNotExist:
            return

        sub.status = BillingStatus.ACTIVE if succeeded else BillingStatus.PAST_DUE
        sub.save(update_fields=["status"])
