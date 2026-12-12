import sqlite3
import pytest
from fastapi.testclient import TestClient

from measurement_api import app
from measurement_history import insert_measurements
from measurement_api import create_measurement


def test_max_endpoint_returns_highest_temperature_for_requested_device(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)

    measurements = [
        ("101", "2026-12-05 10:00:00", 80.0),
        ("101", "2026-12-05 10:10:00", 72.0),
        ("102", "2026-12-05 10:20:00", 90.0),
    ]

    connection = sqlite3.connect("measurements.db")
    try:
        insert_measurements(connection, measurements)
        connection.commit()
    finally:
        connection.close()

    with TestClient(app) as client:
        response = client.get("/devices/101/max")

    assert response.status_code == 200
    assert response.json() == {"device_id": "101", "max_temperature": 80.0}


def test_get_measurements_returns_two_latest_rows_for_requested_device(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    measurements = [
    ("101", "2026-12-05 09:00:00", 68.5),
    ("101", "2026-12-05 09:10:00", 72.0),
    ("101", "2026-12-05 09:20:00", 65.0),
    ("102", "2026-12-05 09:30:00", 55.1),
    ]

    connection = sqlite3.connect("measurements.db")
    try:
        insert_measurements(connection, measurements)
        connection.commit()

    finally:
        connection.close()

    with TestClient(app) as client:
        response = client.get("/devices/101/measurements?limit=2")

    assert response.status_code == 200
    assert response.json() == [
                            {
                                "device_id": "101",
                                "measured_at": "2026-12-05 09:20:00",
                                "temperature": 65.0
                            },
                            {
                                "device_id": "101",
                                "measured_at": "2026-12-05 09:10:00",
                                "temperature": 72.0
                            }
                        ]


def test_create_measurement_saves_valid_measurement(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    payload = {
    "device_id": "101",
    "measured_at": "2026-12-10 09:00:00",
    "temperature": 76.5,
    }

    with TestClient(app) as client:
        created = client.post("/measurements", json=payload)
        assert created.status_code == 201
        assert created.json() == payload

        latest = client.get("/devices/101/latest")
        assert latest.status_code == 200
        assert latest.json() == payload

def test_create_measurement_rejects_invalid_temperature_without_saving(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    payload = {
    "device_id": "101",
    "measured_at": "2026-12-10 09:00:00",
    "temperature": "N/A",
    }

    measurements = [
        ("101", "2026-12-05 10:00:00", 80.0),
    ]

    connection = sqlite3.connect("measurements.db")
    try:
        insert_measurements(connection, measurements)
        connection.commit()

        count_query = "SELECT COUNT(*) FROM measurements"
        count_before = connection.execute(count_query).fetchone()[0]

        with TestClient(app) as client:
            created = client.post("/measurements", json=payload)
            assert created.status_code == 422

        count_after = connection.execute(count_query).fetchone()[0]
        assert count_after == count_before

    finally:
        connection.close()


@pytest.mark.parametrize(
    "invalid_measured_at",
    [
        "včera",
        "2026-02-30 09:00:00",
        "2026-2-03 09:00:00",
    ],
    ids=["free-text", "nonexistent-date", "single-digit-month"],
)
def test_create_measurement_rejects_invalid_measured_at_without_saving(
    tmp_path, monkeypatch, invalid_measured_at
):
    monkeypatch.chdir(tmp_path)

    payload = {
        "device_id": "101",
        "measured_at": invalid_measured_at,
        "temperature": 76.5,
    }
    
    measurements = [
    ("101", "2026-12-05 10:00:00", 80.0),
    ]

    connection = sqlite3.connect("measurements.db")
    try:
        insert_measurements(connection, measurements) 
        connection.commit()

        count_query = "SELECT COUNT(*) FROM measurements"
        count_before = connection.execute(count_query).fetchone()[0]

        with TestClient(app) as client:
            created = client.post("/measurements", json=payload)
            assert created.status_code == 422

        count_after = connection.execute(count_query).fetchone()[0]
        assert count_after == count_before

    finally:
        connection.close()


def test_create_measurement_returns_conflict_for_duplicate(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    payload = {
        "device_id": "101",
        "measured_at": "2026-12-10 09:00:00",
        "temperature": 76.5,
    }

    with TestClient(app) as client:
        first_response = client.post("/measurements", json=payload)
        assert first_response.status_code == 201

        duplicate_response = client.post("/measurements", json=payload)
        assert duplicate_response.status_code == 409

    connection = sqlite3.connect("measurements.db")
    try:
        count = connection.execute(
            "SELECT COUNT(*) FROM measurements"
        ).fetchone()[0]
        assert count == 1
    finally:
        connection.close()
