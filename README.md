# CSV-Reader

A Python project for analyzing device temperatures and querying measurement history. The CSV analyzer identifies readings above their individual limits. The history tool imports readings into SQLite and exposes the latest reading and maximum temperature through a CLI and a FastAPI service.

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

The import creates `measurements.db` in the working directory. Repeated imports append rows, including duplicates. The query commands read the existing database.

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

Both endpoints return `404` when the requested device has no measurements.

## Run the tests

```powershell
python -m pytest -v
```

The tests cover temperature filtering, the SQLite query for the latest reading, and the maximum-temperature API endpoint. The API test uses a temporary SQLite database and calls the application through FastAPI's `TestClient`.
