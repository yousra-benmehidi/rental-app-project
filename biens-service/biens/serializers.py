from rest_framework import serializers

from .models import Bien


class BienSerializer(serializers.ModelSerializer):
    # Property on the model, so output only.
    prix_label = serializers.ReadOnlyField()

    class Meta:
        model = Bien
        fields = [
            "id",
            "titre",
            "type",
            "transaction",
            "ville",
            "surface",
            "prix",
            "prix_label",
            "statut",
            "description",
            "vendeur_nom",
            "vendeur_email",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate(self, attrs):
        # On PUT/PATCH some fields may be missing from attrs: fall back to the
        # stored instance so the rule is always checked on the final values.
        transaction = attrs.get("transaction", getattr(self.instance, "transaction", None))
        statut = attrs.get("statut", getattr(self.instance, "statut", None))

        if statut == Bien.Statut.VENDU and transaction != Bien.Transaction.VENTE:
            raise serializers.ValidationError(
                {"statut": "'vendu' n'est autorisé que pour une vente."}
            )
        if statut == Bien.Statut.LOUE and transaction != Bien.Transaction.LOCATION:
            raise serializers.ValidationError(
                {"statut": "'loue' n'est autorisé que pour une location."}
            )
        return attrs

    def validate_prix(self, value):
        if value < 0:
            raise serializers.ValidationError("Le prix ne peut pas être négatif.")
        return value


class StatutSerializer(serializers.Serializer):
    """Body of PATCH /biens/{id}/statut."""

    statut = serializers.ChoiceField(choices=Bien.Statut.choices)
