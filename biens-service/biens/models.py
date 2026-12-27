from django.core.exceptions import ValidationError
from django.db import models


class Bien(models.Model):
    class Type(models.TextChoices):
        APPARTEMENT = 'appartement', 'Appartement'
        MAISON = 'maison', 'Maison'
        STUDIO = 'studio', 'Studio'
        TERRAIN = 'terrain', 'Terrain'

    class Transaction(models.TextChoices):
        VENTE = 'vente', 'Vente'
        LOCATION = 'location', 'Location'

    class Statut(models.TextChoices):
        DISPONIBLE = 'disponible', 'Disponible'
        VENDU = 'vendu', 'Vendu'
        LOUE = 'loue', 'Loué'

    titre = models.CharField(max_length=255)
    type = models.CharField(max_length=20, choices=Type.choices)
    transaction = models.CharField(max_length=20, choices=Transaction.choices)
    ville = models.CharField(max_length=100, db_index=True)
    surface = models.PositiveIntegerField(help_text="Surface in m²")
    # Total price for a sale, monthly rent for a rental.
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    statut = models.CharField(
        max_length=20, choices=Statut.choices, default=Statut.DISPONIBLE
    )
    description = models.TextField(blank=True)
    vendeur_nom = models.CharField(max_length=100)
    vendeur_email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.titre} ({self.ville})"

    def clean(self):
        # Collect every error and raise once, so the caller sees all problems.
        errors = {}

        # A sold property must be a sale, a rented one a rental.
        if self.statut == self.Statut.VENDU and self.transaction != self.Transaction.VENTE:
            errors['statut'] = "'vendu' n'est autorisé que pour une vente."
        elif self.statut == self.Statut.LOUE and self.transaction != self.Transaction.LOCATION:
            errors['statut'] = "'loue' n'est autorisé que pour une location."

        if self.prix is not None and self.prix < 0:
            errors['prix'] = "Le prix ne peut pas être négatif."

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        # Django does not call clean() on save(); do it so the rules always hold.
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def prix_label(self) -> str:
        """'250 000 €' for a sale, '950 € / mois' for a rental."""
        # Whole euros are shown without decimals; space as thousands separator.
        if self.prix == self.prix.to_integral_value():
            amount = f"{int(self.prix):,}".replace(",", " ")
        else:
            amount = f"{self.prix:,.2f}".replace(",", " ").replace(".", ",")

        if self.transaction == self.Transaction.LOCATION:
            return f"{amount} € / mois"
        return f"{amount} €"
