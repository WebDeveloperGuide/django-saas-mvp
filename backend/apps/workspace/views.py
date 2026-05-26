from __future__ import annotations

from rest_framework import mixins, permissions, viewsets
from rest_framework.generics import CreateAPIView
from rest_framework.response import Response
from rest_framework import status

from .models import Organization, OrganizationInvite, OrganizationMembership, OrganizationRole
from .serializers import (
    OrganizationCreateSerializer,
    OrganizationInviteSerializer,
    OrganizationSerializer,
)
from .services import OrganizationService


class IsOrganizationOwnerOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        if not isinstance(obj, Organization):
            return False
        membership = OrganizationMembership.objects.filter(
            organization=obj,
            user=request.user,
            is_active=True,
        ).first()
        return bool(membership and membership.role in {OrganizationRole.OWNER, OrganizationRole.ADMIN})


class OrganizationViewSet(viewsets.ModelViewSet):
    queryset = Organization.objects.none()
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == "create":
            return OrganizationCreateSerializer
        return OrganizationSerializer

    def get_queryset(self):
        return Organization.objects.filter(
            memberships__user=self.request.user,
            memberships__is_active=True,
            is_active=True,
        ).distinct()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        organization = OrganizationService.create_organization(
            name=serializer.validated_data["name"],
            slug=serializer.validated_data["slug"],
            owner=self.request.user,
        )
        output = OrganizationSerializer(organization, context={"request": request})
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


class OrganizationInviteCreateView(CreateAPIView):
    serializer_class = OrganizationInviteSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrganizationOwnerOrAdmin]

    def post(self, request, organization_pk):
        organization = Organization.objects.filter(pk=organization_pk, memberships__user=request.user).first()
        if not organization:
            return Response({"detail": "Organization not found."}, status=status.HTTP_404_NOT_FOUND)
        self.check_object_permissions(request, organization)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        invite = OrganizationService.invite_member(
            organization=organization,
            email=serializer.validated_data["email"],
            invited_by=request.user,
            role=serializer.validated_data.get("role", OrganizationRole.MEMBER),
        )
        return Response(OrganizationInviteSerializer(invite).data, status=status.HTTP_201_CREATED)
