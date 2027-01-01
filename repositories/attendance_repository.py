import sqlite3
from models.attendance import Attendance


class AttendanceRepository:

    def __init__(
            self,
            database
        ):

        self.database = database

    # ==========================================
    # CREATE ATTENDANCE
    # ==========================================

    def add_attendance(
        self,
        attendance: Attendance
    ) -> int:

        cursor = self.database.connection.execute("""
            INSERT INTO attendances (
                attendance_id,
                employee_id,
                attendance_date,
                check_in,
                check_out,
                status,
                remarks
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            attendance.attendance_id,
            attendance.employee_id,
            attendance.attendance_date,
            attendance.check_in,
            attendance.check_out,
            attendance.status,
            attendance.remarks
        ))

        return cursor.rowcount

    # ==========================================
    # GET ONE ATTENDANCE
    # ==========================================

    def get_attendance(
        self,
        attendance_id: str
    ) -> sqlite3.Row | None:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM attendances
            WHERE attendance_id = ?
        """, (attendance_id,))

        return cursor.fetchone()

    # ==========================================
    # GET ALL ATTENDANCES
    # ==========================================

    def get_all_attendances(self) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM attendances
            ORDER BY attendance_date DESC, id DESC
        """)

        return cursor.fetchall()

    # ==========================================
    # GET EMPLOYEE ATTENDANCE HISTORY
    # ==========================================

    def get_employee_attendance(
        self,
        employee_id: str
    ) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM attendances
            WHERE employee_id = ?
            ORDER BY attendance_date DESC
        """, (employee_id,))

        return cursor.fetchall()

    # ==========================================
    # GET ATTENDANCE BY DATE
    # ==========================================

    def get_attendance_by_date(
        self,
        attendance_date: str
    ) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM attendances
            WHERE attendance_date = ?
            ORDER BY employee_id ASC
        """, (attendance_date,))

        return cursor.fetchall()

    # ==========================================
    # GET EMPLOYEE DAILY ATTENDANCE
    # ==========================================

    def get_employee_daily_attendance(
        self,
        employee_id: str,
        attendance_date: str
    ) -> sqlite3.Row | None:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM attendances
            WHERE employee_id = ?
              AND attendance_date = ?
        """, (
            employee_id,
            attendance_date
        ))

        return cursor.fetchone()

    # ==========================================
    # UPDATE ATTENDANCE
    # ==========================================

    def update_attendance(
        self,
        attendance_id: str,
        attendance: Attendance
    ) -> int:

        cursor = self.database.connection.execute("""
            UPDATE attendances
            SET
                check_in = ?,
                check_out = ?,
                status = ?,
                remarks = ?
            WHERE attendance_id = ?
        """, (
            attendance.check_in,
            attendance.check_out,
            attendance.status,
            attendance.remarks,
            attendance_id
        ))

        return cursor.rowcount

    # ==========================================
    # GET ATTENDANCE BY STATUS
    # ==========================================

    def get_attendance_by_status(
        self,
        status: str
    ) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM attendances
            WHERE status = ?
            ORDER BY attendance_date DESC
        """, (status,))

        return cursor.fetchall()