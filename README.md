# Engineering Test Data Platform

A Python-based backend for engineering measurement ingestion, validation, storage and automated pass/fail evaluation.

## Overview

Engineering testing often involves collecting measurements from devices, checking readings against acceptable limits, and analysing the results.

The **Engineering Test Data Platform** provides a backend system to manage this process through a REST API. It accepts engineering measurements, validates incoming data, stores readings in a SQLite database, and evaluates them against configurable measurement limits.

The current implementation is a backend MVP built with Python and FastAPI. Hardware integration and a data visualisation dashboard are planned extensions.

## Features

- **Measurement ingestion:** Submit engineering measurements through REST API endpoints.
- **Data validation:** Validate incoming data using Pydantic schemas.
- **Persistent storage:** Store measurements in a SQLite database.
- **Automated evaluation:** Classify readings as `PASS`, `FAIL` or `UNASSESSED` based on configured limits.
- **Configurable limits:** Create and update acceptable ranges for different measurement parameters and units.
- **Measurement retrieval:** Filter stored readings by device, parameter and evaluation status.
- **Statistical analysis:** Generate summary statistics, including averages, minimums, maximums and pass/fail counts.
- **API testing:** Test application behaviour using pytest and FastAPI's TestClient.

## System Architecture

```mermaid
flowchart TD
    A[Measurement Client] --> B[FastAPI REST API]
    B --> C[Pydantic Data Validation]
    C --> D[Measurement Evaluation]
    D --> E[SQLite Database]
    E --> F[Measurement Retrieval]
    E --> G[Statistics API]
```

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API development |
| Pydantic | Input validation and data schemas |
| SQLite | Measurement and limit storage |
| SQL | Database queries |
| Pytest | Automated testing |

## Project Structure

```text
engineering-test-data-platform/
│
├── app/
│   ├── main.py          # API endpoints and application logic
│   ├── database.py      # SQLite database operations
│   └── schemas.py       # Data validation schemas
│
├── tests/
│   └── test_api.py      # API tests
│
├── measurements.db     # Local SQLite database (generated)
├── requirements.txt    # Project dependencies
├── .gitignore
└── README.md
```

## API Endpoints

The API provides the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check application health |
| POST | `/measurements` | Submit a measurement |
| GET | `/measurements` | Retrieve and filter measurements |
| POST | `/limits` | Create or update measurement limits |
| GET | `/limits` | Retrieve configured limits |
| GET | `/statistics` | Retrieve measurement statistics |

Interactive API documentation is available through Swagger UI at `/docs` when the application is running.

## Example Usage

### 1. Submit a measurement

**POST `/measurements`**

Request:

```json
{
  "device_id": "ESP32-001",
  "parameter": "temperature",
  "value": 28.5,
  "unit": "C"
}
```

Example response:

```json
{
  "message": "Measurement saved successfully",
  "id": 1,
  "status": "UNASSESSED",
  "data": {
    "device_id": "ESP32-001",
    "parameter": "temperature",
    "value": 28.5,
    "unit": "C"
  }
}
```

### 2. Configure measurement limits

**POST `/limits`**

Request:

```json
{
  "parameter": "temperature",
  "unit": "C",
  "min_value": 20,
  "max_value": 30
}
```

The platform uses these limits to evaluate subsequent readings for the matching parameter and unit.

### 3. Evaluate measurements

A reading is classified according to its configured limits:

| Condition | Status |
|---|---|
| Within acceptable range | `PASS` |
| Outside acceptable range | `FAIL` |
| No limits configured | `UNASSESSED` |

### 4. Retrieve measurements

**GET `/measurements`**

Optional query parameters:

- `device_id` — filter by device
- `parameter` — filter by measurement parameter
- `status` — filter by evaluation status
- `limit` — maximum number of results
- `offset` — number of results to skip

Example:

```text
/measurements?device_id=ESP32-001&status=PASS
```

### 5. Retrieve statistics

**GET `/statistics`**

Returns aggregated measurement statistics grouped by parameter and unit, including:

- Total readings
- Average value
- Minimum and maximum values
- Number of passing readings
- Number of failing readings
- Number of unassessed readings

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Git

### 1. Clone the repository

```bash
git clone https://github.com/09mokshaa-hub/engineering-test-data-platform.git
cd engineering-test-data-platform
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it:

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Open the interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## Running Tests

Run the automated test suite using:

```bash
python -m pytest -v
```

The test suite covers API health checks, measurement submission, input validation, measurement evaluation, filtering and statistics.

## Planned Extensions

- Integration with ESP32-based sensor hardware.
- Automated sensor data ingestion.
- Real-time measurement monitoring.
- Data visualisation dashboard.
- Expanded analytics and reporting.
- Continuous integration using GitHub Actions.

## Project Status

**Backend MVP implemented.**

The current version supports measurement submission, validation, SQLite persistence, configurable acceptance limits, automated measurement classification, filtered retrieval and statistical summaries.

ESP32 hardware integration and dashboard development are planned next steps.
