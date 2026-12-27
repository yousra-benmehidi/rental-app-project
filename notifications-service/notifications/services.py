"""Write the message to the seller, then send it (simulated for now) and save it."""
import logging

from django.utils import timezone

from .models import Notification

logger = logging.getLogger(__name__)


def construire_message(donnees):
    """Return (sujet, contenu) from the checked data of a visite_demandee event."""
    bien = donnees["bien"]
    client = donnees["client"]
    # Always show Paris time, whatever the time zone of the event.
    date = timezone.localtime(donnees["date_souhaitee"])

    sujet = f"Demande de visite : {bien['titre']}"

    paragraphes = [
        f"Bonjour {bien['vendeur_nom']},",
        f"Vous avez reçu une demande de visite pour votre bien « {bien['titre']} » "
        f"à {bien['ville']} ({bien['prix_label']}).",
        f"Date souhaitée : {date:%d/%m/%Y} à {date:%H:%M}",
        f"Client : {client['nom']}\n"
        f"Téléphone : {client['telephone']}\n"
        f"Email : {client['email']}",
    ]
    if donnees["message"]:
        paragraphes.append(f"Message : {donnees['message']}")
    paragraphes.append("Merci de contacter le client pour confirmer la visite.")

    return sujet, "\n\n".join(paragraphes)


def creer_notification(donnees):
    """Send the message (simulated: written to the logs) and save the notification."""
    visite_id = donnees["visite_id"]

    # The same event can arrive twice: do not notify the seller again.
    existante = Notification.objects.filter(visite_id=visite_id).first()
    if existante:
        logger.info("event=notification_already_sent visite_id=%s", visite_id)
        return existante

    sujet, contenu = construire_message(donnees)
    notification = Notification.objects.create(
        visite_id=visite_id,
        destinataire=donnees["bien"]["vendeur_email"],
        sujet=sujet,
        contenu=contenu,
        canal=Notification.Canal.SIMULE,
        statut=Notification.Statut.ENVOYEE,
    )
    # %r keeps the text on one line (line breaks are shown as \n).
    logger.info(
        "event=notification_sent id=%s visite_id=%s canal=%s destinataire=%s contenu=%r",
        notification.id, visite_id, notification.canal, notification.destinataire, contenu,
    )
    return notification
