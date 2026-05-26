from __future__ import annotations

from rest_framework import serializers

from .models import Organization, OrganizationInvite, OrganizationMembership, OrganizationSubscription


class OrganizationMembershipSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganizationMembership
        fields = ("id", "user", "role", "is_active", "joined_at")


class OrganizationSerializer(serializers.ModelSerializer):
    memberships = OrganizationMembershipSerializer(many=True, read_only=True)

    class Meta:
        model = Organization
        fields = ("id", "name", "slug", "is_active", "created_by", "memberships", "created_at")
        read_only_fields = ("id", "created_by", "memberships", "created_at")


class OrganizationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ("name", "slug")


class OrganizationInviteSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganizationInvite
        fields = ("id", "email", "role", "expires_at", "invited_by", "redeemed")
        read_only_fields = ("id", "invited_by", "redeemed")
