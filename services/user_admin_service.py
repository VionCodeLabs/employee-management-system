"""Admin-only user management; independent of employee records."""
import sqlite3
import re
from services.auth_service import AuthService

ROLES = ('ADMIN', 'HR_MANAGER', 'ACCOUNTANT', 'VIEWER')


class UserAdminService:
    def __init__(self, database):
        self.db = database

    @staticmethod
    def require_admin(actor):
        if not actor or actor.get('role') != 'ADMIN':
            raise PermissionError('Administrator access required.')

    def list_users(self, actor):
        self.require_admin(actor)
        return [dict(row) for row in self.db.connection.execute('''
            SELECT id, username, role, is_active, created_at FROM app_users ORDER BY username
        ''')]

    def create_user(self, actor, username, password, role):
        self.require_admin(actor)
        username = username.strip()
        if not re.fullmatch(r'[A-Za-z0-9_.-]{3,40}', username):
            raise ValueError('Username must be 3-40 letters, digits, dots, underscores or hyphens.')
        if role not in ROLES:
            raise ValueError('Invalid role.')
        AuthService._validate_password(password)
        try:
            with self.db.transaction():
                self.db.connection.execute(
                    'INSERT INTO app_users(username,password_hash,role) VALUES(?,?,?)',
                    (username, AuthService._hash(password), role)
                )
        except sqlite3.IntegrityError as exc:
            raise ValueError('Username already exists.') from exc

    def set_active(self, actor, user_id, active):
        self.require_admin(actor)
        if int(user_id) == actor['id'] and not active:
            raise ValueError('You cannot deactivate your own account.')
        with self.db.transaction():
            row = self.db.connection.execute(
                'SELECT role,is_active FROM app_users WHERE id=?', (user_id,)
            ).fetchone()
            if row is None:
                raise ValueError('User not found.')
            if not active and row['role'] == 'ADMIN' and row['is_active']:
                count = self.db.connection.execute(
                    "SELECT COUNT(*) FROM app_users WHERE role='ADMIN' AND is_active=1"
                ).fetchone()[0]
                if count <= 1:
                    raise ValueError('Cannot deactivate the last active administrator.')
            self.db.connection.execute(
                'UPDATE app_users SET is_active=? WHERE id=?', (int(bool(active)), user_id)
            )

    def reset_password(self, actor, user_id, new_password):
        self.require_admin(actor)
        AuthService._validate_password(new_password)
        with self.db.transaction():
            cursor = self.db.connection.execute(
                'UPDATE app_users SET password_hash=?,failed_attempts=0,locked_until=NULL WHERE id=?',
                (AuthService._hash(new_password), user_id)
            )
            if cursor.rowcount != 1:
                raise ValueError('User not found.')
