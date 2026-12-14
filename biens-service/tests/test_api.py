import pytest

pytestmark = pytest.mark.django_db


# --- list and filters ---------------------------------------------------
def test_list_returns_all(api_client, make_bien):
    make_bien()
    make_bien(titre="Autre")
    response = api_client.get("/biens")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_filter_by_transaction(api_client, make_bien):
    make_bien(transaction="vente")
    make_bien(transaction="location", prix=900)
    response = api_client.get("/biens", {"transaction": "location"})
    results = response.json()
    assert len(results) == 1
    assert results[0]["transaction"] == "location"


def test_filter_by_ville_is_case_insensitive(api_client, make_bien):
    make_bien(ville="Paris")
    make_bien(ville="Lyon")
    results = api_client.get("/biens", {"ville": "paris"}).json()
    assert [b["ville"] for b in results] == ["Paris"]


def test_filter_by_statut(api_client, make_bien):
    make_bien()
    make_bien(statut="vendu")
    results = api_client.get("/biens", {"statut": "vendu"}).json()
    assert len(results) == 1


def test_filter_by_prix_max(api_client, make_bien):
    make_bien(transaction="location", prix=500)
    make_bien(transaction="location", prix=1500)
    results = api_client.get("/biens", {"prix_max": 1000}).json()
    assert len(results) == 1
    assert results[0]["prix"] == "500.00"


# --- detail ---------------------------------------------------------------
def test_detail_includes_prix_label(api_client, make_bien):
    bien = make_bien(transaction="location", prix=950)
    body = api_client.get(f"/biens/{bien.id}").json()
    assert body["prix_label"] == "950 € / mois"


def test_unknown_id_returns_404(api_client):
    assert api_client.get("/biens/999").status_code == 404


# --- create / update / delete -------------------------------------------
def test_create_bien(api_client, bien_data):
    response = api_client.post("/biens", bien_data, format="json")
    assert response.status_code == 201
    assert response.json()["statut"] == "disponible"


def test_create_loue_on_vente_returns_400(api_client, bien_data):
    response = api_client.post(
        "/biens", {**bien_data, "transaction": "vente", "statut": "loue"}, format="json"
    )
    assert response.status_code == 400
    assert "statut" in response.json()


def test_create_with_invalid_transaction_returns_400(api_client, bien_data):
    response = api_client.post(
        "/biens", {**bien_data, "transaction": "echange"}, format="json"
    )
    assert response.status_code == 400


def test_put_updates_bien(api_client, make_bien, bien_data):
    bien = make_bien()
    response = api_client.put(
        f"/biens/{bien.id}", {**bien_data, "titre": "Nouveau titre"}, format="json"
    )
    assert response.status_code == 200
    assert response.json()["titre"] == "Nouveau titre"


def test_delete_bien(api_client, make_bien):
    bien = make_bien()
    assert api_client.delete(f"/biens/{bien.id}").status_code == 204
    assert api_client.get(f"/biens/{bien.id}").status_code == 404


# --- PATCH /biens/{id}/statut -------------------------------------------
def test_patch_statut_vendu_on_vente(api_client, make_bien):
    bien = make_bien(transaction="vente")
    response = api_client.patch(f"/biens/{bien.id}/statut", {"statut": "vendu"}, format="json")
    assert response.status_code == 200
    assert response.json()["statut"] == "vendu"


def test_patch_statut_loue_on_vente_refused(api_client, make_bien):
    bien = make_bien(transaction="vente")
    response = api_client.patch(f"/biens/{bien.id}/statut", {"statut": "loue"}, format="json")
    assert response.status_code == 400
    bien.refresh_from_db()
    assert bien.statut == "disponible"


def test_patch_statut_vendu_on_location_refused(api_client, make_bien):
    bien = make_bien(transaction="location", prix=900)
    response = api_client.patch(f"/biens/{bien.id}/statut", {"statut": "vendu"}, format="json")
    assert response.status_code == 400


def test_patch_statut_invalid_value_refused(api_client, make_bien):
    bien = make_bien()
    response = api_client.patch(f"/biens/{bien.id}/statut", {"statut": "inconnu"}, format="json")
    assert response.status_code == 400


def test_patch_statut_unknown_id_returns_404(api_client):
    response = api_client.patch("/biens/999/statut", {"statut": "vendu"}, format="json")
    assert response.status_code == 404


# --- health -----------------------------------------------------------------
def test_health(api_client):
    response = api_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
