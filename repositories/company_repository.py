class CompanyRepository:
    def __init__(self, database):
        self.database = database
        self.database.connection.execute('''
            CREATE TABLE IF NOT EXISTS company_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                company_name TEXT NOT NULL,
                registration_number TEXT NOT NULL DEFAULT '',
                email TEXT NOT NULL DEFAULT '',
                phone TEXT NOT NULL DEFAULT '',
                address TEXT NOT NULL DEFAULT '',
                website TEXT NOT NULL DEFAULT '',
                logo_path TEXT NOT NULL DEFAULT '',
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.database.commit()

    def get_company(self):
        row = self.database.connection.execute(
            'SELECT * FROM company_settings WHERE id = 1'
        ).fetchone()
        return dict(row) if row else None

    def save_company(self, data):
        self.database.connection.execute('''
            INSERT INTO company_settings (
                id, company_name, registration_number, email, phone,
                address, website, logo_path
            ) VALUES (1, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                company_name = excluded.company_name,
                registration_number = excluded.registration_number,
                email = excluded.email,
                phone = excluded.phone,
                address = excluded.address,
                website = excluded.website,
                logo_path = excluded.logo_path,
                updated_at = CURRENT_TIMESTAMP
        ''', tuple(data[key] for key in (
            'company_name', 'registration_number', 'email', 'phone',
            'address', 'website', 'logo_path'
        )))
