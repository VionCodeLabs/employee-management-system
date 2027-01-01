class Attendance:

    def __init__(
        self,
        attendance_id: str,
        employee_id: str,
        attendance_date: str,
        status: str = "PRESENT",
        check_in: str | None = None,
        check_out: str | None = None,
        remarks: str | None = None,
        created_at: str | None = None
    ):

        self.attendance_id = attendance_id
        self.employee_id = employee_id
        self.attendance_date = attendance_date
        self.check_in = check_in
        self.check_out = check_out
        self.status = status
        self.remarks = remarks
        self.created_at = created_at

    def show_info(self):

        return (
            f"Attendance ID: {self.attendance_id}\n"
            f"Employee ID: {self.employee_id}\n"
            f"Attendance Date: {self.attendance_date}\n"
            f"Check IN: {self.check_in or 'N/A'}\n"
            f"Check OUT: {self.check_out or 'N/A'}\n"
            f"Status: {self.status}\n"
            f"Remarks: {self.remarks or 'N/A'}\n"
            f"Created At: {self.created_at or 'Not recorded'}"
        )