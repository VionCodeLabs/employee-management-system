from services.permission_service import PermissionService
from services.session_context import get_actor
import sqlite3
import uuid
import re

from models.department import Department


class DepartmentService:

    def __init__(self, database, department_repository):
        self.database = database
        self.department_repository = department_repository

    # INTERNAL METHODS

    def _generate_department_id(self) -> str:
        return f"DEP-{uuid.uuid4().hex[:12].upper()}"

    def _validate_text(self, value, field_name: str):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Valid {field_name} required.")

    def _validate_email(self, email: str):
        self._validate_text(email, "email")

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise ValueError("Invalid email format.")

    def _validate_phone(self, phone: str):
        self._validate_text(phone, "phone")

        if not re.fullmatch(r"\+?[0-9]{9,15}", phone):
            raise ValueError("Invalid phone number.")

    def _validate_department(self, department: Department):
        self._validate_text(department.name, "department name")
        self._validate_email(department.email)
        self._validate_phone(department.phone)
        self._validate_text(department.location, "location")

        if (
            department.description is not None
            and not isinstance(department.description, str)
        ):
            raise ValueError("Description must be text.")

    # PUBLIC METHODS

    def register_department(self, department: Department) -> str:
        PermissionService.require(get_actor(), "departments.manage")
        self._validate_department(department)

        department.department_id = self._generate_department_id()

        try:
            with self.database.transaction():
                self.department_repository.add_department(department)

        except sqlite3.IntegrityError as e:
            raise ValueError(
                f"Unable to register department: {e}"
            ) from e

        return department.department_id

    def get_department(self, department_id: str):
        PermissionService.require(get_actor(), "departments.view")
        self._validate_text(department_id, "department ID")

        return self.department_repository.get_department(
            department_id
        )

    def get_all_departments(self):
        PermissionService.require(get_actor(), "departments.view")
        return self.department_repository.get_all_departments()

    def update_department(
        self,
        department_id: str,
        department: Department
    ) -> int:

        PermissionService.require(get_actor(), "departments.manage")
        self._validate_text(department_id, "department ID")
        self._validate_department(department)

        try:
            with self.database.transaction():

                rows = self.department_repository.update_department(
                    department_id,
                    department
                )

                if rows == 0:
                    raise ValueError("Department not found.")

        except sqlite3.IntegrityError as e:
            raise ValueError(
                f"Unable to update department: {e}"
            ) from e

        return rows

    def delete_department(self, department_id: str) -> int:
        PermissionService.require(get_actor(), "departments.manage")
        self._validate_text(department_id, "department ID")

        try:
            with self.database.transaction():

                rows = self.department_repository.delete_department(
                    department_id
                )

                if rows == 0:
                    raise ValueError("Department not found.")

        except sqlite3.IntegrityError as e:
            raise ValueError(
                "Cannot delete department with dependent records."
            ) from e

        return rows