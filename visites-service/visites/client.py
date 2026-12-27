"""Appels de Visites vers les autres services : Biens (HTTP) et Notifications (événement Redis)."""
import json
import logging

import httpx
import redis
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)

# Si l'autre service ne répond pas en 3 secondes, on abandonne.
TIMEOUT = 3.0

# Nom de la liste Redis où Visites dépose ses événements.
LISTE_EVENEMENTS = "visites:evenements"


class BienIntrouvable(Exception):
    """Biens répond 404 : ce bien n'existe pas."""


class BienIndisponible(Exception):
    """Le bien existe mais son statut n'est pas 'disponible'."""


class BiensInjoignable(Exception):
    """Biens ne répond pas, ou répond une erreur."""


def verifier_bien(bien_id):
    """Demande le bien à Biens et vérifie qu'il est disponible."""
    url = f"{settings.BIENS_URL}/biens/{bien_id}"
    try:
        reponse = httpx.get(url, timeout=TIMEOUT)
    except httpx.RequestError:
        logger.exception("event=biens_unreachable bien_id=%s", bien_id)
        raise BiensInjoignable()

    if reponse.status_code == 404:
        raise BienIntrouvable()
    if reponse.status_code != 200:
        logger.error("event=biens_error status=%s", reponse.status_code)
        raise BiensInjoignable()

    bien = reponse.json()
    if bien.get("statut") != "disponible":
        raise BienIndisponible()
    return bien


def _date_iso(date):
    """Date au format ISO avec décalage horaire, ex. 2027-01-10T14:00:00+01:00."""
    if timezone.is_naive(date):
        date = timezone.make_aware(date)
    return timezone.localtime(date).isoformat(timespec="seconds")


def notifier(demande, bien):
    """Dépose l'événement 'visite_demandee' dans Redis. Renvoie True si c'est fait, False sinon."""
    corps = {
        "visite_id": demande.id,
        "bien": {
            "id": bien.get("id"),
            "titre": bien.get("titre"),
            "ville": bien.get("ville"),
            "prix_label": bien.get("prix_label"),
            "vendeur_nom": bien.get("vendeur_nom"),
            "vendeur_email": bien.get("vendeur_email"),
        },
        "client": {
            "nom": demande.nom,
            "telephone": demande.telephone,
            "email": demande.email,
        },
        "date_souhaitee": _date_iso(demande.date_souhaitee),
        "message": demande.message or "",
    }
    evenement = {
        "type": "visite_demandee",
        "date": _date_iso(timezone.now()),
        "donnees": corps,
    }
    try:
        connexion = redis.Redis.from_url(
            settings.REDIS_URL, socket_timeout=TIMEOUT, socket_connect_timeout=TIMEOUT
        )
        connexion.rpush(LISTE_EVENEMENTS, json.dumps(evenement))
    except redis.RedisError:
        logger.exception("event=event_not_published demande_id=%s", demande.id)
        return False
    return True