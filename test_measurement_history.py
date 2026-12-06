import sqlite3
from measurement_history import find_latest_measurement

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