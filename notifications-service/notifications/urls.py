from django.urls import path

from .views import NotificationListView, health

urlpatterns = [
    path("health", health, name="health"),
    path("notifications", NotificationListView.as_view(), name="notifications"),
]
