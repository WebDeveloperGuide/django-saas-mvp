from __future__ import annotations

from django.contrib.auth import get_user_model
from django.db.models import QuerySet

from apps.workspace.models import OrganizationMembership
from .models import Comment, Project, Task

User = get_user_model()


def get_projects_for_user(user: User) -> QuerySet[Project]:
    return Project.objects.filter(
        organization__memberships__user=user,
        organization__memberships__is_active=True,
        organization__is_active=True,
    ).select_related("organization", "created_by").prefetch_related("tasks")


def get_tasks_for_project(project_id: str) -> QuerySet[Task]:
    return Task.objects.filter(project_id=project_id).select_related("assignee", "created_by")


def get_comments_for_task(task_id: str) -> QuerySet[Comment]:
    return Comment.objects.filter(task_id=task_id).select_related("author")
