import pytest

from notifications.serializers import EvenementSerializer


def test_valid_event_accepted(evenement):
    serializer = EvenementSerializer(data=evenement)
    assert serializer.is_valid(), serializer.errors
    assert serializer.validated_data["donnees"]["visite_id"] == 12


def test_missing_message_becomes_empty(evenement):
    del evenement["donnees"]["message"]
    serializer = EvenementSerializer(data=evenement)
    assert serializer.is_valid(), serializer.errors
    assert serializer.validated_data["donnees"]["message"] == ""


def test_empty_message_accepted(evenement):
    evenement["donnees"]["message"] = ""
    assert EvenementSerializer(data=evenement).is_valid()


def test_extra_fields_ignored(evenement):
    evenement["donnees"]["bien"]["surface"] = 24
    serializer = EvenementSerializer(data=evenement)
    assert serializer.is_valid(), serializer.errors
    assert "surface" not in serializer.validated_data["donnees"]["bien"]


@pytest.mark.parametrize("field", ["visite_id", "bien", "client", "date_souhaitee"])
def test_missing_field_refused(evenement, field):
    del evenement["donnees"][field]
    serializer = EvenementSerializer(data=evenement)
    assert not serializer.is_valid()
    assert field in serializer.errors["donnees"]


def test_invalid_seller_email_refused(evenement):
    evenement["donnees"]["bien"]["vendeur_email"] = "pas-un-email"
    serializer = EvenementSerializer(data=evenement)
    assert not serializer.is_valid()
    assert "vendeur_email" in serializer.errors["donnees"]["bien"]


def test_unknown_event_type_refused(evenement):
    evenement["type"] = "bien_vendu"
    serializer = EvenementSerializer(data=evenement)
    assert not serializer.is_valid()
    assert "type" in serializer.errors
