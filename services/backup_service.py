from services.permission_service import PermissionService
from services.session_context import get_actor
"""SQLite database backup/restore for a single-user desktop application."""
import sqlite3
from pathlib import Path
from datetime import datetime


REQUIRED_TABLES = {'departments', 'employees', 'attendances', 'employee_movements', 'salaries'}


class BackupService:
    def __init__(self, database):
        self.database = database

    def database_info(self):
        row = self.database.connection.execute('PRAGMA database_list').fetchone()
        path = str(row[2])
        if not path:
            raise ValueError('In-memory databases cannot be backed up to a persistent location here.')
        tables = self.database.connection.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        ).fetchone()[0]
        return {'path': path, 'size': Path(path).stat().st_size, 'tables': tables}

    def backup(self, destination):
        PermissionService.require(get_actor(), "settings.database.backup")
        info = self.database_info()
        destination = Path(destination).expanduser().resolve()
        if destination.suffix.lower() not in ('.sqlite3', '.db'):
            raise ValueError('Backup filename must end with .db or .sqlite3.')
        if destination == Path(info['path']).resolve():
            raise ValueError('Backup destination cannot be the active database.')
        if destination.exists():
            raise ValueError('Backup destination already exists. Choose another filename.')
        destination.parent.mkdir(parents=True, exist_ok=True)
        try:
            with sqlite3.connect(str(destination)) as target:
                self.database.connection.backup(target)
            self.validate_backup(destination)
        except Exception:
            destination.unlink(missing_ok=True)
            raise
        return str(destination)

    def validate_backup(self, source):
        source = Path(source).expanduser().resolve()
        if not source.is_file() or source.stat().st_size == 0:
            raise ValueError('Backup file is missing or empty.')
        uri = source.as_uri() + '?mode=ro'
        with sqlite3.connect(uri, uri=True) as connection:
            result = connection.execute('PRAGMA integrity_check').fetchone()[0]
            if result != 'ok':
                raise ValueError(f'Backup integrity check failed: {result}')
            tables = {row[0] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )}
            if not REQUIRED_TABLES.issubset(tables):
                raise ValueError('This is not a compatible Employee Management System backup.')
        return True

    def restore(self, source):
        """Requires no other application instance or active database operation."""
        PermissionService.require(get_actor(), "settings.database.restore")
        source = Path(source).expanduser().resolve()
        info = self.database_info()
        if source == Path(info['path']).resolve():
            raise ValueError('Cannot restore from the active database file.')
        self.validate_backup(source)
        safety = source.parent / ('pre_restore_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.sqlite3')
        self.backup(safety)
        try:
            with sqlite3.connect(source.as_uri() + '?mode=ro', uri=True) as backup_connection:
                backup_connection.backup(self.database.connection)
            result = self.database.connection.execute('PRAGMA integrity_check').fetchone()[0]
            if result != 'ok':
                raise RuntimeError(f'Restored database failed integrity check: {result}')
        except Exception as exc:
            raise RuntimeError(f'Restore failed. Safety backup saved at: {safety}. Details: {exc}') from exc
        return str(safety)
