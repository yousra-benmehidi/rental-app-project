from django.db import models


class DemandeVisite(models.Model):
    STATUT_EN_ATTENTE = "en_attente"
    STATUT_ENVOYEE = "envoyee"
    STATUT_ECHEC = "echec"
    STATUTS = [
        (STATUT_EN_ATTENTE, "En attente"),
        (STATUT_ENVOYEE, "Envoyée"),
        (STATUT_ECHEC, "Échec"),
    ]

    bien_id = models.IntegerField()
    nom = models.CharField(max_length=100)
    telephone = models.CharField(max_length=30)
    email = models.EmailField()
    date_souhaitee = models.DateTimeField()
    message = models.TextField(blank=True)
    statut = models.CharField(
        max_length=20, choices=STATUTS, default=STATUT_EN_ATTENTE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Visite {self.id} - bien {self.bien_id} - {self.nom}"