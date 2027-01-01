import sqlite3
from models.salary import Salary


class SalaryRepository:

    def __init__(
        self,
        database
    ):

        self.database = database

    # ==========================================
    # ADD SALARY RECORD
    # ==========================================

    def add_salary(self, salary: Salary) -> int:

        cursor = self.database.connection.execute("""
            INSERT INTO salaries (
                salary_id,
                employee_id,
                basic_salary,
                allowances,
                bonus,
                effective_date
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            salary.salary_id,
            salary.employee_id,
            salary.basic_salary,
            salary.allowances,
            salary.bonus,
            salary.effective_date
        ))

        return cursor.rowcount

    # ==========================================
    # GET SALARY RECORD
    # ==========================================

    def get_salary(
        self,
        salary_id: str
    ) -> sqlite3.Row | None:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM salaries
            WHERE salary_id = ?
        """, (salary_id,))

        return cursor.fetchone()

    # ==========================================
    # GET ALL SALARY RECORDS
    # ==========================================

    def get_all_salaries(self) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM salaries
            ORDER BY effective_date DESC, id DESC
        """)

        return cursor.fetchall()

    # ==========================================
    # GET EMPLOYEE SALARY HISTORY
    # ==========================================

    def get_salary_history(
        self,
        employee_id: str
    ) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM salaries
            WHERE employee_id = ?
            ORDER BY effective_date DESC, id DESC
        """, (employee_id,))

        return cursor.fetchall()

    # ==========================================
    # GET CURRENT SALARY
    # ==========================================

    def get_current_salary(
        self,
        employee_id: str,
        as_of_date: str
    ) -> sqlite3.Row | None:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM salaries
            WHERE employee_id = ?
              AND effective_date <= ?
            ORDER BY effective_date DESC, id DESC
            LIMIT 1
        """, (
            employee_id,
            as_of_date
        ))

        return cursor.fetchone()

    # ==========================================
    # GET FUTURE SALARY RECORDS
    # ==========================================

    def get_future_salaries(
        self,
        employee_id: str,
        as_of_date: str
    ) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM salaries
            WHERE employee_id = ?
              AND effective_date > ?
            ORDER BY effective_date ASC
        """, (
            employee_id,
            as_of_date
        ))

        return cursor.fetchall()

    # ==========================================
    # GET SALARY RECORDS BY DATE RANGE
    # ==========================================

    def get_salaries_by_date_range(
        self,
        start_date: str,
        end_date: str
    ) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM salaries
            WHERE effective_date >= ?
              AND effective_date <= ?
            ORDER BY effective_date ASC
        """, (
            start_date,
            end_date
        ))

        return cursor.fetchall()