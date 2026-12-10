import csv
from datetime import datetime

def find_over_limit_devices(rows):
    over_limit_devices = []
    for row in rows:
        try:
            temperature = float(row["temperature"] )
            limit = float(row["limit"])
        except ValueError:
            print(f"Skipping device {row['device_id']}: temperature or limit is not a number.")
            continue
        if temperature > limit:
            over_limit_devices.append(row["device_id"])
    return over_limit_devices


if __name__ == "__main__":
    with open("measurements.csv", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    over_lim_devices =  find_over_limit_devices(rows)
    print(f"IDs of devices exceeding temperature limit: {over_lim_devices}")
    print(f"Number of measurements exceeding temperature limit: {len(over_lim_devices)}")

    # print(datetime.strptime("2026-2-03 09:00:00", "%Y-%m-%d %H:%M:%S"))