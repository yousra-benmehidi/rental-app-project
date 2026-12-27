import json
from unittest.mock import Mock, patch

import pytest
from django.db import OperationalError

from notifications.evenements import EN_COURS, REJETS, reprendre, traiter
from notifications.models import Notification

pytestmark = pytest.mark.django_db


@pytest.fixture
def client():
    """Fake Redis client: records the calls, no server needed."""
    return Mock()


def test_valid_event_creates_notification(client, evenement):
    texte = json.dumps(evenement)
    traiter(client, texte)
    assert Notification.objects.get().visite_id == 12
    client.lrem.assert_called_once_with(EN_COURS, 1, texte)
    client.rpush.assert_not_called()


def test_event_received_twice_creates_one_notification(client, evenement):
    texte = json.dumps(evenement)
    traiter(client, texte)
    traiter(client, texte)
    assert Notification.objects.count() == 1
    assert client.lrem.call_count == 2


@pytest.mark.parametrize("texte", ["pas du json", b"\xff", "null", "12", "{}"])
def test_invalid_event_is_set_aside(client, texte):
    traiter(client, texte)
    assert Notification.objects.count() == 0
    client.rpush.assert_called_once_with(REJETS, texte)
    client.lrem.assert_called_once_with(EN_COURS, 1, texte)


def test_event_refused_by_the_model_is_set_aside(client, evenement):
    # Valid email, but longer than the 254 characters of the database column.
    evenement["donnees"]["bien"]["vendeur_email"] = f"a@{'b' * 60}.{'c' * 60}.{'d' * 60}.{'e' * 60}.{'f' * 20}.com"
    texte = json.dumps(evenement)
    traiter(client, texte)
    assert Notification.objects.count() == 0
    client.rpush.assert_called_once_with(REJETS, texte)


def test_event_stays_in_progress_when_database_is_down(client, evenement):
    with patch("notifications.evenements.creer_notification", side_effect=OperationalError):
        with pytest.raises(OperationalError):
            traiter(client, json.dumps(evenement))
    client.lrem.assert_not_called()
    client.rpush.assert_not_called()


def test_events_left_in_progress_are_handled_again(client, evenement):
    client.lrange.return_value = [json.dumps(evenement)]
    reprendre(client)
    assert Notification.objects.count() == 1
