from django.urls import path
from channels.routing import URLRouter

from apps.notifications.routing import websocket_urlpatterns

application = URLRouter(websocket_urlpatterns)
