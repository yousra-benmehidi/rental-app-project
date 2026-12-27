"""Read the events of Visites continuously: python manage.py consommer_evenements

Run only one at a time: at start-up it takes back everything left in progress.
"""
import logging
import signal
import time

import redis
from django.conf import settings
from django.core.management.base import BaseCommand

from notifications.evenements import attendre_evenement, reprendre, traiter

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Read the visite_demandee events from Redis and create the notifications."

    def handle(self, *args, **options):
        # Kubernetes stops a container with SIGTERM: treat it like Ctrl+C.
        signal.signal(signal.SIGTERM, signal.default_int_handler)
        # The socket must wait longer than BLMOVE (5 s).
        client = redis.Redis.from_url(settings.REDIS_URL, socket_timeout=10)
        try:
            while True:
                try:
                    self.consommer(client)
                except (redis.ConnectionError, redis.TimeoutError) as exc:
                    logger.error("event=redis_unreachable raison=%r", exc)
                    time.sleep(3)
        except KeyboardInterrupt:
            logger.info("event=consumer_stopped")

    def consommer(self, client):
        reprendre(client)
        logger.info("event=consumer_ready")
        while True:
            texte = attendre_evenement(client)
            if texte:
                traiter(client, texte)
