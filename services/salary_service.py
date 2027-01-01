"""Salary operations with service-level role authorization."""
import math
import sqlite3
import uuid
from datetime import date

from models.salary import Salary
from services.permission_service import PermissionService
from services.session_context import get_actor


class SalaryService:
    def __init__(self, database, salary_repository, employee_repository):
        self.database = database
        self.salary_repository = salary_repository
        self.employee_repository = employee_repository

    @staticmethod
    def _generate_salary_id() -> str:
        return f"SAL-{uuid.uuid4().hex[:12].upper()}"

    @staticmethod
    def _validate_text(value, field_name: str):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Valid {field_name} required.")

    @staticmethod
    def _validate_amount(amount, field_name: str, allow_zero: bool = False):
        if not isinstance(amount, (int, float)) or isinstance(amount, bool):
            raise ValueError(f"{field_name} must be numeric.")
        if not math.isfinite(amount):
            raise ValueError(f"{field_name} must be finite.")
        if allow_zero and amount < 0:
            raise ValueError(f"{field_name} cannot be negative.")
        if not allow_zero and amount <= 0:
            raise ValueError(f"{field_name} must be greater than zero.")

    def _validate_date(self, value: str):
        self._validate_text(value, "effective date")
        try:
            return date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError("Effective date must use YYYY-MM-DD.") from exc

    def _validate_salary(self, salary: Salary):
        self._validate_text(salary.employee_id, "employee ID")
        self._validate_amount(salary.basic_salary, "basic salary")
        self._validate_amount(salary.allowances, "allowances", allow_zero=True)
        self._validate_amount(salary.bonus, "bonus", allow_zero=True)
        self._validate_date(salary.effective_date)

    def _check_employee(self, employee_id: str):
        employee = self.employee_repository.get_employee(employee_id)
        if employee is None:
            raise ValueError("Employee not found.")
        return employee

    def register_salary(self, salary: Salary) -> str:
        PermissionService.require(get_actor(), "salaries.manage")
        self._validate_salary(salary)
        salary.salary_id = self._generate_salary_id()
        try:
            with self.database.transaction():
                self._check_employee(salary.employee_id)
                self.salary_repository.add_salary(salary)
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"Unable to register salary: {exc}") from exc
        return salary.salary_id

    def get_salary(self, salary_id: str):
        PermissionService.require(get_actor(), "salaries.view")
        self._validate_text(salary_id, "salary ID")
        return self.salary_repository.get_salary(salary_id)

    def get_all_salaries(self):
        PermissionService.require(get_actor(), "salaries.view")
        return self.salary_repository.get_all_salaries()

    def get_salary_history(self, employee_id: str):
        PermissionService.require(get_actor(), "salaries.view")
        self._validate_text(employee_id, "employee ID")
        return self.salary_repository.get_salary_history(employee_id)

    def get_current_salary(self, employee_id: str, as_of_date: str | None = None):
        PermissionService.require(get_actor(), "salaries.view")
        self._validate_text(employee_id, "employee ID")
        if as_of_date is None:
            as_of_date = date.today().isoformat()
        else:
            self._validate_date(as_of_date)
        return self.salary_repository.get_current_salary(employee_id, as_of_date)

    def get_future_salaries(self, employee_id: str, as_of_date: str | None = None):
        PermissionService.require(get_actor(), "salaries.view")
        self._validate_text(employee_id, "employee ID")
        if as_of_date is None:
            as_of_date = date.today().isoformat()
        else:
            self._validate_date(as_of_date)
        return self.salary_repository.get_future_salaries(employee_id, as_of_date)

    def get_salaries_by_date_range(self, start_date: str, end_date: str):
        PermissionService.require(get_actor(), "salaries.view")
        start = self._validate_date(start_date)
        end = self._validate_date(end_date)
        if end < start:
            raise ValueError("End date cannot be earlier than start date.")
        return self.salary_repository.get_salaries_by_date_range(start_date, end_date)
