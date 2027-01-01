class Movement:

    def __init__(
        self,
        movement_id: str,
        employee_id: str,
        movement_type: str,
        destination: str,
        purpose: str,
        departure_time: str,
        recorded_by: str,
        approval_status: str = "PENDING",
        return_time: str | None = None,
        authorized_by: str | None = None,
        approved_at: str | None = None,
        created_at: str | None = None,
        updated_at: str | None = None,
        remarks: str | None = None
    ):

        self.movement_id = movement_id
        self.employee_id = employee_id
        self.movement_type = movement_type
        self.destination = destination
        self.purpose = purpose
        self.departure_time = departure_time
        self.return_time = return_time
        self.approval_status = approval_status
        self.authorized_by = authorized_by
        self.approved_at = approved_at
        self.recorded_by = recorded_by
        self.created_at = created_at
        self.updated_at = updated_at
        self.remarks = remarks

    def show_info(self):

        return (
            f"Movement ID: {self.movement_id}\n"
            f"Employee ID: {self.employee_id}\n"
            f"Movement Type: {self.movement_type}\n"
            f"Destination: {self.destination}\n"
            f"Purpose: {self.purpose}\n"
            f"Departure Time: {self.departure_time}\n"
            f"Return Time: {self.return_time or 'Not returned'}\n"
            f"Approval Status: {self.approval_status}\n"
            f"Authorized By: {self.authorized_by or 'Pending'}\n"
            f"Approved At: {self.approved_at or 'N/A'}\n"
            f"Recorded By: {self.recorded_by}\n"
            f"Created At: {self.created_at or 'Not recorded'}\n"
            f"Updated At: {self.updated_at or 'N/A'}\n"
            f"Remarks: {self.remarks or 'N/A'}"
        )