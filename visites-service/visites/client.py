"""Appels de Visites vers les autres services (Biens et Notifications)."""
import logging

import httpx
from django.conf import settings

logger = logging.getLogger(__name__)

# Si l'autre service ne répond pas en 3 secondes, on abandonne.
TIMEOUT = 3.0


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


def notifier(demande, bien):
    """Envoie la notification au vendeur. Renvoie True si ça a marché, False sinon."""
    url = f"{settings.NOTIFICATIONS_URL}/notifications"
    corps = {
        "type": "demande_visite",
        "destinataire": bien.get("vendeur_email"),
        "sujet": f"Demande de visite pour : {bien.get('titre')}",
        "message": (
            f"{demande.nom} ({demande.email}, {demande.telephone}) "
            f"souhaite visiter le bien n°{demande.bien_id}."
        ),
    }
    try:
        reponse = httpx.post(url, json=corps, timeout=TIMEOUT)
        reponse.raise_for_status()
    except httpx.HTTPError:
        logger.exception("event=notification_failed demande_id=%s", demande.id)
        return False
    return True