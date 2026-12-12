# CSV-Reader

A Python project for analyzing device temperatures and querying measurement history. The CSV analyzer identifies readings above their individual limits. The history tool imports readings into SQLite and exposes the latest reading and maximum temperature through a CLI and a FastAPI service. The API also accepts new measurements and lists recent readings for a device.

## Setup

Run the commands below from the project directory. To install the API and test dependencies:

```powershell
python -m pip install "fastapi[standard]" pytest
```

The CSV analyzer and history CLI use Python's standard library.

## Analyze temperature limits

Create a file named `measurements.csv`:

```csv
device_id,temperature,limit
101,100,70
102,70,70
103,62.3,70
104,N/A,70
```

Run the project's CSV analysis script `main.py` from the same directory. With these inputs it reports one reading above its limit, for device `101`. A reading exactly at its limit is excluded. Rows with a nonnumeric temperature or limit are skipped with a warning. The count represents readings, so a device ID can appear more than once.

## Import and query measurement history

Create `measurement_history.csv`:

```csv
device_id,measured_at,temperature
101,2026-12-05 10:00:00,80.0
101,2026-12-05 10:10:00,72.0
102,2026-12-05 10:20:00,90.0
```

Use the timestamp format `YYYY-MM-DD HH:MM:SS` consistently so that sorting the stored timestamps as text also sorts them chronologically.

```powershell
python measurement_history.py import measurement_history.csv
python measurement_history.py latest 101
python measurement_history.py max 101
```

On a fresh database, `latest 101` returns `('101', '2026-12-05 10:10:00', 72.0)` and `max 101` returns `80.0`. Both commands print `None` if the device has no readings.

The import creates `measurements.db` in the working directory. Repeated imports skip rows with the same `device_id`, `measured_at`, and `temperature`. The query commands read the existing database.

## Run the API

After importing the sample history, start the server from the directory containing `measurements.db`:

```powershell
python -m uvicorn measurement_api:app --reload
```

Open [the interactive API docs](http://127.0.0.1:8000/docs) or send requests to `http://127.0.0.1:8000` from Postman.

| Request | Example response |
| --- | --- |
| `GET /devices/101/latest` | `200 OK` with `{"device_id":"101","measured_at":"2026-12-05 10:10:00","temperature":72.0}` |
| `GET /devices/101/max` | `200 OK` with `{"device_id":"101","max_temperature":80.0}` |
| `GET /devices/999/max` | `404 Not Found` with `{"detail":"No measurement found."}` |

`/latest` and `/max` return `404` when the requested device has no measurements.

### List recent measurements

Send `GET /devices/101/measurements?limit=2`. With the sample CSV imported into a fresh database, the response is `200 OK`:

```json
[
  {"device_id": "101", "measured_at": "2026-12-05 10:10:00", "temperature": 72.0},
  {"device_id": "101", "measured_at": "2026-12-05 10:00:00", "temperature": 80.0}
]
```

Readings are ordered from newest to oldest. The optional query parameter `limit` defaults to `10` and must be an integer of at least `1`. A value of `0` returns `422`. A device without readings returns `200 OK` with an empty list (`[]`).

### Add a measurement

Send `POST /measurements` with `Content-Type: application/json` and one measurement in the request body:

```json
{
  "device_id": "101",
  "measured_at": "2026-12-10 09:00:00",
  "temperature": 76.5
}
```

On success, the API saves the measurement in SQLite and returns `201 Created` with the measurement as a JSON object. The three fields are required. `measured_at` must be a valid calendar date and time in the exact format `YYYY-MM-DD HH:MM:SS`. A nonexistent date, a one-digit month, or a temperature such as `"N/A"` returns `422` and adds no row.

A measurement with the same `device_id`, `measured_at`, and `temperature` as an existing row returns `409 Conflict` with `{"detail": "Measurement already exists."}`. The database retains the original row.

After a successful POST, `GET /devices/101/latest` returns the new reading if its timestamp is newer than the existing measurements for that device.

## Run the tests

```powershell
python -m pytest -v
```

The tests cover CSV temperature filtering, the SQLite queries for the latest reading and recent history, and the FastAPI endpoints for maximum temperature, recent history, and measurement creation. The POST tests verify that valid measurements can be read back and that invalid temperatures or timestamps leave the row count unchanged. A regression test sends the same measurement twice and checks for `201`, then `409`, with exactly one row stored. API tests use temporary SQLite databases and FastAPI's `TestClient`.
