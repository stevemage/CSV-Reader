import sqlite3
import csv

def find_latest_measurement(connection, device_id):
    cursor = connection.execute(
        """
        SELECT device_id, measured_at, temperature
        FROM measurements
        WHERE device_id = ?
        ORDER BY measured_at DESC
        LIMIT 1
        """,
        (device_id,),
    )
    return cursor.fetchone()


def find_max_temperature(connection, device_id):
    cursor = connection.execute(
        """
        SELECT temperature
        FROM measurements
        WHERE device_id = ?
        ORDER BY temperature DESC
        LIMIT 1
        """,
        (device_id,),
    )
    row = cursor.fetchone()
    return row[0] if row is not None else None

def insert_measurements(connection, measurements):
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


if __name__ == "__main__":

    measurements = []

    with open("measurement_history.csv", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            measurement = (
                row["device_id"],
                row["measured_at"],
                float(row["temperature"]),
            )
            measurements.append(measurement)
    
    connection = sqlite3.connect("measurements.db")
    try:
        insert_measurements(connection,measurements)
        connection.commit()
        print(find_latest_measurement(connection, "101"))
        print(find_max_temperature(connection,"101"))
    finally:
        connection.close()