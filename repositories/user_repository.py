"""Storage for local application users (not employee records)."""
class UserRepository:
    def __init__(self, database):
        self.db = database
        self.db.connection.execute('''
            CREATE TABLE IF NOT EXISTS app_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('ADMIN','HR_MANAGER','ACCOUNTANT','VIEWER')),
                is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1)),
                failed_attempts INTEGER NOT NULL DEFAULT 0,
                locked_until TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.db.commit()

    def count_users(self):
        return self.db.connection.execute('SELECT COUNT(*) FROM app_users').fetchone()[0]

    def get_user(self, username):
        return self.db.connection.execute(
            'SELECT * FROM app_users WHERE username = ? COLLATE NOCASE', (username,)
        ).fetchone()

    def create_user(self, username, password_hash, role):
        self.db.connection.execute(
            'INSERT INTO app_users(username,password_hash,role) VALUES(?,?,?)',
            (username, password_hash, role)
        )

    def update_attempts(self, user_id, count, locked_until):
        self.db.connection.execute(
            'UPDATE app_users SET failed_attempts=?,locked_until=? WHERE id=?',
            (count, locked_until, user_id)
        )
