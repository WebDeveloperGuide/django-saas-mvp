from __future__ import annotations

from datetime import timedelta
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.core.exceptions import ValidationError

from .models import (
    BillingStatus,
    Organization,
    OrganizationInvite,
    OrganizationMembership,
    OrganizationRole,
    OrganizationSubscription,
)
from .selectors import get_organization_with_members
from django.contrib.auth import get_user_model

User = get_user_model()


class OrganizationService:
    @staticmethod
    @transaction.atomic
    def create_organization(name: str, slug: str, owner: User) -> Organization:
        from django.conf import settings

        organization = Organization.objects.create(name=name, slug=slug, created_by=owner)
        OrganizationMembership.objects.create(
            organization=organization,
            user=owner,
            role=OrganizationRole.OWNER,
            is_active=True,
        )

        subscription = OrganizationSubscription.objects.create(
            organization=organization,
            status=BillingStatus.TRIALING,
        )

        stripe_api_key = getattr(settings, "STRIPE_SECRET_KEY", None)
        if stripe_api_key:
            try:
                # create the Stripe Customer asynchronously to avoid blocking the request
                from .tasks import create_stripe_customer_for_subscription

                create_stripe_customer_for_subscription.delay(subscription.id, owner.email)
            except Exception:
                # Do not fail organization creation for billing errors; log in production
                pass

        return organization

    @staticmethod
    def invite_member(
        organization: Organization,
        email: str,
        invited_by: User | None,
        role: str = OrganizationRole.MEMBER,
        expires_in_hours: int = 168,
    ) -> OrganizationInvite:
        if role not in OrganizationRole.values:
            raise ValidationError("Invalid organization role")

        invite = OrganizationInvite.objects.create(
            organization=organization,
            email=email,
            invited_by=invited_by,
            role=role,
            expires_at=timezone.now() + timedelta(hours=expires_in_hours),
        )
        return invite

    @staticmethod
    def load_organization(org_id: str) -> Organization:
        return get_organization_with_members(org_id)
