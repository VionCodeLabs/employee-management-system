from services.permission_service import PermissionService
from services.session_context import get_actor
class EmployeeReports:

    def __init__(self, database):
        self.database = database

    # ==========================================
    # TOTAL EMPLOYEES
    # ==========================================

    def total_employees(self) -> int:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT COUNT(*) AS total
            FROM employees
        """)

        return cursor.fetchone()["total"]

    # ==========================================
    # EMPLOYEES BY STATUS
    # ==========================================

    def employees_by_status(self) -> list[dict]:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                status,
                COUNT(*) AS total
            FROM employees
            GROUP BY status
            ORDER BY status ASC
        """)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # EMPLOYEES BY DEPARTMENT
    # ==========================================

    def employees_by_department(self) -> list[dict]:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                d.department_id,
                d.name AS department_name,
                COUNT(e.employee_id) AS total_employees
            FROM departments d
            LEFT JOIN employees e
                ON d.department_id = e.department_id
            GROUP BY d.department_id, d.name
            ORDER BY d.name ASC
        """)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # EMPLOYEES BY GENDER
    # ==========================================

    def employees_by_gender(self) -> list[dict]:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                gender,
                COUNT(*) AS total
            FROM employees
            GROUP BY gender
            ORDER BY gender ASC
        """)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # EMPLOYEES HIRED BY MONTH
    # ==========================================

    def employees_hired_by_month(self) -> list[dict]:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                SUBSTR(hire_date, 1, 7) AS month,
                COUNT(*) AS total
            FROM employees
            GROUP BY SUBSTR(hire_date, 1, 7)
            ORDER BY month ASC
        """)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # DASHBOARD SUMMARY
    # ==========================================

    def dashboard_summary(self) -> dict:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                COUNT(*) AS total_employees,

                SUM(
                    CASE WHEN status = 'ACTIVE'
                    THEN 1 ELSE 0 END
                ) AS active_employees,

                SUM(
                    CASE WHEN status = 'INACTIVE'
                    THEN 1 ELSE 0 END
                ) AS inactive_employees,

                SUM(
                    CASE WHEN status = 'TERMINATED'
                    THEN 1 ELSE 0 END
                ) AS terminated_employees

            FROM employees
        """)

        row = cursor.fetchone()

        return {
            "total_employees": row["total_employees"],
            "active_employees": row["active_employees"] or 0,
            "inactive_employees": row["inactive_employees"] or 0,
            "terminated_employees": row["terminated_employees"] or 0
        }