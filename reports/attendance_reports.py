from services.permission_service import PermissionService
from services.session_context import get_actor
class AttendanceReports:

    def __init__(self, database):
        self.database = database

    # ==========================================
    # DAILY ATTENDANCE SUMMARY
    # ==========================================

    def daily_attendance_summary(
        self,
        attendance_date: str
    ) -> dict:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                COUNT(*) AS total_records,

                SUM(
                    CASE WHEN status = 'PRESENT'
                    THEN 1 ELSE 0 END
                ) AS present,

                SUM(
                    CASE WHEN status = 'ABSENT'
                    THEN 1 ELSE 0 END
                ) AS absent,

                SUM(
                    CASE WHEN status = 'LATE'
                    THEN 1 ELSE 0 END
                ) AS late,

                SUM(
                    CASE WHEN status = 'PERMISSION'
                    THEN 1 ELSE 0 END
                ) AS permission,

                SUM(
                    CASE WHEN status = 'ON LEAVE'
                    THEN 1 ELSE 0 END
                ) AS on_leave,

                SUM(
                    CASE WHEN status = 'HALF-DAY'
                    THEN 1 ELSE 0 END
                ) AS half_day

            FROM attendances
            WHERE attendance_date = ?
        """, (attendance_date,))

        row = cursor.fetchone()

        return {
            "date": attendance_date,
            "total_records": row["total_records"],
            "present": row["present"] or 0,
            "absent": row["absent"] or 0,
            "late": row["late"] or 0,
            "permission": row["permission"] or 0,
            "on_leave": row["on_leave"] or 0,
            "half_day": row["half_day"] or 0
        }

    # ==========================================
    # ATTENDANCE BY STATUS
    # ==========================================

    def attendance_by_status(
        self,
        start_date: str,
        end_date: str
    ) -> list[dict]:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
        SELECT
            status,
            COUNT(*) AS total
        FROM attendances
        WHERE attendance_date BETWEEN ? AND ?
        GROUP BY status
        ORDER BY status ASC
        """, (start_date, end_date))

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # MONTHLY ATTENDANCE TRENDS
    # ==========================================

    def monthly_attendance_trends(
        self,
        year: int
    ) -> list[dict]:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                SUBSTR(attendance_date, 1, 7) AS month,
                status,
                COUNT(*) AS total
            FROM attendances
            WHERE SUBSTR(attendance_date, 1, 4) = ?
            GROUP BY
                SUBSTR(attendance_date, 1, 7),
                status
            ORDER BY month ASC, status ASC
        """, (str(year),))

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # EMPLOYEE ATTENDANCE HISTORY
    # ==========================================

    def employee_attendance_history(
        self,
        employee_id: str,
        start_date: str,
        end_date: str
    ) -> list[dict]:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                attendance_date,
                status,
                check_in,
                check_out,
                remarks
            FROM attendances
            WHERE employee_id = ?
              AND attendance_date BETWEEN ? AND ?
            ORDER BY attendance_date DESC
        """, (
            employee_id,
            start_date,
            end_date
        ))

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # DEPARTMENT ATTENDANCE STATISTICS
    # ==========================================

    def department_attendance_statistics(
        self,
        start_date: str,
        end_date: str
    ) -> list[dict]:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                d.department_id,
                d.name AS department_name,

                COUNT(a.attendance_id) AS total_records,

                SUM(
                    CASE WHEN a.status = 'PRESENT'
                    THEN 1 ELSE 0 END
                ) AS present,

                SUM(
                    CASE WHEN a.status = 'ABSENT'
                    THEN 1 ELSE 0 END
                ) AS absent,

                SUM(
                    CASE WHEN a.status = 'LATE'
                    THEN 1 ELSE 0 END
                ) AS late

            FROM departments d

            LEFT JOIN employees e
                ON d.department_id = e.department_id

            LEFT JOIN attendances a
                ON e.employee_id = a.employee_id
               AND a.attendance_date BETWEEN ? AND ?

            GROUP BY d.department_id, d.name
            ORDER BY d.name ASC
        """, (start_date, end_date))

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================
    # ATTENDANCE RATE
    # ==========================================

    def attendance_rate(
        self,
        start_date: str,
        end_date: str
    ) -> dict:

        PermissionService.require(get_actor(), "reports.hr")
        cursor = self.database.connection.execute("""
            SELECT
                COUNT(*) AS total_records,

                SUM(
                    CASE
                        WHEN status IN ('PRESENT', 'LATE')
                        THEN 1
                        ELSE 0
                    END
                ) AS attended

            FROM attendances
            WHERE attendance_date BETWEEN ? AND ?
        """, (start_date, end_date))

        row = cursor.fetchone()

        total = row["total_records"]
        attended = row["attended"] or 0

        rate = (
            round((attended / total) * 100, 2)
            if total > 0
            else 0.0
        )

        return {
            "total_records": total,
            "attended": attended,
            "attendance_rate": rate
        }