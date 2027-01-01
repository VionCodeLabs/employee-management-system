"""Development-only demo data for Employee Management System.

Run from project root: python -m database.seed_data
Never point this script at a production database.
"""
from datetime import date, datetime, timedelta
from pathlib import Path

from database.connection import Database
from database.schema import Schema

DEMO_DB = Path(__file__).resolve().parent.parent / "employee_demo.db"

DEPARTMENTS = [
    ("DEMO-DEP-IT", "Demo IT", "demo-it@example.test", "0700000101", "Floor 1", "Sample department"),
    ("DEMO-DEP-HR", "Demo HR", "demo-hr@example.test", "0700000102", "Floor 2", "Sample department"),
    ("DEMO-DEP-FIN", "Demo Finance", "demo-fin@example.test", "0700000103", "Floor 3", "Sample department"),
]

EMPLOYEES = [
    ("DEMO-EMP-001", "Amani Demo", "Male", "DEMO-NID-001", "amani@example.test", "0710000001", "DEMO-DEP-IT", "Developer", "2026-01-10", "ACTIVE"),
    ("DEMO-EMP-002", "Neema Demo", "Female", "DEMO-NID-002", "neema@example.test", "0710000002", "DEMO-DEP-IT", "Analyst", "2026-02-11", "ACTIVE"),
    ("DEMO-EMP-003", "Baraka Demo", "Male", "DEMO-NID-003", "baraka@example.test", "0710000003", "DEMO-DEP-HR", "HR Officer", "2026-03-12", "INACTIVE"),
    ("DEMO-EMP-004", "Zawadi Demo", "Female", "DEMO-NID-004", "zawadi@example.test", "0710000004", "DEMO-DEP-FIN", "Accountant", "2026-04-13", "ACTIVE"),
    ("DEMO-EMP-005", "Juma Demo", "Male", "DEMO-NID-005", "juma@example.test", "0710000005", "DEMO-DEP-FIN", "Finance Officer", "2026-05-14", "TERMINATED"),
]


def insert_missing(connection, table, id_column, columns, rows):
    """Insert only demo IDs not already present; never overwrite existing rows."""
    column_sql = ", ".join(columns)
    placeholders = ", ".join("?" for _ in columns)
    for row in rows:
        found = connection.execute(
            f"SELECT 1 FROM {table} WHERE {id_column} = ?", (row[0],)
        ).fetchone()
        if found is None:
            connection.execute(
                f"INSERT INTO {table} ({column_sql}) VALUES ({placeholders})", row
            )


def seed():
    with Database(str(DEMO_DB)) as database:
        Schema(database).create_tables()
        connection = database.connection
        today = date.today()
        today_text = today.isoformat()
        stamp = lambda hour: datetime.combine(today, datetime.min.time()).replace(hour=hour).astimezone().isoformat(timespec="seconds")

        attendance = [
            (f"DEMO-ATT-{today:%Y%m%d}-001", "DEMO-EMP-001", today_text, "08:00", "17:00", "PRESENT", "Demo"),
            (f"DEMO-ATT-{today:%Y%m%d}-002", "DEMO-EMP-002", today_text, "09:15", "17:00", "LATE", "Demo"),
            (f"DEMO-ATT-{today:%Y%m%d}-003", "DEMO-EMP-003", today_text, None, None, "ABSENT", "Demo"),
            (f"DEMO-ATT-{today:%Y%m%d}-004", "DEMO-EMP-004", today_text, "08:05", "17:00", "PRESENT", "Demo"),
            (f"DEMO-ATT-{today:%Y%m%d}-005", "DEMO-EMP-005", today_text, None, None, "ON LEAVE", "Demo"),
        ]
        movements = [
            ("DEMO-MOV-001", "DEMO-EMP-001", "OFFICIAL_DUTY", "Client Office", "Demo visit", stamp(9), None, "APPROVED", "DEMO-EMP-004", stamp(8), "DEMO-EMP-002", "Demo"),
            ("DEMO-MOV-002", "DEMO-EMP-002", "BREAK", "Cafeteria", "Demo break", stamp(12), stamp(13), "APPROVED", "DEMO-EMP-004", stamp(11), "DEMO-EMP-001", "Demo"),
            ("DEMO-MOV-003", "DEMO-EMP-003", "PERSONAL_PERMISSION", "Bank", "Demo errand", stamp(10), None, "PENDING", None, None, "DEMO-EMP-004", "Demo"),
            ("DEMO-MOV-004", "DEMO-EMP-004", "OTHER", "Office", "Demo request", stamp(11), None, "REJECTED", "DEMO-EMP-001", stamp(10), "DEMO-EMP-002", "Demo"),
        ]
        salaries = [
            ("DEMO-SAL-001", "DEMO-EMP-001", 900000.0, 100000.0, 0.0, "2026-01-01"),
            ("DEMO-SAL-002", "DEMO-EMP-002", 800000.0, 50000.0, 20000.0, "2026-02-01"),
            ("DEMO-SAL-003", "DEMO-EMP-003", 700000.0, 0.0, 0.0, "2026-03-01"),
            ("DEMO-SAL-004", "DEMO-EMP-004", 1000000.0, 120000.0, 0.0, "2026-04-01"),
        ]
        with database.transaction():
            insert_missing(connection, "departments", "department_id",
                           ("department_id", "name", "email", "phone", "location", "description"), DEPARTMENTS)
            insert_missing(connection, "employees", "employee_id",
                           ("employee_id", "full_name", "gender", "national_ID", "email", "phone", "department_id", "position", "hire_date", "status"), EMPLOYEES)
            insert_missing(connection, "attendances", "attendance_id",
                           ("attendance_id", "employee_id", "attendance_date", "check_in", "check_out", "status", "remarks"), attendance)
            insert_missing(connection, "employee_movements", "movement_id",
                           ("movement_id", "employee_id", "movement_type", "destination", "purpose", "departure_time", "return_time", "approval_status", "authorized_by", "approved_at", "recorded_by", "remarks"), movements)
            insert_missing(connection, "salaries", "salary_id",
                           ("salary_id", "employee_id", "basic_salary", "allowances", "bonus", "effective_date"), salaries)
        print(f"Demo data ready: {DEMO_DB}")
        for table in ("departments", "employees", "attendances", "employee_movements", "salaries"):
            count = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count}")


if __name__ == "__main__":
    seed()
