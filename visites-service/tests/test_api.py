import json

import httpx
import pytest
import redis
import respx
from rest_framework.test import APIClient

from visites.models import DemandeVisite

BIENS = "http://localhost:8001"

DONNEES = {
    "bien_id": 1,
    "nom": "Test",
    "telephone": "0600000000",
    "email": "t@t.fr",
    "date_souhaitee": "01/03/2037 10:00",
    "message": "ok",
}

BIEN_DISPONIBLE = {
    "id": 1,
    "titre": "Appartement Paris",
    "ville": "Paris",
    "prix_label": "250 000 €",
    "statut": "disponible",
    "vendeur_nom": "Vendeur",
    "vendeur_email": "vendeur@example.com",
}


class FauxRedis:
    """Remplace Redis dans les tests : garde les événements en mémoire."""

    def __init__(self):
        self.listes = {}
        self.panne = False

    def rpush(self, cle, valeur):
        if self.panne:
            raise redis.ConnectionError("Redis est arrêté")
        self.listes.setdefault(cle, []).append(valeur)
        return len(self.listes[cle])


@pytest.fixture
def faux_redis(monkeypatch):
    faux = FauxRedis()
    monkeypatch.setattr(redis.Redis, "from_url", staticmethod(lambda *a, **k: faux))
    return faux


@pytest.fixture
def client():
    return APIClient()


@pytest.mark.django_db
@respx.mock
def test_creation_ok(client, faux_redis):
    respx.get(f"{BIENS}/biens/1").mock(return_value=httpx.Response(200, json=BIEN_DISPONIBLE))
    r = client.post("/visites", DONNEES, format="json")
    assert r.status_code == 201
    assert r.json()["statut"] == "envoyee"
    assert DemandeVisite.objects.count() == 1
    assert len(faux_redis.listes["visites:evenements"]) == 1


@pytest.mark.django_db
@respx.mock
def test_bien_absent_404(client, faux_redis):
    respx.get(f"{BIENS}/biens/1").mock(return_value=httpx.Response(404))
    r = client.post("/visites", DONNEES, format="json")
    assert r.status_code == 404
    assert DemandeVisite.objects.count() == 0
    assert faux_redis.listes == {}


@pytest.mark.django_db
@respx.mock
def test_bien_non_disponible_409(client, faux_redis):
    bien = {**BIEN_DISPONIBLE, "statut": "vendu"}
    respx.get(f"{BIENS}/biens/1").mock(return_value=httpx.Response(200, json=bien))
    r = client.post("/visites", DONNEES, format="json")
    assert r.status_code == 409
    assert DemandeVisite.objects.count() == 0
    assert faux_redis.listes == {}


@pytest.mark.django_db
@respx.mock
def test_biens_injoignable_503(client, faux_redis):
    respx.get(f"{BIENS}/biens/1").mock(side_effect=httpx.ConnectError("down"))
    r = client.post("/visites", DONNEES, format="json")
    assert r.status_code == 503
    assert DemandeVisite.objects.count() == 0


@pytest.mark.django_db
@respx.mock
def test_redis_injoignable_garde_la_demande(client, faux_redis):
    respx.get(f"{BIENS}/biens/1").mock(return_value=httpx.Response(200, json=BIEN_DISPONIBLE))
    faux_redis.panne = True
    r = client.post("/visites", DONNEES, format="json")
    assert r.status_code == 201
    assert r.json()["statut"] == "echec"
    assert DemandeVisite.objects.get().statut == "echec"


@pytest.mark.django_db
@respx.mock
def test_evenement_respecte_le_contrat(client, faux_redis):
    respx.get(f"{BIENS}/biens/1").mock(return_value=httpx.Response(200, json=BIEN_DISPONIBLE))
    r = client.post("/visites", DONNEES, format="json")
    assert r.status_code == 201

    evenement = json.loads(faux_redis.listes["visites:evenements"][0])
    assert evenement["type"] == "visite_demandee"
    assert "date" in evenement

    corps = evenement["donnees"]
    assert set(corps) == {"visite_id", "bien", "client", "date_souhaitee", "message"}
    assert corps["visite_id"] == r.json()["id"]
    assert corps["bien"]["vendeur_email"] == "vendeur@example.com"
    assert corps["client"]["nom"] == "Test"
    assert corps["date_souhaitee"].startswith("2037-03-01T10:00:00")
    assert corps["date_souhaitee"].endswith("+01:00")


@pytest.mark.django_db
def test_date_passee_400(client):
    r = client.post("/visites", {**DONNEES, "date_souhaitee": "01/01/2020 10:00"}, format="json")
    assert r.status_code == 400


@pytest.mark.django_db
def test_liste_des_visites_d_un_bien(client):
    DemandeVisite.objects.create(
        bien_id=2, nom="A", telephone="1", email="a@a.fr",
        date_souhaitee="2037-03-01T10:00:00Z",
    )
    r = client.get("/biens/2/visites")
    assert r.status_code == 200
    assert len(r.json()) == 1 or r.json().get("count") == 1


@pytest.mark.django_db
def test_detail_d_une_demande(client):
    demande = DemandeVisite.objects.create(
        bien_id=2, nom="A", telephone="1", email="a@a.fr",
        date_souhaitee="2037-03-01T10:00:00Z",
    )
    r = client.get(f"/visites/{demande.id}")
    assert r.status_code == 200
    assert r.json()["bien_id"] == 2


@pytest.mark.django_db
@pytest.mark.parametrize("methode", ["put", "patch", "delete"])
def test_demande_en_lecture_seule_405(client, methode):
    demande = DemandeVisite.objects.create(
        bien_id=2, nom="A", telephone="1", email="a@a.fr",
        date_souhaitee="2037-03-01T10:00:00Z",
    )
    r = getattr(client, methode)(f"/visites/{demande.id}", DONNEES, format="json")
    assert r.status_code == 405
    demande.refresh_from_db()
    assert demande.bien_id == 2


@pytest.mark.django_db
def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}