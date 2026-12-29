import logging

from django.db import connection
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.exceptions import APIException, NotFound
from rest_framework.response import Response

from . import client
from .models import DemandeVisite
from .serializers import DemandeVisiteSerializer

logger = logging.getLogger(__name__)


class Conflit(APIException):
    status_code = 409
    default_detail = "Ce bien n'est plus disponible."


class ServiceIndisponible(APIException):
    status_code = 503
    default_detail = "Le service Biens ne répond pas."


class VisiteListCreateView(generics.ListCreateAPIView):
    queryset = DemandeVisite.objects.all()
    serializer_class = DemandeVisiteSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)  # 400 si données invalides

        # Vérification du bien chez Biens
        try:
            bien = client.verifier_bien(serializer.validated_data["bien_id"])
        except client.BienIntrouvable:
            raise NotFound("Ce bien n'existe pas.")
        except client.BienIndisponible:
            raise Conflit()
        except client.BiensInjoignable:
            raise ServiceIndisponible()

        # On enregistre la demande, puis on notifie le vendeur
        demande = serializer.save()
        ok = client.notifier(demande, bien)
        demande.statut = "envoyee" if ok else "echec"
        demande.save()

        # La demande est conservée même si la notification échoue
        return Response(self.get_serializer(demande).data, status=status.HTTP_201_CREATED)


class VisiteDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = DemandeVisite.objects.all()
    serializer_class = DemandeVisiteSerializer


class VisitesDuBienView(generics.ListAPIView):
    serializer_class = DemandeVisiteSerializer

    def get_queryset(self):
        return DemandeVisite.objects.filter(bien_id=self.kwargs["bien_id"])


@extend_schema(exclude=True)
@api_view(["GET"])
def health(request):
    """Sonde de vie : vérifie aussi que la base répond."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception:
        logger.exception("event=health_failed")
        return Response({"status": "error"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    return Response({"status": "ok"})