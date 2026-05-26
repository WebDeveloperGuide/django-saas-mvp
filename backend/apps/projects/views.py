from __future__ import annotations

from rest_framework import mixins, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.decorators import action

from apps.notifications.services import NotificationService
from apps.workspace.models import OrganizationMembership
from .models import Comment, Project, Task
from .serializers import (
    CommentSerializer,
    ProjectCreateSerializer,
    ProjectSerializer,
    TaskCreateUpdateSerializer,
    TaskSerializer,
)
from .selectors import get_projects_for_user, get_tasks_for_project
from .services import ProjectEventService

PERMISSION_DENIED_NOT_MEMBER = "User is not a member of the organization."


class ProjectViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == "create":
            return ProjectCreateSerializer
        return ProjectSerializer

    def get_queryset(self):
        return get_projects_for_user(self.request.user)

    def perform_create(self, serializer):
        organization = serializer.validated_data["organization"]
        if not OrganizationMembership.objects.filter(
            organization=organization,
            user=self.request.user,
            is_active=True,
        ).exists():
            raise permissions.PermissionDenied(PERMISSION_DENIED_NOT_MEMBER)
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["get"], url_path="tasks")
    def tasks(self, request, pk=None):
        project = self.get_object()
        tasks = get_tasks_for_project(project.id)
        serializer = TaskSerializer(tasks, many=True)
        return Response(serializer.data)


class TaskViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action in {"create", "update", "partial_update"}:
            return TaskCreateUpdateSerializer
        return TaskSerializer

    def get_queryset(self):
        return Task.objects.filter(
            project__organization__memberships__user=self.request.user,
            project__organization__memberships__is_active=True,
        ).select_related("assignee", "created_by", "project")

    def perform_create(self, serializer):
        project = serializer.validated_data["project"]
        if not OrganizationMembership.objects.filter(
            organization=project.organization,
            user=self.request.user,
            is_active=True,
        ).exists():
            raise permissions.PermissionDenied(PERMISSION_DENIED_NOT_MEMBER)
        task = serializer.save(created_by=self.request.user)
        ProjectEventService.notify_task_assigned(task)

    def perform_update(self, serializer):
        task = serializer.save()
        ProjectEventService.notify_task_updated(task)


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Comment.objects.filter(
            task__project__organization__memberships__user=self.request.user,
            task__project__organization__memberships__is_active=True,
        ).select_related("author", "task")

    def perform_create(self, serializer):
        task = serializer.validated_data["task"]
        if not OrganizationMembership.objects.filter(
            organization=task.project.organization,
            user=self.request.user,
            is_active=True,
        ).exists():
            raise permissions.PermissionDenied(PERMISSION_DENIED_NOT_MEMBER)
        comment = serializer.save(author=self.request.user)
        if task.assignee:
            NotificationService.notify(
                recipient=task.assignee,
                actor=self.request.user,
                notification_type="comment_added",
                message=f"New comment on task: {task.title}",
                organization=task.project.organization,
                metadata={
                    "task_id": str(task.id),
                    "project_id": str(task.project.id),
                    "comment_id": str(comment.id),
                },
            )
