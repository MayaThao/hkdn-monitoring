
from monitoring.correlator.app import create_app


def test_health_endpoint():
    client = create_app().test_client()

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"
    assert response.json["service"] == "alertmanager-webhook-receiver"


def test_health_endpoint_method_not_allowed():
    client = create_app().test_client()

    response = client.post("/health")

    assert response.status_code == 405
