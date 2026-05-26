from __future__ import annotations

from rest_framework import serializers

from apps.workspace.models import Organization
from apps.accounts.serializers import UserSerializer
from .models import Comment, Project, Task


class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "task", "author", "content", "created_at")
        read_only_fields = ("id", "author", "created_at")


class TaskSerializer(serializers.ModelSerializer):
    assignee = UserSerializer(read_only=True)
    author = UserSerializer(source="created_by", read_only=True)

    class Meta:
        model = Task
        fields = (
            "id",
            "project",
            "title",
            "description",
            "status",
            "priority",
            "assignee",
            "due_date",
            "order",
            "created_at",
            "author",
        )
        read_only_fields = ("id", "created_at", "author")


class TaskCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = (
            "project",
            "title",
            "description",
            "status",
            "priority",
            "assignee",
            "due_date",
            "order",
        )


class ProjectSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    tasks = TaskSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = (
            "id",
            "organization",
            "name",
            "description",
            "stage",
            "is_archived",
            "created_by",
            "tasks",
            "created_at",
        )
        read_only_fields = ("id", "created_by", "tasks", "created_at")


class ProjectCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ("organization", "name", "description", "stage")
