from fastapi import FastAPI, HTTPException, Query

from app.schemas import Measurement, MeasurementLimit
from app.database import (
    init_db,
    save_measurement,
    get_measurements,
    get_limit,
    save_limit,
    get_all_limits,
    get_statistics
)

app = FastAPI(
    title="Engineering Test Data Platform",
    description=(
        "A platform for collecting, validating, "
        "storing and analysing engineering measurements."
    ),
    version="1.0.0"
)

init_db()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/measurements")
def create_measurement(measurement: Measurement):

    measurement_limit = get_limit(
        measurement.parameter,
        measurement.unit
    )

    if measurement_limit is None:
        status = "UNASSESSED"

    elif (
        measurement_limit["min_value"]
        <= measurement.value
        <= measurement_limit["max_value"]
    ):
        status = "PASS"

    else:
        status = "FAIL"

    measurement_id = save_measurement(measurement, status)

    return {
        "message": "Measurement saved successfully",
        "id": measurement_id,
        "status": status,
        "data": measurement
    }


@app.get("/measurements")
def read_measurements(
    device_id: str | None = None,
    parameter: str | None = None,
    status: str | None = None,
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0)
):

    if status and status not in ["PASS", "FAIL", "UNASSESSED"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid status"
        )

    return get_measurements(
        device_id,
        parameter,
        status,
        limit,
        offset
    )


@app.post("/limits")
def create_or_update_limit(measurement_limit: MeasurementLimit):

    if measurement_limit.min_value >= measurement_limit.max_value:
        raise HTTPException(
            status_code=400,
            detail="Minimum value must be less than maximum value"
        )

    save_limit(measurement_limit)

    return {
        "message": "Measurement limit saved successfully",
        "data": measurement_limit
    }


@app.get("/limits")
def read_limits():
    return get_all_limits()


@app.get("/statistics")
def read_statistics():
    return get_statistics()