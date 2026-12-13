import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone
from access_control import has_permission   

DB_PATH = Path(__file__).parent.parent / "data" / "theme_park.db"

def create_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS rides (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                wait INTEGER NOT NULL CHECK (wait >= 0),
                min_age INTEGER NOT NULL CHECK (min_age >= 0),
                status TEXT NOT NULL CHECK (status IN ('Open', 'Closed')),
                category TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS login_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                account TEXT NOT NULL,
                time TEXT NOT NULL,
                outcome TEXT NOT NULL CHECK (outcome IN ('success', 'failure'))
            );
        """)

def save_rides(rides):
    with sqlite3.connect(DB_PATH) as conn:
        for ride in rides:
            conn.execute("""
                INSERT INTO rides
                (id, name, wait, min_age, status, category)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name=excluded.name,
                    wait=excluded.wait,
                    min_age=excluded.min_age,
                    status=excluded.status,
                    category=excluded.category
            """, (
                ride.id,
                ride.name,
                ride.wait,
                ride.min_age,
                ride.status,
                ride.category
            ))
def read_rides(account: str, age: int | None = None, category: str | None = None, max_wait: int | None = None):
    if not has_permission(account, "view_rides"):
        raise PermissionError("User does not have permission to view rides")

    with sqlite3.connect(DB_PATH) as conn:
        query = "SELECT * FROM rides WHERE 1=1"
        params = []
        if age is not None:
            query += " AND min_age <= ?"
            params.append(age)
        if category is not None:
            query += " AND category = ?"
            params.append(category)
        if max_wait is not None:
            query += " AND wait <= ?"
            params.append(max_wait)
        return pd.read_sql_query(query, conn, params=params)
    
def update_ride(account: str, ride_id: int, wait: int | None = None, status: str | None = None):
    if not has_permission(account, "update_ride"):
        raise PermissionError("User does not have permission to update rides")

    with sqlite3.connect(DB_PATH) as conn:
        if wait is not None:
            conn.execute("UPDATE rides SET wait = ? WHERE id = ?", (wait, ride_id))
        if status is not None:
            conn.execute("UPDATE rides SET status = ? WHERE id = ?", (status, ride_id))

def create_ride(account: str, ride_id: int, name: str, wait: int, min_age: int, status: str, category: str):
    if not has_permission(account, "create_ride"):
        raise PermissionError("User does not have permission to create rides")

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO rides (id, name, wait, min_age, status, category)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (ride_id, name, wait, min_age, status, category))

def log_login_event(account: str, occured_at: datetime | None = None, outcome: str = "success"):
    if occured_at is None:
        dt = datetime.now(timezone.utc)
    elif isinstance(occured_at, datetime):
        dt = (
            occured_at.astimezone(timezone.utc)
            if occured_at.tzinfo
            else occured_at.replace(tzinfo=timezone.utc)
        )
    else:
        parsed_dt = datetime.fromisoformat(str(occured_at).strip())
        dt = (
            parsed_dt.astimezone(timezone.utc)
            if parsed_dt.tzinfo
            else parsed_dt.replace(tzinfo=timezone.utc)
        )
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO login_events (account, time,outcome)
            VALUES (?, ?, ?)
        """, (account, dt.isoformat(), outcome))

def read_login_events(account: str):
    if not has_permission(account, "view_security_reports"):
        raise PermissionError("User does not have permission to view login events")

    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query("SELECT * FROM login_events", conn)