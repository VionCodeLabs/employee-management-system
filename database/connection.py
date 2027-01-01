import sqlite3
from pathlib import Path
from contextlib import contextmanager


class Database:

    def __init__(self, database_name: str):

        self.database_name = str(database_name)
        self.connection = None
        self.cursor = None

        try:
            # Create parent directory if needed
            if self.database_name != ":memory:":
                database_path = Path(self.database_name)
                database_path.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

            # Establish database connection
            self.connection = sqlite3.connect(
                self.database_name,
                timeout=10
            )

            # Enable dictionary-like row access
            self.connection.row_factory = sqlite3.Row

            # Enable foreign key enforcement
            self.connection.execute(
                "PRAGMA foreign_keys = ON"
            )

            # Verify foreign keys are enabled
            foreign_keys = self.connection.execute(
                "PRAGMA foreign_keys"
            ).fetchone()[0]

            if foreign_keys != 1:
                raise RuntimeError(
                    "Failed to enable foreign key constraints."
                )

            # Initialize cursor
            self.cursor = self.connection.cursor()

        except (sqlite3.Error, OSError, RuntimeError):

            if self.connection is not None:
                self.connection.close()

            self.connection = None
            self.cursor = None

            raise

    # ==========================================
    # TRANSACTION MANAGEMENT
    # ==========================================

    def commit(self):

        self.connection.commit()

    def rollback(self):

        self.connection.rollback()

    @contextmanager
    def transaction(self):

        try:
            yield self.connection

            self.connection.commit()

        except Exception:
            self.connection.rollback()
            raise

    # ==========================================
    # CONNECTION MANAGEMENT
    # ==========================================

    def close(self):

        if self.connection is not None:

            self.connection.close()

            self.connection = None
            self.cursor = None

    # ==========================================
    # CONTEXT MANAGER
    # ==========================================

    def __enter__(self):

        return self

    def __exit__(self, exc_type, exc_value, traceback):

        try:
            if exc_type is not None:
                self.rollback()

        finally:
            self.close()

        return False