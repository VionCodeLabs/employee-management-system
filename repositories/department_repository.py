import sqlite3
from models.department import Department


class DepartmentRepository:

    def __init__(
        self,
        database
    ):

        self.database = database

    # ==========================================
    # CREATE DEPARTMENT
    # ==========================================

    def add_department(
        self,
        department: Department
    ) -> int:

        cursor = self.database.connection.execute("""
            INSERT INTO departments (
                department_id,
                name,
                email,
                phone,
                location,
                description
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            department.department_id,
            department.name,
            department.email,
            department.phone,
            department.location,
            department.description
        ))

        return cursor.rowcount

    # ==========================================
    # GET ONE DEPARTMENT
    # ==========================================

    def get_department(
        self,
        department_id: str
    ) -> sqlite3.Row | None:

        cursor = self.database.connection.execute("""
            SELECT
                department_id,
                name,
                email,
                phone,
                location,
                description
            FROM departments
            WHERE department_id = ?
        """, (department_id,))

        return cursor.fetchone()

    # ==========================================
    # GET ALL DEPARTMENTS
    # ==========================================

    def get_all_departments(self) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT
                department_id,
                name,
                email,
                phone,
                location,
                description
            FROM departments
            ORDER BY name ASC
        """)

        return cursor.fetchall()

    # ==========================================
    # UPDATE DEPARTMENT
    # ==========================================

    def update_department(
        self,
        department_id: str,
        department: Department
    ) -> int:

        cursor = self.database.connection.execute("""
            UPDATE departments
            SET
                name = ?,
                email = ?,
                phone = ?,
                location = ?,
                description = ?
            WHERE department_id = ?
        """, (
            department.name,
            department.email,
            department.phone,
            department.location,
            department.description,
            department_id
        ))

        return cursor.rowcount

    # ==========================================
    # DELETE DEPARTMENT
    # ==========================================

    def delete_department(
        self,
        department_id: str
    ) -> int:

        cursor = self.database.connection.execute("""
            DELETE FROM departments
            WHERE department_id = ?
        """, (department_id,))

        return cursor.rowcount