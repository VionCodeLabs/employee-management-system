class Salary:

    def __init__(
        self,
        salary_id: str,
        employee_id: str,
        basic_salary: float,
        effective_date: str,
        allowances: float = 0.0,
        bonus: float = 0.0,
        created_at: str | None = None
    ):

        self.salary_id = salary_id
        self.employee_id = employee_id
        self.basic_salary = basic_salary
        self.allowances = allowances
        self.bonus = bonus
        self.effective_date = effective_date
        self.created_at = created_at

    def show_info(self):

        return (
            f"Salary ID: {self.salary_id}\n"
            f"Employee ID: {self.employee_id}\n"
            f"Basic Salary: {self.basic_salary:,.2f}\n"
            f"Allowances: {self.allowances:,.2f}\n"
            f"Bonus: {self.bonus:,.2f}\n"
            f"Effective Date: {self.effective_date}\n"
            f"Created At: {self.created_at or 'Not recorded'}"
        )