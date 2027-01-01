import sqlite3

from models.movement import Movement


class MovementRepository:

    def __init__(self, database):
        self.database = database

    # ==========================================
    # CREATE MOVEMENT
    # ==========================================

    def add_movement(self, movement: Movement) -> int:

        cursor = self.database.connection.execute("""
            INSERT INTO employee_movements (
                movement_id,
                employee_id,
                movement_type,
                destination,
                purpose,
                departure_time,
                return_time,
                approval_status,
                authorized_by,
                approved_at,
                recorded_by,
                remarks
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            movement.movement_id,
            movement.employee_id,
            movement.movement_type,
            movement.destination,
            movement.purpose,
            movement.departure_time,
            movement.return_time,
            movement.approval_status,
            movement.authorized_by,
            movement.approved_at,
            movement.recorded_by,
            movement.remarks
        ))

        return cursor.rowcount

    # ==========================================
    # GET MOVEMENT
    # ==========================================

    def get_movement(
        self,
        movement_id: str
    ) -> sqlite3.Row | None:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM employee_movements
            WHERE movement_id = ?
        """, (movement_id,))

        return cursor.fetchone()

    # ==========================================
    # GET ALL MOVEMENTS
    # ==========================================

    def get_all_movements(self) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM employee_movements
            ORDER BY departure_time DESC, id DESC
        """)

        return cursor.fetchall()

    # ==========================================
    # GET EMPLOYEE MOVEMENTS
    # ==========================================

    def get_employee_movements(
        self,
        employee_id: str
    ) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM employee_movements
            WHERE employee_id = ?
            ORDER BY departure_time DESC, id DESC
        """, (employee_id,))

        return cursor.fetchall()

    # ==========================================
    # GET MOVEMENTS BY TYPE
    # ==========================================

    def get_movements_by_type(
        self,
        movement_type: str
    ) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM employee_movements
            WHERE movement_type = ?
            ORDER BY departure_time DESC
        """, (movement_type,))

        return cursor.fetchall()

    # ==========================================
    # GET MOVEMENTS BY APPROVAL STATUS
    # ==========================================

    def get_movements_by_approval(
        self,
        approval_status: str
    ) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM employee_movements
            WHERE approval_status = ?
            ORDER BY created_at DESC, id DESC
        """, (approval_status,))

        return cursor.fetchall()

    # ==========================================
    # UPDATE APPROVAL STATUS
    # ==========================================

    def update_approval(
        self,
        movement_id: str,
        approval_status: str,
        authorized_by: str,
        approved_at: str
    ) -> int:

        cursor = self.database.connection.execute("""
            UPDATE employee_movements
            SET
                approval_status = ?,
                authorized_by = ?,
                approved_at = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE movement_id = ?
        """, (
            approval_status,
            authorized_by,
            approved_at,
            movement_id
        ))

        return cursor.rowcount

    # ==========================================
    # RECORD EMPLOYEE RETURN
    # ==========================================

    def record_return(
        self,
        movement_id: str,
        return_time: str
    ) -> int:

        cursor = self.database.connection.execute("""
            UPDATE employee_movements
            SET
                return_time = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE movement_id = ?
              AND return_time IS NULL
        """, (
            return_time,
            movement_id
        ))

        return cursor.rowcount

    # ==========================================
    # GET MOVEMENTS WITHOUT RETURN
    # ==========================================

    def get_open_movements(self) -> list[sqlite3.Row]:

        cursor = self.database.connection.execute("""
            SELECT *
            FROM employee_movements
            WHERE return_time IS NULL
            ORDER BY departure_time ASC
        """)

        return cursor.fetchall()