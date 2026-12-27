import pytest
from rest_framework.test import APIClient

from notifications.models import Notification
from notifications.serializers import EvenementSerializer


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def make_notification():
    """Factory: make_notification(statut="echec") saves a Notification."""

    def _make(**overrides):
        data = {
            "visite_id": 12,
            "destinataire": "thomas.roux@example.com",
            "sujet": "Demande de visite : Studio proche tramway",
            "contenu": "Bonjour Thomas Roux, ...",
            "statut": "envoyee",
        }
        return Notification.objects.create(**{**data, **overrides})

    return _make


@pytest.fixture
def evenement():
    """Valid visite_demandee event, as published by Visites."""
    return {
        "type": "visite_demandee",
        "date": "2027-01-04T10:29:58+01:00",
        "donnees": {
            "visite_id": 12,
            "bien": {
                "id": 3,
                "titre": "Studio proche tramway",
                "ville": "Lyon",
                "prix_label": "520 € / mois",
                "vendeur_nom": "Thomas Roux",
                "vendeur_email": "thomas.roux@example.com",
            },
            "client": {
                "nom": "Dina Benali",
                "telephone": "0612345678",
                "email": "dina@example.com",
            },
            "date_souhaitee": "2027-01-10T14:00:00+01:00",
            "message": "Disponible plutôt l'après-midi.",
        },
    }


@pytest.fixture
def donnees(evenement):
    """The data of the event, after the serializer checked it."""
    serializer = EvenementSerializer(data=evenement)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data["donnees"]
