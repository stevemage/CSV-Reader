import sqlite3
from measurement_history import find_latest_measurement
from measurement_history import find_measurements
from measurement_history import insert_measurements

def test_find_latest_measurement_returns_latest_row_for_requested_device():
    measurements = [
    ("101", "2026-12-05 10:00:00", 68.5),
    ("101", "2026-12-05 10:10:00", 72.0),
    ("102", "2026-12-05 10:20:00", 65.0),
    ]
    
    connection = sqlite3.connect(":memory:")

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS measurements (
                device_id TEXT NOT NULL,
                measured_at TEXT NOT NULL,
                temperature REAL NOT NULL
            )
        """)

        connection.executemany(
            "INSERT INTO measurements (device_id, measured_at, temperature) VALUES (?, ?, ?)",
            measurements,
        )

        result = find_latest_measurement(connection, "101")
        assert result == ("101", "2026-12-05 10:10:00", 72.0)

    finally:
        connection.close()


def test_find_measurements_returns_two_latest_rows_for_requested_device():
    measurements = [
    ("101", "2026-12-05 09:00:00", 68.5),
    ("101", "2026-12-05 09:10:00", 72.0),
    ("101", "2026-12-05 09:20:00", 65.0),
    ("102", "2026-12-05 09:30:00", 55.1),
    ]

    connection = sqlite3.connect(":memory:")

    try:
        insert_measurements(connection, measurements)
        result = find_measurements(connection, "101", 2)
        assert result == [("101", "2026-12-05 09:20:00", 65.0),("101", "2026-12-05 09:10:00", 72.0)]

    finally:
        connection.close()


def test_insert_measurements_skips_duplicates_on_repeated_insert():
    measurements = [
    ("101", "2026-12-05 09:00:00", 68.5),
    ("101", "2026-12-05 09:10:00", 72.0),
    ("101", "2026-12-05 09:20:00", 65.0),
    ]

    connection = sqlite3.connect(":memory:")

    try:
        insert_measurements(connection, measurements)
        insert_measurements(connection, measurements)
        connection.commit()
        count_query = "SELECT COUNT(*) FROM measurements"
        count = connection.execute(count_query).fetchone()[0]
    finally:
        connection.close()

    assert count == 3



