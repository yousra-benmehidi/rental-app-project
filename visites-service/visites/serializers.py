from django.utils import timezone
from rest_framework import serializers

from .models import DemandeVisite


class DemandeVisiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = DemandeVisite
        fields = [
            "id",
            "bien_id",
            "nom",
            "telephone",
            "email",
            "date_souhaitee",
            "message",
            "statut",
            "created_at",
        ]
        read_only_fields = ["id", "statut", "created_at"]

    def validate_date_souhaitee(self, value):
        if value <= timezone.now():
            raise serializers.ValidationError(
                "La date souhaitée doit être dans le futur."
            )
        return value