"""User accounts Settings tab. Only an authenticated ADMIN can use it."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QTableWidget, QTableWidgetItem,
    QMessageBox, QAbstractItemView, QFrame
)
from services.user_admin_service import UserAdminService, ROLES


class UsersSettings(QWidget):
    def __init__(self, database):
        super().__init__()
        self.service = UserAdminService(database)
        self.actor = None
        self.accent, self.dark = '#467B62', False
        root = QVBoxLayout(self)
        root.setContentsMargins(25, 25, 25, 25)
        root.setSpacing(16)
        title = QLabel('User Account Management')
        title.setObjectName('pageTitle')
        root.addWidget(title)
        self.info = QLabel('Administrator access required.')
        root.addWidget(self.info)
        self.form = QFrame()
        self.form.setObjectName('usersCard')
        grid = QGridLayout(self.form)
        grid.setContentsMargins(20, 20, 20, 20)
        grid.setSpacing(12)
        self.username = QLineEdit()
        self.username.setPlaceholderText('Username')
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setPlaceholderText('New password (12+ characters)')
        self.role = QComboBox()
        self.role.addItems(ROLES)
        grid.addWidget(QLabel('Username'), 0, 0)
        grid.addWidget(QLabel('Role'), 0, 1)
        grid.addWidget(self.username, 1, 0)
        grid.addWidget(self.role, 1, 1)
        grid.addWidget(QLabel('Password'), 2, 0)
        grid.addWidget(self.password, 3, 0, 1, 2)
        root.addWidget(self.form)
        actions = QHBoxLayout()
        self.create_button = QPushButton('➕ Create User')
        self.reset_button = QPushButton('🔑 Reset Selected Password')
        self.toggle_button = QPushButton('Activate / Deactivate Selected')
        self.refresh_button = QPushButton('↻ Refresh')
        for button in (self.create_button, self.reset_button, self.toggle_button, self.refresh_button):
            button.setMinimumHeight(42)
            actions.addWidget(button)
        root.addLayout(actions)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(['ID', 'Username', 'Role', 'Status', 'Created At'])
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        root.addWidget(self.table)
        self.create_button.clicked.connect(self.create_user)
        self.reset_button.clicked.connect(self.reset_password)
        self.toggle_button.clicked.connect(self.toggle_active)
        self.refresh_button.clicked.connect(self.refresh)
        self.username.returnPressed.connect(self.password.setFocus)
        self.password.returnPressed.connect(self.create_user)
        self.set_theme(self.accent, self.dark)
        self.set_actor(None)

    def set_actor(self, actor):
        self.actor = actor
        allowed = bool(actor and actor.get('role') == 'ADMIN')
        self.form.setEnabled(allowed)
        self.table.setEnabled(allowed)
        for button in (self.create_button, self.reset_button, self.toggle_button, self.refresh_button):
            button.setEnabled(allowed)
        self.info.setText('Signed in as ADMIN: ' + actor['username'] if allowed else
                          'Administrator access required. Other roles are not enabled yet.')
        if allowed:
            self.refresh()
        else:
            self.table.setRowCount(0)

    def selected_user(self):
        row = self.table.currentRow()
        if row < 0:
            raise ValueError('Select a user from the table first.')
        return int(self.table.item(row, 0).text()), self.table.item(row, 3).text() == 'ACTIVE'

    def refresh(self):
        try:
            rows = self.service.list_users(self.actor)
            self.table.setRowCount(len(rows))
            for r, user in enumerate(rows):
                values = [str(user['id']), user['username'], user['role'],
                          'ACTIVE' if user['is_active'] else 'INACTIVE', user['created_at']]
                for c, value in enumerate(values):
                    self.table.setItem(r, c, QTableWidgetItem(value))
            self.table.resizeColumnsToContents()
        except Exception as exc:
            QMessageBox.warning(self, 'User management', str(exc))

    def create_user(self):
        try:
            self.service.create_user(self.actor, self.username.text(),
                                     self.password.text(), self.role.currentText())
            self.password.clear()
            self.username.clear()
            self.refresh()
            QMessageBox.information(self, 'Success', 'User account created.')
        except Exception as exc:
            self.password.clear()
            QMessageBox.warning(self, 'Create user failed', str(exc))

    def reset_password(self):
        try:
            user_id, _ = self.selected_user()
            if QMessageBox.question(self, 'Confirm Reset', 'Reset password for selected user?') != QMessageBox.StandardButton.Yes:
                return
            self.service.reset_password(self.actor, user_id, self.password.text())
            self.password.clear()
            QMessageBox.information(self, 'Success', 'Password reset successfully.')
        except Exception as exc:
            self.password.clear()
            QMessageBox.warning(self, 'Reset failed', str(exc))

    def toggle_active(self):
        try:
            user_id, active = self.selected_user()
            if QMessageBox.question(self, 'Confirm Status Change', 'Change selected account status?') != QMessageBox.StandardButton.Yes:
                return
            self.service.set_active(self.actor, user_id, not active)
            self.refresh()
        except Exception as exc:
            QMessageBox.warning(self, 'Update failed', str(exc))

    def set_theme(self, accent, dark=False):
        self.accent, self.dark = accent, dark
        bg = '#101827' if dark else '#F8FAFC'
        card = '#1E293B' if dark else '#FFFFFF'
        fg = '#F1F5F9' if dark else '#25334A'
        border = '#526174' if dark else '#DCE3EC'
        self.setStyleSheet(f'QWidget {{background:{bg};color:{fg};}}')
        self.form.setStyleSheet(
            f'QFrame#usersCard {{background:{card};border:1px solid {border};border-radius:12px;}}'
            f'QFrame#usersCard QLabel {{background:transparent;color:{fg};border:none;}}'
        )
        for field in (self.username, self.password, self.role):
            field.setStyleSheet(
                f'background:{card};color:{fg};border:1px solid {border};'
                'border-radius:8px;padding:8px;min-height:27px;'
            )
        for button in (self.create_button, self.reset_button, self.toggle_button, self.refresh_button):
            button.setStyleSheet(
                f'QPushButton {{background:{card};color:{fg};border:1px solid {border};'
                f'border-radius:8px;padding:0 10px;}}'
            )
        self.create_button.setStyleSheet(
            f'QPushButton {{background:{accent};color:white;border:0;border-radius:8px;padding:0 12px;}}'
        )
        self.table.setStyleSheet(
            f'QTableWidget {{background:{card};color:{fg};gridline-color:{border};}}'
            f'QHeaderView::section {{background:{card};color:{fg};border:1px solid {border};padding:6px;}}'
        )
