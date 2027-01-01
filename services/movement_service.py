from services.permission_service import PermissionService
from services.session_context import get_actor
import sqlite3
import uuid

from datetime import datetime
from models.movement import Movement


class MovementService:

    VALID_TYPES = (
        "OFFICIAL_DUTY",
        "PERSONAL_PERMISSION",
        "BREAK",
        "OTHER"
    )

    def __init__(
        self,
        database,
        movement_repository,
        employee_repository
    ):
        self.database = database
        self.movement_repository = movement_repository
        self.employee_repository = employee_repository

    # INTERNAL METHODS

    def _generate_movement_id(self) -> str:
        return f"MOV-{uuid.uuid4().hex[:12].upper()}"

    def _validate_text(self, value, field_name: str):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Valid {field_name} required.")

    def _validate_datetime(self, value: str, field_name: str):
        self._validate_text(value, field_name)

        try:
            parsed = datetime.fromisoformat(value)
        except ValueError as e:
            raise ValueError(
                f"Invalid {field_name} date-time."
            ) from e

        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError(
                f"{field_name} must include timezone information."
            )

        return parsed

    def _check_employee(self, employee_id: str):
        employee = self.employee_repository.get_employee(
            employee_id
        )

        if employee is None:
            raise ValueError("Employee not found.")

        return employee

    def _validate_movement(self, movement: Movement):
        self._validate_text(movement.employee_id, "employee ID")
        self._validate_text(movement.recorded_by, "recorded by")
        self._validate_text(movement.destination, "destination")
        self._validate_text(movement.purpose, "purpose")

        if movement.movement_type not in self.VALID_TYPES:
            raise ValueError("Invalid movement type.")

        departure = self._validate_datetime(
            movement.departure_time,
            "departure time"
        )

        if movement.return_time is not None:
            returned = self._validate_datetime(
                movement.return_time,
                "return time"
            )

            if returned < departure:
                raise ValueError(
                    "Return cannot be before departure."
                )

        if movement.approval_status != "PENDING":
            raise ValueError(
                "New movement must have PENDING status."
            )

    # PUBLIC METHODS

    def record_movement(self, movement: Movement) -> str:
        PermissionService.require(get_actor(), "movements.manage")
        self._validate_movement(movement)

        movement.movement_id = self._generate_movement_id()

        try:
            with self.database.transaction():

                self._check_employee(movement.employee_id)
                self._check_employee(movement.recorded_by)

                self.movement_repository.add_movement(movement)

        except sqlite3.IntegrityError as e:
            raise ValueError(
                f"Unable to record movement: {e}"
            ) from e

        return movement.movement_id

    def get_movement(self, movement_id: str):
        PermissionService.require(get_actor(), "movements.view")
        self._validate_text(movement_id, "movement ID")

        return self.movement_repository.get_movement(
            movement_id
        )

    def get_all_movements(self):
        PermissionService.require(get_actor(), "movements.view")
        return self.movement_repository.get_all_movements()

    def get_employee_movements(self, employee_id: str):
        PermissionService.require(get_actor(), "movements.view")
        self._validate_text(employee_id, "employee ID")

        return self.movement_repository.get_employee_movements(
            employee_id
        )

    def get_open_movements(self):
        PermissionService.require(get_actor(), "movements.view")
        return self.movement_repository.get_open_movements()

    def decide_movement(
        self,
        movement_id: str,
        approval_status: str,
        authorized_by: str,
        approved_at: str
    ) -> int:

        PermissionService.require(get_actor(), "movements.manage")
        self._validate_text(movement_id, "movement ID")
        self._validate_text(authorized_by, "authorizer")

        if approval_status not in ("APPROVED", "REJECTED"):
            raise ValueError("Invalid approval decision.")

        self._validate_datetime(approved_at, "approval time")

        with self.database.transaction():

            movement = self.movement_repository.get_movement(
                movement_id
            )

            if movement is None:
                raise ValueError("Movement not found.")

            if movement["approval_status"] != "PENDING":
                raise ValueError(
                    "Movement has already been reviewed."
                )

            self._check_employee(authorized_by)

            if authorized_by == movement["employee_id"]:
                raise ValueError(
                    "Employee cannot approve their own movement."
                )

            rows = self.movement_repository.update_approval(
                movement_id,
                approval_status,
                authorized_by,
                approved_at
            )

            if rows == 0:
                raise ValueError("Movement update failed.")

        return rows

    def record_return(
        self,
        movement_id: str,
        return_time: str
    ) -> int:

        PermissionService.require(get_actor(), "movements.manage")
        self._validate_text(movement_id, "movement ID")

        returned = self._validate_datetime(
            return_time,
            "return time"
        )

        with self.database.transaction():

            movement = self.movement_repository.get_movement(
                movement_id
            )

            if movement is None:
                raise ValueError("Movement not found.")

            if movement["return_time"] is not None:
                raise ValueError(
                    "Return already recorded."
                )

            departure = self._validate_datetime(
                movement["departure_time"],
                "departure time"
            )

            if returned < departure:
                raise ValueError(
                    "Return cannot be before departure."
                )

            rows = self.movement_repository.record_return(
                movement_id,
                return_time
            )

            if rows == 0:
                raise ValueError("Return update failed.")

        return rows