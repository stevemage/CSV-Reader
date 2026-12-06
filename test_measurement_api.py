import sqlite3

from fastapi.testclient import TestClient

from measurement_api import app
from measurement_history import insert_measurements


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