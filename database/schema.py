class Schema:

    def __init__(self, database):
        self.database = database

    def create_tables(self):

        connection = self.database.connection

        try:
            # Start an explicit transaction
            connection.execute("BEGIN")

            # ==========================================
            # 1. DEPARTMENTS TABLE
            # ==========================================

            connection.execute("""
                CREATE TABLE IF NOT EXISTS departments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    department_id TEXT UNIQUE NOT NULL,
                    name TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    phone TEXT UNIQUE NOT NULL,
                    location TEXT NOT NULL,
                    description TEXT
                )
            """)

            # ==========================================
            # 2. EMPLOYEES TABLE
            # ==========================================

            connection.execute("""
                CREATE TABLE IF NOT EXISTS employees (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    employee_id TEXT UNIQUE NOT NULL,
                    full_name TEXT NOT NULL,
                    gender TEXT NOT NULL
                        CHECK(gender IN ('Male', 'Female')),

                    national_ID TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    phone TEXT UNIQUE NOT NULL,
                    department_id TEXT NOT NULL,
                    position TEXT NOT NULL,
                    hire_date TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'ACTIVE'
                        CHECK(
                            status IN (
                                'ACTIVE',
                                'INACTIVE',
                                'TERMINATED'
                            )
                        ),

                    FOREIGN KEY (department_id)
                        REFERENCES departments(department_id)
                        ON UPDATE CASCADE
                        ON DELETE RESTRICT
                )
            """)

            # ==========================================
            # 3. ATTENDANCES TABLE
            # ==========================================

            connection.execute("""
                CREATE TABLE IF NOT EXISTS attendances (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    attendance_id TEXT UNIQUE NOT NULL,
                    employee_id TEXT NOT NULL,
                    attendance_date TEXT NOT NULL,
                    check_in TEXT,
                    check_out TEXT,
                    status TEXT NOT NULL DEFAULT 'PRESENT'
                        CHECK(
                            status IN (
                                'PRESENT',
                                'ABSENT',
                                'PERMISSION',
                                'LATE',
                                'HALF-DAY',
                                'ON LEAVE'
                            )
                        ),

                    remarks TEXT,
                    created_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP,

                    UNIQUE(employee_id, attendance_date),

                    FOREIGN KEY (employee_id)
                        REFERENCES employees(employee_id)
                        ON UPDATE CASCADE
                        ON DELETE RESTRICT

                )
            """)

            # ==========================================
            # 4. EMPLOYEE MOVEMENTS TABLE
            # ==========================================

            connection.execute("""
                CREATE TABLE IF NOT EXISTS employee_movements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    movement_id TEXT UNIQUE NOT NULL,
                    employee_id TEXT NOT NULL,
                    movement_type TEXT NOT NULL
                        CHECK(
                            movement_type IN (
                                'OFFICIAL_DUTY',
                                'PERSONAL_PERMISSION',
                                'BREAK',
                                'OTHER'
                            )
                        ),

                    destination TEXT NOT NULL,
                    purpose TEXT NOT NULL,
                    departure_time TEXT NOT NULL,
                    return_time TEXT,
                    approval_status TEXT NOT NULL
                        DEFAULT 'PENDING'
                        CHECK(
                            approval_status IN (
                                'PENDING',
                                'APPROVED',
                                'REJECTED'
                            )
                        ),

                    authorized_by TEXT,
                    approved_at TEXT,
                    recorded_by TEXT NOT NULL,
                    created_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP,

                    updated_at TEXT,
                    remarks TEXT,

                    FOREIGN KEY (employee_id)
                        REFERENCES employees(employee_id)
                        ON UPDATE CASCADE
                        ON DELETE RESTRICT,

                    FOREIGN KEY (authorized_by)
                        REFERENCES employees(employee_id)
                        ON UPDATE CASCADE
                        ON DELETE RESTRICT,

                    FOREIGN KEY (recorded_by)
                        REFERENCES employees(employee_id)
                        ON UPDATE CASCADE
                        ON DELETE RESTRICT

                )
            """)

            # ==========================================
            # 5. SALARIES TABLE
            # ==========================================

            connection.execute("""
                CREATE TABLE IF NOT EXISTS salaries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    salary_id TEXT UNIQUE NOT NULL,
                    employee_id TEXT NOT NULL,
                    basic_salary REAL NOT NULL
                        CHECK(basic_salary > 0),

                    allowances REAL NOT NULL DEFAULT 0
                        CHECK(allowances >= 0),

                    bonus REAL NOT NULL DEFAULT 0
                        CHECK(bonus >= 0),

                    effective_date TEXT NOT NULL,
                    created_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP,

                    UNIQUE(employee_id, effective_date),

                    FOREIGN KEY (employee_id)
                        REFERENCES employees(employee_id)
                        ON UPDATE CASCADE
                        ON DELETE RESTRICT

                )
            """)

            # ==========================================
            # INDEXES
            # ==========================================

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                    idx_employees_department
                ON employees(department_id)
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                    idx_attendances_date
                ON attendances(attendance_date)
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                    idx_movements_employee
                ON employee_movements(employee_id)
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                    idx_movements_departure
                ON employee_movements(departure_time)
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                    idx_salaries_employee
                ON salaries(employee_id)
            """)

            # ==========================================
            # COMMIT
            # ==========================================

            self.database.commit()

            print(
                "Employee Management System "
                "database schema created successfully."
            )

        except Exception:
            self.database.rollback()
            raise