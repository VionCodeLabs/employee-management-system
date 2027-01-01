from services.permission_service import PermissionService
from services.session_context import get_actor
class MovementReports:

    def __init__(self, database):
        self.database = database

    # ==========================================
    # TOTAL MOVEMENTS
    # ==========================================

    def total_movements(self) -> int:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT COUNT(*) AS total
            FROM employee_movements
        """)

        return cursor.fetchone()["total"]

    # ==========================================
    # MOVEMENTS BY APPROVAL STATUS
    # ==========================================

    def movements_by_approval_status(self) -> list[dict]:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                approval_status,
                COUNT(*) AS total
            FROM employee_movements
            GROUP BY approval_status
            ORDER BY approval_status ASC
        """)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # MOVEMENTS BY TYPE
    # ==========================================

    def movements_by_type(self) -> list[dict]:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                movement_type,
                COUNT(*) AS total
            FROM employee_movements
            GROUP BY movement_type
            ORDER BY movement_type ASC
        """)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # MONTHLY MOVEMENT TRENDS
    # ==========================================

    def monthly_movement_trends(
        self,
        year: int
    ) -> list[dict]:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                SUBSTR(departure_time, 1, 7) AS month,
                COUNT(*) AS total
            FROM employee_movements
            WHERE SUBSTR(departure_time, 1, 4) = ?
            GROUP BY SUBSTR(departure_time, 1, 7)
            ORDER BY month ASC
        """, (str(year),))

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # DEPARTMENT MOVEMENT STATISTICS
    # ==========================================

    def department_movement_statistics(self) -> list[dict]:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                d.department_id,
                d.name AS department_name,
                COUNT(m.movement_id) AS total_movements

            FROM departments d

            LEFT JOIN employees e
                ON d.department_id = e.department_id

            LEFT JOIN employee_movements m
                ON e.employee_id = m.employee_id

            GROUP BY d.department_id, d.name
            ORDER BY d.name ASC
        """)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # PENDING APPROVALS SUMMARY
    # ==========================================

    def pending_approvals_summary(self) -> dict:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                COUNT(*) AS total_pending,

                COUNT(DISTINCT employee_id)
                    AS employees_affected

            FROM employee_movements
            WHERE approval_status = 'PENDING'
        """)

        row = cursor.fetchone()

        return {
            "total_pending": row["total_pending"],
            "employees_affected": row["employees_affected"]
        }

    # ==========================================
    # OPEN MOVEMENTS SUMMARY
    # ==========================================

    def open_movements_summary(self) -> dict:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                COUNT(*) AS total_open,

                COUNT(DISTINCT employee_id)
                    AS employees_outside

            FROM employee_movements
            WHERE return_time IS NULL
              AND approval_status = 'APPROVED'
        """)

        row = cursor.fetchone()

        return {
            "total_open": row["total_open"],
            "employees_outside": row["employees_outside"]
        }