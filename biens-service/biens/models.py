from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import ForeignKey

class Bien(models.Model):
    #info bien
    titre = models.CharField(max_length=255)
    description = models.TextField()
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    type_bien = models.CharField(max_length=50, choices=[('appartement', 'Appartement'), ('maison', 'Maison'), ('terrain', 'Terrain'), ('studio', 'Studio'), ('local commercial', 'Local Commercial')])
    type_transaction = models.CharField(max_length=50, choices=[('vente', 'Vente'), ('location', 'Location')])
    charges = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    surface_m2 = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    etage = models.IntegerField(null=True, blank=True)
    nb_chambres = models.IntegerField(null=True, blank=True)
    nb_pieces = models.IntegerField(null=True, blank=True)
    meuble = models.BooleanField(default=False)
    addresse = models.CharField(max_length=255)
    code_postal = models.CharField(max_length=20)
    ville = models.CharField(max_length=100)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    status = models.CharField(max_length=50, choices=[('disponible', 'Disponible'), ('vendu', 'Vendu'), ('loué', 'Loué')], default='disponible')
    date_disponibilite = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    #info proprietaire
    proprietaire = ForeignKey('Proprietaire', on_delete=models.CASCADE, related_name='biens')

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.titre

    def clean(self):
        # Collect every error and raise once, so the caller sees all problems.
        errors = {}

        # Business rule: a sold property must be a sale, a rented one a rental.
        if self.status == 'vendu' and self.type_transaction != 'vente':
            errors['status'] = "'vendu' n'est autorisé que pour une vente."
        elif self.status == 'loué' and self.type_transaction != 'location':
            errors['status'] = "'loué' n'est autorisé que pour une location."

        # Numeric fields must not be negative (None = not provided).
        non_negative = {
            'prix': 'Le prix',
            'surface_m2': 'La surface',
            'etage': "L'étage",
            'nb_chambres': 'Le nombre de chambres',
            'nb_pieces': 'Le nombre de pièces',
        }
        for field, label in non_negative.items():
            value = getattr(self, field)
            if value is not None and value < 0:
                errors[field] = f"{label} ne peut pas être négatif."

        if errors:
            raise ValidationError(errors)

    @property
    def prix_label(self) -> str:
        """'250 000 €' for a sale, '950 € / mois' for a rental."""
        # Whole euros are shown without decimals; space as thousands separator.
        if self.prix == self.prix.to_integral_value():
            amount = f"{int(self.prix):,}".replace(",", " ")
        else:
            amount = f"{self.prix:,.2f}".replace(",", " ").replace(".", ",")

        if self.type_transaction == 'location':
            return f"{amount} € / mois"
        return f"{amount} €"

class PhotoBien(models.Model):
    bien = ForeignKey(Bien, on_delete=models.CASCADE, related_name='photos')
    id = models.AutoField(primary_key=True)
    image = models.ImageField(upload_to='photos_biens/')
    ordre= models.IntegerField(default=0)
    est_principale = models.BooleanField(default=False) #cover pic or not 
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Photo de {self.bien.titre}"

class BienEquipement(models.Model):
    bien = ForeignKey(Bien, on_delete=models.CASCADE, related_name='equipements')
    nom = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.nom} pour {self.bien.titre}"

class Proprietaire(models.Model):
    id = models.AutoField(primary_key=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField()
    telephone = models.CharField(max_length=20)
    type_proprietaire = models.CharField(max_length=50, choices=[('particulier', 'Particulier'), ('agence', 'Agence')])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.nom} {self.prenom}"