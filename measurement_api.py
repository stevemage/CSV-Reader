import sqlite3

from fastapi import FastAPI, HTTPException
from measurement_history import find_latest_measurement
from measurement_history import find_max_temperature
from measurement_history import insert_measurements
from pydantic import BaseModel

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

@app.post("/measurements", status_code=201)
def create_measurement(measurement: MeasurementCreate):
    row = (
    measurement.device_id,
    measurement.measured_at,
    measurement.temperature,
    )
    measurements = [row]
    
    connection = sqlite3.connect("measurements.db")
    try:
        insert_measurements(connection,[row])
        connection.commit()
    finally:
        connection.close()

    return measurement