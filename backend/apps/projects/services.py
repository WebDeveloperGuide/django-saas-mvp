from __future__ import annotations

from apps.notifications.services import NotificationService
from apps.workspace.models import OrganizationMembership
from .models import Task


class ProjectEventService:
    @staticmethod
    def notify_task_assigned(task: Task) -> None:
        if task.assignee and task.created_by:
            NotificationService.notify(
                recipient=task.assignee,
                actor=task.created_by,
                notification_type="task_assigned",
                message=f"Task assigned: {task.title}",
                organization=task.project.organization,
                metadata={
                    "task_id": str(task.id),
                    "project_id": str(task.project.id),
                    "project_name": task.project.name,
                },
            )

    @staticmethod
    def notify_task_updated(task: Task) -> None:
        if task.assignee:
            NotificationService.notify(
                recipient=task.assignee,
                actor=task.created_by,
                notification_type="task_updated",
                message=f"Task updated: {task.title}",
                organization=task.project.organization,
                metadata={
                    "task_id": str(task.id),
                    "project_id": str(task.project.id),
                },
            )
