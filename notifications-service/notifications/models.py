from django.db import models


class Notification(models.Model):
    class Canal(models.TextChoices):
        SIMULE = "simule", "Simulé"
        EMAIL = "email", "Email"

    class Statut(models.TextChoices):
        ENVOYEE = "envoyee", "Envoyée"
        ECHEC = "echec", "Échec"

    # Plain integer, not a foreign key: the visit lives in the Visites service.
    # Unique: an event received twice must not create two notifications.
    visite_id = models.PositiveIntegerField(unique=True)
    destinataire = models.EmailField()
    # Longer than Bien.titre (255) because the subject adds text around it.
    sujet = models.CharField(max_length=300)
    contenu = models.TextField()
    canal = models.CharField(max_length=20, choices=Canal.choices, default=Canal.SIMULE)
    # No default: the code must say whether the sending worked.
    statut = models.CharField(max_length=20, choices=Statut.choices)
    # Time of the sending attempt, even if it failed.
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-sent_at", "-id"]

    def __str__(self):
        return f"{self.sujet} -> {self.destinataire} ({self.statut})"

    def save(self, *args, **kwargs):
        # Django does not check choices or emails on save(); do it here.
        self.full_clean()
        super().save(*args, **kwargs)
