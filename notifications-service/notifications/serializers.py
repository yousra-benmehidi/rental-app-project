"""Check the events read from Redis, and format the API responses (see docs/api.md)."""
from rest_framework import serializers

from .models import Notification


class BienSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    # Same limit as in Biens, so the subject always fits in Notification.sujet.
    titre = serializers.CharField(max_length=255)
    ville = serializers.CharField()
    prix_label = serializers.CharField()
    vendeur_nom = serializers.CharField()
    vendeur_email = serializers.EmailField()


class ClientSerializer(serializers.Serializer):
    nom = serializers.CharField()
    telephone = serializers.CharField()
    email = serializers.EmailField()


class DonneesSerializer(serializers.Serializer):
    visite_id = serializers.IntegerField(min_value=1)
    bien = BienSerializer()
    client = ClientSerializer()
    date_souhaitee = serializers.DateTimeField()
    message = serializers.CharField(allow_blank=True, default="")


class EvenementSerializer(serializers.Serializer):
    """The whole visite_demandee event."""

    type = serializers.ChoiceField(choices=["visite_demandee"])
    date = serializers.DateTimeField()
    donnees = DonneesSerializer()


class NotificationSerializer(serializers.ModelSerializer):
    """Response of GET /notifications."""

    class Meta:
        model = Notification
        fields = [
            "id",
            "visite_id",
            "destinataire",
            "sujet",
            "contenu",
            "canal",
            "statut",
            "sent_at",
        ]
