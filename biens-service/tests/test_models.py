import pytest
from django.core.exceptions import ValidationError

pytestmark = pytest.mark.django_db


def test_default_statut_is_disponible(make_bien):
    assert make_bien().statut == "disponible"


def test_vendu_refused_on_location(make_bien):
    with pytest.raises(ValidationError):
        make_bien(transaction="location", statut="vendu")


def test_loue_refused_on_vente(make_bien):
    with pytest.raises(ValidationError):
        make_bien(transaction="vente", statut="loue")


def test_vendu_allowed_on_vente(make_bien):
    assert make_bien(transaction="vente", statut="vendu").statut == "vendu"


def test_loue_allowed_on_location(make_bien):
    assert make_bien(transaction="location", statut="loue").statut == "loue"


def test_negative_prix_refused(make_bien):
    with pytest.raises(ValidationError):
        make_bien(prix=-1)


def test_prix_label_vente(make_bien):
    assert make_bien(transaction="vente", prix=250000).prix_label == "250 000 €"


def test_prix_label_location(make_bien):
    assert make_bien(transaction="location", prix=950).prix_label == "950 € / mois"
