from unittest.mock import patch

import pytest
from django.db import OperationalError

pytestmark = pytest.mark.django_db


# --- health -----------------------------------------------------------------
def test_health(api_client):
    response = api_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_returns_503_when_database_is_down(api_client):
    with patch("notifications.views.connection.cursor", side_effect=OperationalError):
        response = api_client.get("/health")
    assert response.status_code == 503
    assert response.json() == {"status": "error"}
