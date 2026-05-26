from __future__ import annotations

from django.contrib.auth import get_user_model
from rest_framework import permissions

from apps.workspace.models import Organization, OrganizationMembership

User = get_user_model()


class IsOrganizationMember(permissions.BasePermission):
    def has_permission(self, request, view):
        organization_id = view.kwargs.get("organization_pk") or request.data.get("organization")
        if not organization_id or not request.user or not request.user.is_authenticated:
            return False
        return OrganizationMembership.objects.filter(
            organization_id=organization_id,
            user=request.user,
            is_active=True,
        ).exists()


class IsOrganizationAdminOrOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        membership = OrganizationMembership.objects.filter(
            organization=obj.organization,
            user=request.user,
            is_active=True,
        ).first()
        return bool(membership and membership.role in {"owner", "admin"})
