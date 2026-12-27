import httpx
import pytest
import respx
from rest_framework.test import APIClient

from visites.models import DemandeVisite

BIENS = "http://localhost:8001"
NOTIFS = "http://localhost:8002"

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
    "statut": "disponible",
    "vendeur_email": "vendeur@example.com",
}


@pytest.fixture
def client():
    return APIClient()


@pytest.mark.django_db
@respx.mock
def test_creation_ok(client):
    respx.get(f"{BIENS}/biens/1").mock(return_value=httpx.Response(200, json=BIEN_DISPONIBLE))
    respx.post(f"{NOTIFS}/notifications").mock(return_value=httpx.Response(201, json={}))
    r = client.post("/visites", DONNEES, format="json")
    assert r.status_code == 201
    assert r.json()["statut"] == "envoyee"
    assert DemandeVisite.objects.count() == 1


@pytest.mark.django_db
@respx.mock
def test_bien_absent_404(client):
    respx.get(f"{BIENS}/biens/1").mock(return_value=httpx.Response(404))
    r = client.post("/visites", DONNEES, format="json")
    assert r.status_code == 404
    assert DemandeVisite.objects.count() == 0


@pytest.mark.django_db
@respx.mock
def test_bien_non_disponible_409(client):
    bien = {**BIEN_DISPONIBLE, "statut": "vendu"}
    respx.get(f"{BIENS}/biens/1").mock(return_value=httpx.Response(200, json=bien))
    r = client.post("/visites", DONNEES, format="json")
    assert r.status_code == 409
    assert DemandeVisite.objects.count() == 0


@pytest.mark.django_db
@respx.mock
def test_biens_injoignable_503(client):
    respx.get(f"{BIENS}/biens/1").mock(side_effect=httpx.ConnectError("down"))
    r = client.post("/visites", DONNEES, format="json")
    assert r.status_code == 503
    assert DemandeVisite.objects.count() == 0


@pytest.mark.django_db
@respx.mock
def test_notification_en_echec_garde_la_demande(client):
    respx.get(f"{BIENS}/biens/1").mock(return_value=httpx.Response(200, json=BIEN_DISPONIBLE))
    respx.post(f"{NOTIFS}/notifications").mock(side_effect=httpx.ConnectError("down"))
    r = client.post("/visites", DONNEES, format="json")
    assert r.status_code == 201
    assert r.json()["statut"] == "echec"
    assert DemandeVisite.objects.get().statut == "echec"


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
def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}

@pytest.mark.django_db
@respx.mock
def test_notification_contient_le_contrat(client):
    import json

    respx.get(f"{BIENS}/biens/1").mock(return_value=httpx.Response(200, json=BIEN_DISPONIBLE))
    route = respx.post(f"{NOTIFS}/notifications").mock(return_value=httpx.Response(201, json={}))
    r = client.post("/visites", DONNEES, format="json")
    assert r.status_code == 201

    corps = json.loads(route.calls.last.request.content)
    assert set(corps) == {"visite_id", "bien", "client", "date_souhaitee", "message"}
    assert corps["bien"]["vendeur_email"] == "vendeur@example.com"
    assert corps["client"]["nom"] == "Test"
    assert corps["date_souhaitee"].startswith("2037-03-01T10:00:00")
    assert corps["date_souhaitee"].endswith("+01:00")


@pytest.mark.django_db
@respx.mock
def test_notification_non_201_garde_la_demande(client):
    respx.get(f"{BIENS}/biens/1").mock(return_value=httpx.Response(200, json=BIEN_DISPONIBLE))
    respx.post(f"{NOTIFS}/notifications").mock(return_value=httpx.Response(500))
    r = client.post("/visites", DONNEES, format="json")
    assert r.status_code == 201
    assert r.json()["statut"] == "echec"