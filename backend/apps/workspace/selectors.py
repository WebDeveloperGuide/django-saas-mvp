from __future__ import annotations

from django.contrib.auth import get_user_model
from django.db.models import QuerySet

from .models import Organization, OrganizationMembership

User = get_user_model()


def get_organizations_for_user(user: User) -> QuerySet[Organization]:
    return Organization.objects.filter(
        memberships__user=user,
        memberships__is_active=True,
        is_active=True,
    ).distinct()


def get_organization_with_members(org_id: str) -> Organization:
    return Organization.objects.select_related("created_by").prefetch_related(
        "memberships__user"
    ).get(id=org_id)


def get_membership(user: User, organization: Organization) -> OrganizationMembership:
    return OrganizationMembership.objects.select_related("organization").get(user=user, organization=organization)
