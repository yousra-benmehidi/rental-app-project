"""Handle the events published by Visites in Redis (format in docs/api.md)."""
import json
import logging

from django.core.exceptions import ValidationError

from .serializers import EvenementSerializer
from .services import creer_notification

logger = logging.getLogger(__name__)

# Redis lists
A_TRAITER = "visites:evenements"
EN_COURS = "notifications:en_cours"
REJETS = "notifications:rejets"


def attendre_evenement(client):
    """Wait up to 5 s for an event and move it to EN_COURS. None if there is none."""
    return client.blmove(A_TRAITER, EN_COURS, timeout=5, src="LEFT", dest="RIGHT")


def traiter(client, texte):
    """Handle one event of EN_COURS, then remove it from that list."""
    try:
        serializer = EvenementSerializer(data=json.loads(texte))
        if serializer.is_valid():
            creer_notification(serializer.validated_data["donnees"])
        else:
            rejeter(client, texte, serializer.errors)
    except (ValueError, ValidationError) as exc:
        # Not JSON, or refused by the Notification model.
        rejeter(client, texte, exc)
    # Only now: if we crash before this line, the event is still in EN_COURS.
    client.lrem(EN_COURS, 1, texte)


def rejeter(client, texte, raison):
    """Keep an invalid event aside, so it does not block the next ones."""
    client.rpush(REJETS, texte)
    logger.error("event=evenement_rejected raison=%r", raison)


def reprendre(client):
    """Handle the events left in EN_COURS by a crash."""
    for texte in client.lrange(EN_COURS, 0, -1):
        traiter(client, texte)
