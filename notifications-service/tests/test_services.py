import logging
from datetime import datetime, timezone

import pytest

from notifications.models import Notification
from notifications.services import construire_message, creer_notification


# --- construire_message -------------------------------------------------
def test_full_message(donnees):
    sujet, contenu = construire_message(donnees)
    assert sujet == "Demande de visite : Studio proche tramway"
    assert contenu == """Bonjour Thomas Roux,

Vous avez reçu une demande de visite pour votre bien « Studio proche tramway » à Lyon (520 € / mois).

Date souhaitée : 10/01/2027 à 14:00

Client : Dina Benali
Téléphone : 0612345678
Email : dina@example.com

Message : Disponible plutôt l'après-midi.

Merci de contacter le client pour confirmer la visite."""


def test_no_message_line_when_message_is_empty(donnees):
    donnees["message"] = ""
    _, contenu = construire_message(donnees)
    assert "Message :" not in contenu


def test_date_is_shown_in_paris_time(donnees):
    donnees["date_souhaitee"] = datetime(2027, 1, 10, 13, 0, tzinfo=timezone.utc)
    _, contenu = construire_message(donnees)
    assert "10/01/2027 à 14:00" in contenu


# --- creer_notification -------------------------------------------------
@pytest.mark.django_db
def test_notification_is_saved(donnees):
    creer_notification(donnees)
    notification = Notification.objects.get()
    assert notification.visite_id == 12
    assert notification.destinataire == "thomas.roux@example.com"
    assert notification.canal == "simule"
    assert notification.statut == "envoyee"


@pytest.mark.django_db
def test_notification_is_logged_on_one_line(donnees, caplog):
    with caplog.at_level(logging.INFO):
        creer_notification(donnees)
    message = caplog.records[-1].getMessage()
    assert "event=notification_sent" in message
    assert "Dina Benali" in message
    assert "\n" not in message


@pytest.mark.django_db
def test_same_visit_creates_one_notification(donnees):
    first = creer_notification(donnees)
    second = creer_notification(donnees)
    assert first == second
    assert Notification.objects.count() == 1
