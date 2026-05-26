from __future__ import annotations

from django.contrib.auth import get_user_model
from django.utils.text import slugify

User = get_user_model()


class AuthService:
    @staticmethod
    def create_user(email: str, **extra_fields) -> User:
        email = email.lower().strip()
        defaults = {
            "username": slugify(extra_fields.get("username") or email.split("@")[0])[:150],
            **extra_fields,
        }
        user, _ = User.objects.get_or_create(email=email, defaults=defaults)
        return user
