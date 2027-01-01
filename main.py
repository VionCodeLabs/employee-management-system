from services.session_context import set_actor, clear_actor
from services.permission_service import PermissionService
import sys
from PySide6.QtWidgets import QApplication, QDialog
from database.connection import Database
from database.schema import Schema
from repositories.user_repository import UserRepository
from services.auth_service import AuthService
from gui.login_dialog import LoginDialog
from gui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    with Database('employee_demo.db') as database:
        Schema(database).create_tables()
        auth = AuthService(database, UserRepository(database))
        while True:
            login = LoginDialog(auth)
            if login.exec() != QDialog.DialogCode.Accepted:
                break
            # Default fail-closed. Opt in to non-ADMIN testing explicitly.
            import os
            testing = os.environ.get('EMPLOYEE_RBAC_TEST_MODE') == '1'
            role = login.user.get('role')
            approved_roles = {'ADMIN', 'HR_MANAGER', 'ACCOUNTANT', 'VIEWER'}
            if role not in approved_roles or (role != 'ADMIN' and not testing):
                from PySide6.QtWidgets import QMessageBox
                QMessageBox.warning(None, 'Access not enabled',
                    'This role is not enabled in the current application mode.')
                continue
            set_actor(login.user)
            window = MainWindow(database)
            window.current_user = login.user
            window.set_current_user(login.user)
            window.appearance.set_current_user(login.user)
            window.logout_requested = False
            window.show()
            app.exec()
            # A logout handler calls app.quit(); closing the main window also ends the app loop.
            if not window.logout_requested:
                clear_actor()
                break
            window.close()
            clear_actor()
    return 0


if __name__ == '__main__':
    sys.exit(main())
