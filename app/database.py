import sqlite3
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(__file__).resolve().parent.parent / "measurements.db"


@contextmanager
def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db():
    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS measurements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                parameter TEXT NOT NULL,
                value REAL NOT NULL,
                unit TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'UNASSESSED',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Upgrade an older database created by our previous version.
        columns = [
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(measurements)"
            ).fetchall()
        ]

        if "status" not in columns:
            connection.execute("""
                ALTER TABLE measurements
                ADD COLUMN status TEXT NOT NULL DEFAULT 'UNASSESSED'
            """)

        if "created_at" not in columns:
            connection.execute("""
                ALTER TABLE measurements
                ADD COLUMN created_at TIMESTAMP
            """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS measurement_limits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                parameter TEXT NOT NULL,
                unit TEXT NOT NULL,
                min_value REAL NOT NULL,
                max_value REAL NOT NULL,
                UNIQUE(parameter, unit)
            )
        """)


def save_measurement(measurement, status):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO measurements
            (device_id, parameter, value, unit, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                measurement.device_id,
                measurement.parameter,
                measurement.value,
                measurement.unit,
                status
            )
        )

        return cursor.lastrowid


def get_measurements(device_id=None, parameter=None, status=None,
                     limit=100, offset=0):

    query = "SELECT * FROM measurements WHERE 1=1"
    values = []

    if device_id:
        query += " AND device_id = ?"
        values.append(device_id)

    if parameter:
        query += " AND parameter = ?"
        values.append(parameter)

    if status:
        query += " AND status = ?"
        values.append(status)

    query += " ORDER BY id DESC LIMIT ? OFFSET ?"
    values.extend([limit, offset])

    with get_connection() as connection:
        rows = connection.execute(query, values).fetchall()
        return [dict(row) for row in rows]


def get_limit(parameter, unit):
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT * FROM measurement_limits
            WHERE parameter = ? AND unit = ?
            """,
            (parameter, unit)
        ).fetchone()

        return dict(row) if row else None


def save_limit(measurement_limit):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO measurement_limits
            (parameter, unit, min_value, max_value)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(parameter, unit)
            DO UPDATE SET
                min_value = excluded.min_value,
                max_value = excluded.max_value
            """,
            (
                measurement_limit.parameter,
                measurement_limit.unit,
                measurement_limit.min_value,
                measurement_limit.max_value
            )
        )


def get_all_limits():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM measurement_limits ORDER BY parameter"
        ).fetchall()

        return [dict(row) for row in rows]


def get_statistics():
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                parameter,
                unit,
                COUNT(*) AS total_readings,
                ROUND(AVG(value), 2) AS average,
                MIN(value) AS minimum,
                MAX(value) AS maximum,
                SUM(CASE WHEN status = 'PASS' THEN 1 ELSE 0 END)
                    AS passed,
                SUM(CASE WHEN status = 'FAIL' THEN 1 ELSE 0 END)
                    AS failed,
                SUM(CASE WHEN status = 'UNASSESSED' THEN 1 ELSE 0 END)
                    AS unassessed
            FROM measurements
            GROUP BY parameter, unit
            ORDER BY parameter
        """).fetchall()

        return [dict(row) for row in rows]