from django.contrib import admin

from .models import Organization, OrganizationInvite, OrganizationMembership, OrganizationSubscription


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "created_by", "created_at")
    search_fields = ("name", "slug")
    list_filter = ("is_active",)


@admin.register(OrganizationMembership)
class OrganizationMembershipAdmin(admin.ModelAdmin):
    list_display = ("organization", "user", "role", "is_active", "joined_at")
    search_fields = ("organization__name", "user__email")
    list_filter = ("role", "is_active")


@admin.register(OrganizationInvite)
class OrganizationInviteAdmin(admin.ModelAdmin):
    list_display = ("organization", "email", "role", "expires_at", "redeemed")
    search_fields = ("email", "organization__name")
    list_filter = ("role", "redeemed")


@admin.register(OrganizationSubscription)
class OrganizationSubscriptionAdmin(admin.ModelAdmin):
    list_display = ("organization", "status", "plan", "current_period_end")
    search_fields = ("organization__name", "stripe_customer_id")
    list_filter = ("status",)
