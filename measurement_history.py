import sqlite3
import csv
import argparse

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

def find_measurements(connection, device_id, limit):
    cursor = connection.execute(
        """
        SELECT device_id, measured_at, temperature
        FROM measurements
        WHERE device_id = ?
        ORDER BY measured_at DESC
        LIMIT ?
        """,
        (device_id, limit),
    )
    return cursor.fetchall()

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
            temperature REAL NOT NULL,
            UNIQUE(device_id, measured_at, temperature)
        )
    """)

    cursor = connection.executemany(
        "INSERT INTO measurements (device_id, measured_at, temperature) VALUES (?, ?, ?) ON CONFLICT (device_id, measured_at, temperature) DO NOTHING",
        measurements,
    )
    return cursor.rowcount


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)

    import_parser = commands.add_parser("import")
    import_parser.add_argument("csv_path", help="Path to the CSV file.")

    latest_parser = commands.add_parser("latest")
    latest_parser.add_argument("device_id", help="ID of the device to look up.")

    max_temp_parser = commands.add_parser("max")
    max_temp_parser.add_argument("device_id_max_temp", help="ID of the device to look up its highest temperature")

    args = parser.parse_args()
    
    connection = sqlite3.connect("measurements.db")
    try:
        
        if args.command == "import":
            measurements = []
            with open(args.csv_path, encoding="utf-8", newline="") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    measurement = (
                        row["device_id"],
                        row["measured_at"],
                        float(row["temperature"]),
                    )
                    measurements.append(measurement)
            insert_measurements(connection,measurements)
            connection.commit()

        if args.command == "latest":
            print(find_latest_measurement(connection, args.device_id))

        if args.command == "max":
            print(find_max_temperature(connection, args.device_id_max_temp))

    finally:
        connection.close()