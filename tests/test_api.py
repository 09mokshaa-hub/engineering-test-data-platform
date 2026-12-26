import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_measurements.db"

    monkeypatch.setattr(database, "DB_PATH", test_db)
    database.init_db()

    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_measurement(client):
    response = client.post(
        "/measurements",
        json={
            "device_id": "ESP32-001",
            "parameter": "temperature",
            "value": 28.5,
            "unit": "C"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "UNASSESSED"


def test_measurement_passes_limit(client):
    client.post(
        "/limits",
        json={
            "parameter": "temperature",
            "unit": "C",
            "min_value": 20,
            "max_value": 30
        }
    )

    response = client.post(
        "/measurements",
        json={
            "device_id": "ESP32-001",
            "parameter": "temperature",
            "value": 25,
            "unit": "C"
        }
    )

    assert response.json()["status"] == "PASS"


def test_measurement_fails_limit(client):
    client.post(
        "/limits",
        json={
            "parameter": "temperature",
            "unit": "C",
            "min_value": 20,
            "max_value": 30
        }
    )

    response = client.post(
        "/measurements",
        json={
            "device_id": "ESP32-001",
            "parameter": "temperature",
            "value": 35,
            "unit": "C"
        }
    )

    assert response.json()["status"] == "FAIL"


def test_invalid_measurement(client):
    response = client.post(
        "/measurements",
        json={
            "device_id": "ESP32-001",
            "parameter": "temperature",
            "value": "hello",
            "unit": "C"
        }
    )

    assert response.status_code == 422


def test_filter_measurements(client):
    client.post(
        "/measurements",
        json={
            "device_id": "ESP32-001",
            "parameter": "temperature",
            "value": 28.5,
            "unit": "C"
        }
    )

    response = client.get(
        "/measurements",
        params={"device_id": "ESP32-001"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_statistics(client):
    client.post(
        "/measurements",
        json={
            "device_id": "ESP32-001",
            "parameter": "temperature",
            "value": 28.5,
            "unit": "C"
        }
    )

    response = client.get("/statistics")

    assert response.status_code == 200
    assert response.json()[0]["total_readings"] == 1