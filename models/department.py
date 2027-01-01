class Department:

    def __init__(
        self,
        department_id: str,
        name: str,
        email: str,
        phone: str,
        location: str,
        description: str | None = None
    ):

        self.department_id = department_id
        self.name = name
        self.email = email
        self.phone = phone
        self.location = location
        self.description = description

    def show_info(self):

        return (
            f"Department ID: {self.department_id}\n"
            f"Name: {self.name}\n"
            f"Email: {self.email}\n"
            f"Phone: {self.phone}\n"
            f"Location: {self.location}\n"
            f"Description: {self.description or 'N/A'}"
        )