import sqlite3

from fastapi import FastAPI, HTTPException, Query
from measurement_history import find_latest_measurement
from measurement_history import find_measurements
from measurement_history import find_max_temperature
from measurement_history import insert_measurements
from datetime import datetime
from pydantic import BaseModel, field_validator

app = FastAPI()

@app.get("/devices/{device_id}/latest")
def get_latest_measurement(device_id: str):
    connection = sqlite3.connect("measurements.db")
    try:
        row = find_latest_measurement(connection, device_id)
    finally:
        connection.close()

    if row is None:
        raise HTTPException(status_code=404, detail="No measurement found.")

    found_device_id, measured_at, temperature = row
    return {
        "device_id": found_device_id,
        "measured_at": measured_at,
        "temperature": temperature,
    }


@app.get("/devices/{device_id}/measurements")
def get_measurements(device_id: str, limit: int = Query(default=10, ge=1)):
    connection = sqlite3.connect("measurements.db")
    try:
        rows = find_measurements(connection, device_id, limit)
    finally:
        connection.close()

    result = []
    for row in rows:
        found_device_id, measured_at, temperature = row

        result.append({
                    "device_id": found_device_id,
                    "measured_at": measured_at,
                    "temperature": temperature,
        })
    return result


@app.get("/devices/{device_id}/max")
def get_max_temp_measurement(device_id: str):
    connection = sqlite3.connect("measurements.db")
    try:
        max_temp = find_max_temperature(connection, device_id)
    finally:
        connection.close()

    if max_temp is None:
        raise HTTPException(status_code=404, detail="No measurement found.")

    return {
        "device_id": device_id,
        "max_temperature": max_temp,
    }


class MeasurementCreate(BaseModel):
    device_id: str
    measured_at: str
    temperature: float

    @field_validator("measured_at")
    @classmethod
    def validate_measured_at(cls, value: str) -> str:
        parsed = datetime.strptime(value, "%Y-%m-%d %H:%M:%S")

        if parsed.isoformat(sep=" ", timespec="seconds") != value:
            raise ValueError("Use the format YYYY-MM-DD HH:MM:SS.")

        return value


@app.post("/measurements", status_code=201)
def create_measurement(measurement: MeasurementCreate):
    row = (
    measurement.device_id,
    measurement.measured_at,
    measurement.temperature,
    )
    
    connection = sqlite3.connect("measurements.db")
    try:
        inserted_count = insert_measurements(connection,[row])
        if inserted_count == 0:
            raise HTTPException(status_code=409, detail="Measurement already exists.")
        connection.commit()
    finally:
        connection.close()

    return measurement
