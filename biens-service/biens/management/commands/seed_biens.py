"""Load sample properties: python manage.py seed_biens

Safe to run several times: a bien is only created if no bien with the same
title exists. Goes through Bien.save(), so the business rules are checked.
"""
from django.core.management.base import BaseCommand

from biens.models import Bien

V, L = Bien.Transaction.VENTE, Bien.Transaction.LOCATION
T = Bien.Type
S = Bien.Statut

SAMPLES = [
    # --- ventes ---
    dict(titre="Appartement lumineux près du Canal", type=T.APPARTEMENT, transaction=V,
         ville="Paris", surface=62, prix=485000, statut=S.DISPONIBLE,
         description="3 pièces au 4e étage avec balcon, proche métro.",
         vendeur_nom="Claire Martin", vendeur_email="claire.martin@example.com"),
    dict(titre="Maison familiale avec jardin", type=T.MAISON, transaction=V,
         ville="Lyon", surface=140, prix=620000, statut=S.DISPONIBLE,
         description="5 chambres, garage, jardin de 400 m².",
         vendeur_nom="Paul Durand", vendeur_email="paul.durand@example.com"),
    dict(titre="Studio rénové étudiant", type=T.STUDIO, transaction=V,
         ville="Marseille", surface=22, prix=125000, statut=S.DISPONIBLE,
         description="Idéal investissement locatif, proche université.",
         vendeur_nom="Sophie Bernard", vendeur_email="sophie.bernard@example.com"),
    dict(titre="Terrain constructible vue mer", type=T.TERRAIN, transaction=V,
         ville="Nice", surface=800, prix=390000, statut=S.DISPONIBLE,
         description="Terrain viabilisé, permis de construire accordé.",
         vendeur_nom="Marc Lefebvre", vendeur_email="marc.lefebvre@example.com"),
    dict(titre="Villa avec piscine (vendue)", type=T.MAISON, transaction=V,
         ville="Bordeaux", surface=180, prix=795000, statut=S.VENDU,
         description="Déjà vendue, conservée pour tester le statut vendu.",
         vendeur_nom="Julie Petit", vendeur_email="julie.petit@example.com"),
    # --- locations ---
    dict(titre="2 pièces meublé centre-ville", type=T.APPARTEMENT, transaction=L,
         ville="Paris", surface=38, prix=1450, statut=S.DISPONIBLE,
         description="Meublé, charges comprises, libre immédiatement.",
         vendeur_nom="Agence Rivoli", vendeur_email="contact@rivoli.example.com"),
    dict(titre="Studio proche tramway", type=T.STUDIO, transaction=L,
         ville="Lyon", surface=24, prix=520, statut=S.DISPONIBLE,
         description="Studio calme au 2e étage, tramway à 2 minutes.",
         vendeur_nom="Thomas Roux", vendeur_email="thomas.roux@example.com"),
    dict(titre="Appartement 4 pièces familial", type=T.APPARTEMENT, transaction=L,
         ville="Marseille", surface=85, prix=1150, statut=S.DISPONIBLE,
         description="3 chambres, cave, parking inclus.",
         vendeur_nom="Nadia Haddad", vendeur_email="nadia.haddad@example.com"),
    dict(titre="Maison de ville avec terrasse", type=T.MAISON, transaction=L,
         ville="Toulouse", surface=95, prix=1780, statut=S.DISPONIBLE,
         description="Terrasse, 3 chambres, quartier résidentiel.",
         vendeur_nom="Éric Moreau", vendeur_email="eric.moreau@example.com"),
    dict(titre="Studio déjà loué", type=T.STUDIO, transaction=L,
         ville="Paris", surface=19, prix=780, statut=S.LOUE,
         description="Déjà loué, conservé pour tester le statut loue.",
         vendeur_nom="Agence Rivoli", vendeur_email="contact@rivoli.example.com"),
]


class Command(BaseCommand):
    help = "Create sample properties (skips those that already exist)."

    def handle(self, *args, **options):
        created = 0
        for data in SAMPLES:
            _, was_created = Bien.objects.get_or_create(titre=data["titre"], defaults=data)
            created += was_created

        skipped = len(SAMPLES) - created
        self.stdout.write(self.style.SUCCESS(
            f"seed_biens: {created} created, {skipped} already present."
        ))
