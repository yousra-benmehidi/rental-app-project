import pytest

from notifications.models import Notification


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
