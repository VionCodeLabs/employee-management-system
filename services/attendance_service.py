from services.permission_service import PermissionService
from services.session_context import get_actor
import sqlite3
import uuid

from datetime import date, time
from models.attendance import Attendance


class AttendanceService:

    VALID_STATUSES = (
        "PRESENT",
        "ABSENT",
        "PERMISSION",
        "LATE",
        "HALF-DAY",
        "ON LEAVE"
    )

    def __init__(
        self,
        database,
        attendance_repository,
        employee_repository
    ):
        self.database = database
        self.attendance_repository = attendance_repository
        self.employee_repository = employee_repository

    # INTERNAL METHODS

    def _generate_attendance_id(self) -> str:
        return f"ATT-{uuid.uuid4().hex[:12].upper()}"

    def _validate_text(self, value, field_name: str):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Valid {field_name} required.")

    def _validate_date(self, value: str):
        self._validate_text(value, "attendance date")

        try:
            return date.fromisoformat(value)
        except ValueError as e:
            raise ValueError(
                "Attendance date must use YYYY-MM-DD."
            ) from e

    def _validate_time(self, value, field_name: str):
        if value is None:
            return None

        self._validate_text(value, field_name)

        try:
            return time.fromisoformat(value)
        except ValueError as e:
            raise ValueError(
                f"{field_name} must use a valid time format."
            ) from e

    def _validate_attendance(self, attendance: Attendance):
        self._validate_text(attendance.employee_id, "employee ID")
        self._validate_date(attendance.attendance_date)

        if attendance.status not in self.VALID_STATUSES:
            raise ValueError("Invalid attendance status.")

        check_in = self._validate_time(
            attendance.check_in,
            "check-in"
        )

        check_out = self._validate_time(
            attendance.check_out,
            "check-out"
        )

        if check_in and check_out and check_out < check_in:
            raise ValueError(
                "Check-out cannot be earlier than check-in."
            )

        if (
            attendance.remarks is not None
            and not isinstance(attendance.remarks, str)
        ):
            raise ValueError("Remarks must be text.")

    def _check_employee(self, employee_id: str):
        employee = self.employee_repository.get_employee(
            employee_id
        )

        if employee is None:
            raise ValueError("Employee not found.")

        return employee

    # PUBLIC METHODS

    def record_attendance(self, attendance: Attendance) -> str:
        PermissionService.require(get_actor(), "attendance.manage")
        self._validate_attendance(attendance)

        attendance.attendance_id = self._generate_attendance_id()

        try:
            with self.database.transaction():

                self._check_employee(attendance.employee_id)

                existing = (
                    self.attendance_repository
                    .get_employee_daily_attendance(
                        attendance.employee_id,
                        attendance.attendance_date
                    )
                )

                if existing is not None:
                    raise ValueError(
                        "Attendance already exists for this date."
                    )

                self.attendance_repository.add_attendance(attendance)

        except sqlite3.IntegrityError as e:
            raise ValueError(
                f"Unable to record attendance: {e}"
            ) from e

        return attendance.attendance_id

    def get_attendance(self, attendance_id: str):
        PermissionService.require(get_actor(), "attendance.view")
        self._validate_text(attendance_id, "attendance ID")

        return self.attendance_repository.get_attendance(
            attendance_id
        )

    def get_all_attendances(self):
        PermissionService.require(get_actor(), "attendance.view")
        return self.attendance_repository.get_all_attendances()

    def get_employee_attendance(self, employee_id: str):
        PermissionService.require(get_actor(), "attendance.view")
        self._validate_text(employee_id, "employee ID")

        return self.attendance_repository.get_employee_attendance(
            employee_id
        )

    def get_attendance_by_date(self, attendance_date: str):
        PermissionService.require(get_actor(), "attendance.view")
        self._validate_date(attendance_date)

        return self.attendance_repository.get_attendance_by_date(
            attendance_date
        )

    def update_attendance(
        self,
        attendance_id: str,
        attendance: Attendance
    ) -> int:

        PermissionService.require(get_actor(), "attendance.manage")
        self._validate_text(attendance_id, "attendance ID")
        self._validate_attendance(attendance)

        with self.database.transaction():

            existing = self.attendance_repository.get_attendance(
                attendance_id
            )

            if existing is None:
                raise ValueError("Attendance not found.")

            if attendance.employee_id != existing["employee_id"]:
                raise ValueError(
                    "Cannot change attendance employee."
                )

            if attendance.attendance_date != existing["attendance_date"]:
                raise ValueError(
                    "Cannot change attendance date through this method."
                )

            rows = self.attendance_repository.update_attendance(
                attendance_id,
                attendance
            )

        return rows

    def get_attendance_by_status(self, status: str):
        PermissionService.require(get_actor(), "attendance.view")
        if status not in self.VALID_STATUSES:
            raise ValueError("Invalid attendance status.")

        return self.attendance_repository.get_attendance_by_status(
            status
        )