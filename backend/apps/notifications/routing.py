from django.urls import path

from .consumers import JwtTokenAuthMiddleware, NotificationConsumer

websocket_urlpatterns = [
    path("ws/notifications/", JwtTokenAuthMiddleware(NotificationConsumer.as_asgi())),
]
