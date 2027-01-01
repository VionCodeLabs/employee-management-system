from datetime import date

from reports.employee_reports import EmployeeReports
from reports.attendance_reports import AttendanceReports
from reports.movement_reports import MovementReports


class DashboardController:

    def __init__(self, database):

        self.database = database

        self.employee_reports = EmployeeReports(database)
        self.attendance_reports = AttendanceReports(database)
        self.movement_reports = MovementReports(database)

    def get_dashboard_statistics(self) -> dict:

        today = date.today().isoformat()

        employee_summary = (
            self.employee_reports.dashboard_summary()
        )

        attendance_summary = (
            self.attendance_reports.daily_attendance_summary(today)
        )

        pending_summary = (
            self.movement_reports.pending_approvals_summary()
        )

        open_summary = (
            self.movement_reports.open_movements_summary()
        )

        cursor = self.database.connection.execute("""
            SELECT COUNT(*) AS total
            FROM departments
        """)

        total_departments = cursor.fetchone()["total"]

        return {
            "Total Employees": employee_summary["total_employees"],
            "Active Employees": employee_summary["active_employees"],
            "Inactive Employees": employee_summary["inactive_employees"],
            "Total Departments": total_departments,
            "Present Today": attendance_summary["present"],
            "Absent Today": attendance_summary["absent"],
            "Pending Approvals": pending_summary["total_pending"],
            "Employees Outside": open_summary["employees_outside"]
        }