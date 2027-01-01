"""Local authentication. Authorization of individual modules is a separate phase."""
import hashlib
import hmac
import os
import re
import sqlite3
from datetime import datetime, timedelta, timezone


class AuthService:
    def __init__(self, database, repository):
        self.database = database
        self.repository = repository

    def needs_admin_setup(self):
        return self.repository.count_users() == 0

    @staticmethod
    def _hash(password):
        salt = os.urandom(16)
        rounds = 600_000
        digest = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, rounds)
        return f'pbkdf2_sha256${rounds}${salt.hex()}${digest.hex()}'

    @staticmethod
    def _verify(password, encoded):
        try:
            algorithm, iterations, salt, expected = encoded.split('$')
            if algorithm != 'pbkdf2_sha256':
                return False
            calculated = hashlib.pbkdf2_hmac(
                'sha256', password.encode('utf-8'), bytes.fromhex(salt), int(iterations)
            )
            return hmac.compare_digest(calculated, bytes.fromhex(expected))
        except (ValueError, TypeError):
            return False

    @staticmethod
    def _validate_password(password):
        if len(password) < 12 or len(password) > 128:
            raise ValueError('Password must contain 12 to 128 characters.')
        if not any(c.isalpha() for c in password) or not any(c.isdigit() for c in password):
            raise ValueError('Password must include letters and numbers.')

    def create_first_admin(self, username, password, confirmation):
        username = username.strip()
        if not re.fullmatch(r'[A-Za-z0-9_.-]{3,40}', username):
            raise ValueError('Username must be 3-40 letters, digits, dots, underscores or hyphens.')
        self._validate_password(password)
        if password != confirmation:
            raise ValueError('Passwords do not match.')
        try:
            with self.database.transaction():
                if not self.needs_admin_setup():
                    raise ValueError('Administrator setup is already complete.')
                self.repository.create_user(username, self._hash(password), 'ADMIN')
        except sqlite3.IntegrityError as exc:
            raise ValueError('Username already exists.') from exc

    def login(self, username, password):
        user = self.repository.get_user(username.strip())
        error = ValueError('Invalid credentials or account unavailable.')
        if user is None or not user['is_active']:
            raise error
        now = datetime.now(timezone.utc)
        if user['locked_until']:
            until = datetime.fromisoformat(user['locked_until'])
            if now < until:
                raise ValueError('Account temporarily locked. Try again later.')
        if not self._verify(password, user['password_hash']):
            count = user['failed_attempts'] + 1
            locked = (now + timedelta(minutes=15)).isoformat() if count >= 5 else None
            with self.database.transaction():
                self.repository.update_attempts(user['id'], 0 if locked else count, locked)
            raise error
        with self.database.transaction():
            self.repository.update_attempts(user['id'], 0, None)
        return {'id': user['id'], 'username': user['username'], 'role': user['role']}
