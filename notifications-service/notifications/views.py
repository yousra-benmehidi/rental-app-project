import logging

from django.db import connection
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Notification
from .serializers import NotificationSerializer

logger = logging.getLogger(__name__)


class NotificationListView(generics.ListAPIView):
    """History of the notifications, most recent first (read only)."""

    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer


@extend_schema(exclude=True)
@api_view(["GET"])
def health(request):
    """Liveness / readiness probe: also checks the database answers."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception:
        logger.exception("event=health_failed")
        return Response({"status": "error"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    return Response({"status": "ok"})
