from services.permission_service import PermissionService
from services.session_context import get_actor
from datetime import date


class SalaryReports:

    def __init__(self, database):
        self.database = database

    # ==========================================
    # TOTAL SALARY RECORDS
    # ==========================================

    def total_salary_records(self) -> int:

        PermissionService.require(get_actor(), "reports.salary")
        cursor = self.database.connection.execute("""
            SELECT COUNT(*) AS total
            FROM salaries
        """)

        return cursor.fetchone()["total"]

    # ==========================================
    # CURRENT SALARY SUMMARY
    # ==========================================

    def current_salary_summary(
        self,
        as_of_date: str | None = None
    ) -> dict:

        PermissionService.require(get_actor(), "reports.salary")
        if as_of_date is None:
            as_of_date = date.today().isoformat()

        cursor = self.database.connection.execute("""
            WITH current_salaries AS (
                SELECT
                    s.employee_id,
                    s.basic_salary,
                    s.allowances,
                    s.bonus,

                    ROW_NUMBER() OVER (
                        PARTITION BY s.employee_id
                        ORDER BY s.effective_date DESC, s.id DESC
                    ) AS rn

                FROM salaries s
                WHERE s.effective_date <= ?
            )

            SELECT
                COUNT(*) AS employees_with_salary,

                COALESCE(SUM(basic_salary), 0)
                    AS total_basic_salary,

                COALESCE(SUM(allowances), 0)
                    AS total_allowances,

                COALESCE(SUM(bonus), 0)
                    AS total_bonus

            FROM current_salaries
            WHERE rn = 1
        """, (as_of_date,))

        row = cursor.fetchone()

        return {
            "employees_with_salary": row["employees_with_salary"],
            "total_basic_salary": row["total_basic_salary"],
            "total_allowances": row["total_allowances"],
            "total_bonus": row["total_bonus"]
        }

    # ==========================================
    # SALARY DISTRIBUTION BY DEPARTMENT
    # ==========================================

    def salary_distribution_by_department(
        self,
        as_of_date: str | None = None
    ) -> list[dict]:

        PermissionService.require(get_actor(), "reports.salary")
        if as_of_date is None:
            as_of_date = date.today().isoformat()

        cursor = self.database.connection.execute("""
            WITH current_salaries AS (
                SELECT
                    s.employee_id,
                    s.basic_salary,
                    s.allowances,
                    s.bonus,

                    ROW_NUMBER() OVER (
                        PARTITION BY s.employee_id
                        ORDER BY s.effective_date DESC, s.id DESC
                    ) AS rn

                FROM salaries s
                WHERE s.effective_date <= ?
            )

            SELECT
                d.department_id,
                d.name AS department_name,

                COUNT(cs.employee_id) AS employees_with_salary,

                COALESCE(SUM(cs.basic_salary), 0)
                    AS total_basic_salary,

                COALESCE(SUM(cs.allowances), 0)
                    AS total_allowances,

                COALESCE(SUM(cs.bonus), 0)
                    AS total_bonus

            FROM departments d

            LEFT JOIN employees e
                ON d.department_id = e.department_id

            LEFT JOIN current_salaries cs
                ON e.employee_id = cs.employee_id
               AND cs.rn = 1

            GROUP BY d.department_id, d.name
            ORDER BY d.name ASC
        """, (as_of_date,))

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # EMPLOYEE SALARY HISTORY
    # ==========================================

    def employee_salary_history(
        self,
        employee_id: str
    ) -> list[dict]:

        PermissionService.require(get_actor(), "reports.salary")
        cursor = self.database.connection.execute("""
            SELECT
                salary_id,
                employee_id,
                basic_salary,
                allowances,
                bonus,
                effective_date

            FROM salaries
            WHERE employee_id = ?
            ORDER BY effective_date DESC, id DESC
        """, (employee_id,))

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # MONTHLY SALARY TRENDS
    # ==========================================

    def monthly_salary_trends(
        self,
        year: int
    ) -> list[dict]:

        PermissionService.require(get_actor(), "reports.salary")
        cursor = self.database.connection.execute("""
            SELECT
                SUBSTR(effective_date, 1, 7) AS month,

                COUNT(*) AS total_records,

                COALESCE(SUM(basic_salary), 0)
                    AS total_basic_salary,

                COALESCE(SUM(allowances), 0)
                    AS total_allowances,

                COALESCE(SUM(bonus), 0)
                    AS total_bonus

            FROM salaries
            WHERE SUBSTR(effective_date, 1, 4) = ?
            GROUP BY SUBSTR(effective_date, 1, 7)
            ORDER BY month ASC
        """, (str(year),))

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # FUTURE SALARY CHANGES
    # ==========================================

    def future_salary_changes(
        self,
        as_of_date: str | None = None
    ) -> list[dict]:

        PermissionService.require(get_actor(), "reports.salary")
        if as_of_date is None:
            as_of_date = date.today().isoformat()

        cursor = self.database.connection.execute("""
            SELECT
                s.salary_id,
                s.employee_id,
                e.full_name,
                s.basic_salary,
                s.allowances,
                s.bonus,
                s.effective_date

            FROM salaries s

            JOIN employees e
                ON s.employee_id = e.employee_id

            WHERE s.effective_date > ?
            ORDER BY s.effective_date ASC
        """, (as_of_date,))

        return [
            dict(row)
            for row in cursor.fetchall()
        ]