from services.permission_service import PermissionService
from services.session_context import get_actor
import sqlite3
import uuid
import re

from datetime import date
from models.employee import Employee


class EmployeeService:

    VALID_STATUSES = (
        "ACTIVE",
        "INACTIVE",
        "TERMINATED"
    )

    def __init__(
        self,
        database,
        employee_repository,
        department_repository
    ):
        self.database = database
        self.employee_repository = employee_repository
        self.department_repository = department_repository

    # INTERNAL METHODS

    def _generate_employee_id(self) -> str:
        return f"EMP-{uuid.uuid4().hex[:12].upper()}"

    def _validate_text(self, value, field_name: str):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Valid {field_name} required.")

    def _validate_email(self, email: str):
        self._validate_text(email, "email")

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise ValueError("Invalid email address.")

    def _validate_phone(self, phone: str):
        self._validate_text(phone, "phone")

        if not re.fullmatch(r"\+?[0-9]{9,15}", phone):
            raise ValueError("Invalid phone number.")

    def _validate_date(self, value: str):
        self._validate_text(value, "hire date")

        try:
            return date.fromisoformat(value)
        except ValueError as e:
            raise ValueError(
                "Hire date must use YYYY-MM-DD."
            ) from e

    def _validate_employee(self, employee: Employee):
        self._validate_text(employee.full_name, "full name")
        self._validate_text(employee.national_ID, "national ID")
        self._validate_text(employee.position, "position")
        self._validate_text(employee.department_id, "department ID")

        if employee.gender not in ("Male", "Female"):
            raise ValueError("Invalid gender value.")

        self._validate_email(employee.email)
        self._validate_phone(employee.phone)
        self._validate_date(employee.hire_date)

        if employee.status not in self.VALID_STATUSES:
            raise ValueError("Invalid employee status.")

    def _check_department(self, department_id: str):
        department = self.department_repository.get_department(
            department_id
        )

        if department is None:
            raise ValueError("Department not found.")

        return department

    # PUBLIC METHODS

    def register_employee(self, employee: Employee) -> str:
        PermissionService.require(get_actor(), "employees.manage")
        self._validate_employee(employee)

        employee.employee_id = self._generate_employee_id()

        try:
            with self.database.transaction():

                self._check_department(employee.department_id)

                self.employee_repository.add_employee(employee)

        except sqlite3.IntegrityError as e:
            raise ValueError(
                f"Unable to register employee: {e}"
            ) from e

        return employee.employee_id

    def get_employee(self, employee_id: str):
        PermissionService.require(get_actor(), "employees.view")
        self._validate_text(employee_id, "employee ID")

        return self.employee_repository.get_employee(
            employee_id
        )

    def get_all_employees(self):
        PermissionService.require(get_actor(), "employees.view")
        return self.employee_repository.get_all_employees()

    def update_employee(
        self,
        employee_id: str,
        employee: Employee
    ) -> int:

        PermissionService.require(get_actor(), "employees.manage")
        self._validate_text(employee_id, "employee ID")
        self._validate_employee(employee)

        try:
            with self.database.transaction():

                self._check_department(employee.department_id)

                rows = self.employee_repository.update_employee(
                    employee_id,
                    employee
                )

                if rows == 0:
                    raise ValueError("Employee not found.")

        except sqlite3.IntegrityError as e:
            raise ValueError(
                f"Unable to update employee: {e}"
            ) from e

        return rows

    def change_status(
        self,
        employee_id: str,
        status: str
    ) -> int:

        PermissionService.require(get_actor(), "employees.manage")
        self._validate_text(employee_id, "employee ID")

        if status not in self.VALID_STATUSES:
            raise ValueError("Invalid employee status.")

        with self.database.transaction():

            rows = self.employee_repository.update_status(
                employee_id,
                status
            )

            if rows == 0:
                raise ValueError("Employee not found.")

        return rows

    def deactivate_employee(self, employee_id: str) -> int:
        PermissionService.require(get_actor(), "employees.manage")
        return self.change_status(employee_id, "INACTIVE")

    def search_employees(self, keyword: str):
        PermissionService.require(get_actor(), "employees.view")
        self._validate_text(keyword, "search keyword")

        return self.employee_repository.search_employees(keyword)

    def get_employees_by_department(self, department_id: str):
        PermissionService.require(get_actor(), "employees.view")
        self._validate_text(department_id, "department ID")

        return self.employee_repository.get_employees_by_department(
            department_id
        )