from unittest.mock import patch

import pytest
from django.db import OperationalError

pytestmark = pytest.mark.django_db


# --- list ---------------------------------------------------------------
def test_list_is_empty_at_first(api_client):
    response = api_client.get("/notifications")
    assert response.status_code == 200
    assert response.json() == []


def test_list_returns_most_recent_first(api_client, make_notification):
    make_notification(visite_id=1)
    make_notification(visite_id=2)
    results = api_client.get("/notifications").json()
    assert [n["visite_id"] for n in results] == [2, 1]


def test_list_returns_the_fields_of_the_contract(api_client, make_notification):
    make_notification()
    result = api_client.get("/notifications").json()[0]
    assert set(result) == {
        "id", "visite_id", "destinataire", "sujet", "contenu", "canal", "statut", "sent_at",
    }


def test_post_is_not_allowed(api_client):
    # Notifications are only created from events.
    assert api_client.post("/notifications", {}, format="json").status_code == 405


# --- health -----------------------------------------------------------------
def test_health(api_client):
    response = api_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_returns_503_when_database_is_down(api_client):
    with patch("notifications.views.connection.cursor", side_effect=OperationalError):
        response = api_client.get("/health")
    assert response.status_code == 503
    assert response.json() == {"status": "error"}
