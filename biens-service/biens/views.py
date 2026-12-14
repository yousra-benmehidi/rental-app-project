import logging

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import connection
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .filters import BienFilter
from .models import Bien
from .serializers import BienSerializer, StatutSerializer

logger = logging.getLogger(__name__)


class BienViewSet(viewsets.ModelViewSet):
    """List, detail and manage properties (vente / location)."""

    queryset = Bien.objects.all()
    serializer_class = BienSerializer
    filterset_class = BienFilter

    def perform_create(self, serializer):
        bien = serializer.save()
        logger.info("event=bien_created id=%s transaction=%s", bien.id, bien.transaction)

    def perform_update(self, serializer):
        bien = serializer.save()
        logger.info("event=bien_updated id=%s", bien.id)

    def perform_destroy(self, instance):
        logger.info("event=bien_deleted id=%s", instance.id)
        instance.delete()

    @extend_schema(request=StatutSerializer, responses=BienSerializer)
    @action(detail=True, methods=["patch"], url_path="statut")
    def statut(self, request, pk=None):
        """Change only the status of a property (vendu/loue rule checked)."""
        bien = self.get_object()
        body = StatutSerializer(data=request.data)
        body.is_valid(raise_exception=True)

        bien.statut = body.validated_data["statut"]
        try:
            bien.save()
        except DjangoValidationError as exc:
            # The model enforces the vendu/loue rule; turn it into a 400.
            return Response(exc.message_dict, status=status.HTTP_400_BAD_REQUEST)

        logger.info("event=bien_statut_changed id=%s statut=%s", bien.id, bien.statut)
        return Response(BienSerializer(bien).data)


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
