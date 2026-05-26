from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import OrganizationInviteCreateView, OrganizationViewSet
from .webhooks import StripeWebhookView

router = DefaultRouter()
router.register("organizations", OrganizationViewSet, basename="organization")

urlpatterns = [
    path("", include(router.urls)),
    path("organizations/<uuid:organization_pk>/invites/", OrganizationInviteCreateView.as_view(), name="organization-invite"),
    path("stripe/webhook/", StripeWebhookView.as_view(), name="stripe-webhook"),
]
