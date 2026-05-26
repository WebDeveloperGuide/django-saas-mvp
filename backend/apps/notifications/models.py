from __future__ import annotations

from django.contrib.auth import get_user_model
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimestampedModel
from apps.workspace.models import Organization

User = get_user_model()


class NotificationType(models.TextChoices):
    TASK_ASSIGNED = "task_assigned", _("Task assigned")
    TASK_UPDATED = "task_updated", _("Task updated")
    COMMENT_ADDED = "comment_added", _("Comment added")
    ORGANIZATION_INVITE = "organization_invite", _("Organization invite")


class Notification(TimestampedModel):
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    actor = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="sent_notifications",
    )
    organization = models.ForeignKey(
        Organization,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    notification_type = models.CharField(
        max_length=32,
        choices=NotificationType.choices,
    )
    message = models.CharField(max_length=255)
    metadata = models.JSONField(default=dict, blank=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "is_read"]),
            models.Index(fields=["organization"]),
        ]

    def __str__(self) -> str:
        return f"Notification to {self.recipient.email}: {self.notification_type}"
