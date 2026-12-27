import pytest
from django.core.exceptions import ValidationError

from notifications.models import Notification

pytestmark = pytest.mark.django_db


def test_default_canal_is_simule(make_notification):
    assert make_notification().canal == "simule"


def test_sent_at_is_filled_automatically(make_notification):
    assert make_notification().sent_at is not None


def test_echec_is_saved(make_notification):
    make_notification(statut="echec")
    assert Notification.objects.get().statut == "echec"


def test_statut_is_required():
    with pytest.raises(ValidationError):
        Notification.objects.create(
            visite_id=1, destinataire="a@example.com", sujet="s", contenu="c"
        )


@pytest.mark.parametrize(
    "field, value",
    [("canal", "whatsapp"), ("statut", "inconnu"), ("destinataire", "pas-un-email")],
)
def test_invalid_value_refused(make_notification, field, value):
    with pytest.raises(ValidationError):
        make_notification(**{field: value})


def test_same_visite_refused_twice(make_notification):
    make_notification(visite_id=12)
    with pytest.raises(ValidationError):
        make_notification(visite_id=12)


def test_most_recent_first(make_notification):
    first = make_notification(visite_id=1)
    second = make_notification(visite_id=2)
    assert list(Notification.objects.all()) == [second, first]
