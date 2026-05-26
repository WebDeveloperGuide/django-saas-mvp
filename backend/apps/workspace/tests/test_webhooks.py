import json
import pytest
from django.urls import reverse
from django.utils import timezone

from apps.workspace.models import Organization, OrganizationSubscription, BillingStatus
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_subscription_created_updates_subscription(monkeypatch, client):
    # Setup organization and subscription with stripe_customer_id
    owner = User.objects.create_user(email="owner@example.com", password="pass1234")
    org = Organization.objects.create(name="Acme", slug="acme", created_by=owner)
    sub = OrganizationSubscription.objects.create(organization=org, status=BillingStatus.TRIALING, stripe_customer_id="cus_123")

    event = {
        "type": "customer.subscription.created",
        "data": {
            "object": {
                "customer": "cus_123",
                "id": "sub_123",
                "status": "active",
                "current_period_end": int(timezone.now().timestamp()),
            }
        },
    }

    def mock_construct_event(payload, sig_header, secret):
        return event

    monkeypatch.setattr("stripe.Webhook.construct_event", mock_construct_event)

    url = "/api/workspace/stripe/webhook/"
    resp = client.post(url, data=json.dumps(event), content_type="application/json", HTTP_STRIPE_SIGNATURE="sig")
    assert resp.status_code == 200

    sub.refresh_from_db()
    assert sub.stripe_subscription_id == "sub_123"
    assert sub.status == "active"


@pytest.mark.django_db
def test_invoice_payment_failed_sets_past_due(monkeypatch, client):
    owner = User.objects.create_user(email="owner2@example.com", password="pass1234")
    org = Organization.objects.create(name="Beta", slug="beta", created_by=owner)
    sub = OrganizationSubscription.objects.create(organization=org, status=BillingStatus.ACTIVE, stripe_customer_id="cus_456")

    event = {
        "type": "invoice.payment_failed",
        "data": {"object": {"customer": "cus_456"}},
    }

    def mock_construct_event(payload, sig_header, secret):
        return event

    monkeypatch.setattr("stripe.Webhook.construct_event", mock_construct_event)

    url = "/api/workspace/stripe/webhook/"
    resp = client.post(url, data=json.dumps(event), content_type="application/json", HTTP_STRIPE_SIGNATURE="sig")
    assert resp.status_code == 200

    sub.refresh_from_db()
    assert sub.status == BillingStatus.PAST_DUE
