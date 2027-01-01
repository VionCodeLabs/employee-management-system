"""First administrator setup and login dialog with readable message boxes."""
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox


class LoginDialog(QDialog):
    def __init__(self, auth):
        super().__init__()
        self.auth = auth
        self.user = None
        self.setup_mode = auth.needs_admin_setup()
        self.setWindowTitle('Employee Management System | Secure Access')
        self.setMinimumWidth(450)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(34, 30, 34, 30)
        layout.setSpacing(14)
        self.title_label = QLabel('Create Administrator' if self.setup_mode else 'Welcome Back')
        self.title_label.setStyleSheet('font-size:24px;font-weight:bold;color:#E2E8F0;')
        layout.addWidget(self.title_label)
        self.subtitle = QLabel('First-time setup' if self.setup_mode else 'Sign in to continue')
        self.subtitle.setStyleSheet('color:#B8C7DB;')
        layout.addWidget(self.subtitle)
        self.username = QLineEdit()
        self.username.setPlaceholderText('Username')
        layout.addWidget(self.username)
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setPlaceholderText('Password (12+ characters)')
        layout.addWidget(self.password)
        self.confirm = QLineEdit()
        self.confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm.setPlaceholderText('Confirm Password')
        layout.addWidget(self.confirm)
        self.confirm.setVisible(self.setup_mode)
        self.submit = QPushButton('Create Admin Account' if self.setup_mode else 'Sign In')
        self.submit.clicked.connect(self.submit_form)
        layout.addWidget(self.submit)
        self.username.returnPressed.connect(self.password.setFocus)
        self.password.returnPressed.connect(self.password_enter)
        self.confirm.returnPressed.connect(self.submit_form)
        self.setStyleSheet('''
            QDialog {background:#101827;}
            QLineEdit {background:#1E293B;color:#F8FAFC;border:1px solid #526174;
                border-radius:9px;padding:12px;min-height:24px;}
            QLineEdit:focus {border:2px solid #06B6D4;}
            QPushButton {background:#467B62;color:white;border:0;border-radius:9px;
                padding:12px;font-weight:700;min-height:26px;}
        ''')

    def show_message(self, title, message, success=False):
        box = QMessageBox(self)
        box.setWindowTitle(title)
        box.setText(str(message))
        box.setIcon(QMessageBox.Icon.Information if success else QMessageBox.Icon.Warning)
        box.setStandardButtons(QMessageBox.StandardButton.Ok)
        box.setStyleSheet('''
            QMessageBox {background-color:#1E293B;}
            QMessageBox QLabel {color:#F8FAFC;background-color:transparent;
                font-size:13px;min-width:270px;}
            QMessageBox QPushButton {background-color:#467B62;color:#FFFFFF;
                border:1px solid #648B7B;border-radius:8px;
                padding:8px 20px;min-width:65px;font-weight:600;}
            QMessageBox QPushButton:hover {background-color:#589477;}
        ''')
        box.exec()

    def password_enter(self):
        if self.setup_mode:
            self.confirm.setFocus()
        else:
            self.submit_form()

    def submit_form(self):
        try:
            if self.setup_mode:
                self.auth.create_first_admin(
                    self.username.text(), self.password.text(), self.confirm.text()
                )
                self.setup_mode = False
                self.confirm.hide()
                self.submit.setText('Sign In')
                self.title_label.setText('Welcome Back')
                self.subtitle.setText('Sign in to continue')
                self.password.clear()
                self.confirm.clear()
                self.show_message('Administrator created', 'Account created successfully. Sign in to continue.', True)
                self.password.setFocus()
            else:
                self.user = self.auth.login(self.username.text(), self.password.text())
                self.password.clear()
                self.accept()
        except Exception as exc:
            self.password.clear()
            self.confirm.clear()
            self.show_message('Authentication', str(exc))
