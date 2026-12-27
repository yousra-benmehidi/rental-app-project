import pytest
from rest_framework.test import APIClient

from biens.models import Bien


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def bien_data():
    """Valid payload for a sale; override keys per test."""
    return {
        "titre": "Appartement test",
        "type": "appartement",
        "transaction": "vente",
        "ville": "Paris",
        "surface": 60,
        "prix": "250000",
        "description": "",
        "vendeur_nom": "Claire Martin",
        "vendeur_email": "claire@example.com",
    }


@pytest.fixture
def make_bien(bien_data):
    """Factory: make_bien(transaction="location", prix=900) saves a Bien."""

    def _make(**overrides):
        return Bien.objects.create(**{**bien_data, **overrides})

    return _make
