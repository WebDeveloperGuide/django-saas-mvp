from __future__ import annotations

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.contrib.auth import get_user_model

from .models import Notification
from apps.workspace.models import Organization

User = get_user_model()


class NotificationService:
    @staticmethod
    def notify(
        recipient: User,
        notification_type: str,
        message: str,
        actor: User | None = None,
        organization: Organization | None = None,
        metadata: dict | None = None,
    ) -> Notification:
        payload = metadata or {}
        notification = Notification.objects.create(
            recipient=recipient,
            actor=actor,
            organization=organization,
            notification_type=notification_type,
            message=message,
            metadata=payload,
        )
        NotificationService.send_ws_notification(recipient.id, notification)
        return notification

    @staticmethod
    def send_ws_notification(recipient_id: str, notification: Notification) -> None:
        channel_layer = get_channel_layer()
        if not channel_layer:
            return

        async_to_sync(channel_layer.group_send)(
            f"user_{recipient_id}",
            {
                "type": "notification.message",
                "payload": {
                    "id": str(notification.id),
                    "notification_type": notification.notification_type,
                    "message": notification.message,
                    "metadata": notification.metadata,
                    "is_read": notification.is_read,
                    "created_at": notification.created_at.isoformat(),
                },
            },
        )
