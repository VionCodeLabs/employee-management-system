class Employee:

    def __init__(
        self,
        employee_id: str,
        full_name: str,
        gender: str,
        national_ID: str,
        email: str,
        phone: str,
        department_id: str,
        position: str,
        hire_date: str,
        status: str = "ACTIVE"
    ):

        self.employee_id = employee_id
        self.full_name = full_name
        self.gender = gender
        self.national_ID = national_ID
        self.email = email
        self.phone = phone
        self.department_id = department_id
        self.position = position
        self.hire_date = hire_date
        self.status = status

    def show_info(self):

        return (
            f"Employee ID: {self.employee_id}\n"
            f"Full Name: {self.full_name}\n"
            f"Gender: {self.gender}\n"
            f"National ID: {self.national_ID}\n"
            f"Email: {self.email}\n"
            f"Phone: {self.phone}\n"
            f"Department ID: {self.department_id}\n"
            f"Position: {self.position}\n"
            f"Hire Date: {self.hire_date}\n"
            f"Status: {self.status}"
        )
