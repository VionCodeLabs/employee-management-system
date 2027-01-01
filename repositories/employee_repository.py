import sqlite3

from models.employee import Employee


class EmployeeRepository:

    def __init__(
        self,
        database
    ):

        self.database = database

    # ==========================================
    # CREATE EMPLOYEE
    # ==========================================

    def add_employee(self, employee: Employee) -> int:

        cursor = self.database.connection.execute("""
            INSERT INTO employees (
                employee_id,
                full_name,
                gender,
                national_ID,
                email,
                phone,
                department_id,
                position,
                hire_date,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            employee.employee_id,
            employee.full_name,
            employee.gender,
            employee.national_ID,
            employee.email,
            employee.phone,
            employee.department_id,
            employee.position,
            employee.hire_date,
            employee.status
        ))

        return cursor.rowcount

    # ==========================================
    # GET EMPLOYEE
    # ==========================================

    def get_employee(
        self,
        employee_id: str
    ) -> sqlite3.Row | None:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM employees
            WHERE employee_id = ?
        """, (employee_id,))

        return cursor.fetchone()

    # ==========================================
    # GET ALL EMPLOYEES
    # ==========================================

    def get_all_employees(self) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM employees
            ORDER BY full_name ASC
        """)

        return cursor.fetchall()

    # ==========================================
    # UPDATE EMPLOYEE
    # ==========================================

    def update_employee(
        self,
        employee_id: str,
        employee: Employee
    ) -> int:

        cursor = self.database.connection.execute("""
            UPDATE employees
            SET
                full_name = ?,
                gender = ?,
                national_ID = ?,
                email = ?,
                phone = ?,
                department_id = ?,
                position = ?,
                hire_date = ?
            WHERE employee_id = ?
        """, (
            employee.full_name,
            employee.gender,
            employee.national_ID,
            employee.email,
            employee.phone,
            employee.department_id,
            employee.position,
            employee.hire_date,
            employee_id
        ))

        return cursor.rowcount

    # ==========================================
    # UPDATE EMPLOYEE STATUS
    # ==========================================

    def update_status(
        self,
        employee_id: str,
        status: str
    ) -> int:

        cursor = self.database.connection.execute("""
            UPDATE employees
            SET status = ?
            WHERE employee_id = ?
        """, (status, employee_id))

        return cursor.rowcount

    # ==========================================
    # DEACTIVATE EMPLOYEE
    # ==========================================

    def deactivate_employee(self, employee_id: str) -> int:

        return self.update_status(employee_id, "INACTIVE")

    # ==========================================
    # EMPLOYEES BY DEPARTMENT
    # ==========================================

    def get_employees_by_department(
        self,
        department_id: str
    ) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM employees
            WHERE department_id = ?
            ORDER BY full_name ASC
        """, (department_id,))

        return cursor.fetchall()

    # ==========================================
    # SEARCH EMPLOYEES
    # ==========================================

    def search_employees(self, keyword: str) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM employees
            WHERE full_name LIKE ?
               OR employee_id LIKE ?
            ORDER BY full_name ASC
        """, (
            f"%{keyword}%",
            f"%{keyword}%"
        ))

        return cursor.fetchall()