from services.permission_service import PermissionService
from services.session_context import get_actor
"""Settings with existing Appearance controls and a two-column company form."""
from PySide6.QtCore import Qt, QEvent
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit,
    QPushButton, QTabWidget, QFileDialog, QMessageBox, QFrame, QScrollArea,
    QStyle
)
from gui.appearance import AppearancePage
from gui.users_settings import UsersSettings
from gui.database_settings import DatabaseSettings
from repositories.company_repository import CompanyRepository
from services.company_service import CompanyService


class SettingsPage(QWidget):
    def __init__(self, database, on_theme_change):
        super().__init__()
        self.company_service = CompanyService(database, CompanyRepository(database))
        self.accent = '#467B62'
        self.dark = False
        root = QVBoxLayout(self)
        root.setContentsMargins(25, 25, 25, 25)
        root.setSpacing(16)
        title = QLabel('System Settings')
        title.setObjectName('pageTitle')
        root.addWidget(title)
        self.tabs = QTabWidget()
        root.addWidget(self.tabs)

        self.users_page = UsersSettings(database)
        self.tabs.addTab(self.users_page, "👤 User Accounts")
        self.appearance = AppearancePage(on_theme_change)
        self.appearance.setObjectName('appearanceContent')
        self.theme_combo = self.appearance.theme_combo
        self.dark_checkbox = self.appearance.dark_checkbox
        self.tabs.addTab(self.appearance, '🎨 Appearance')

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.company = QWidget()
        self.company.setObjectName('companyContent')
        scroll.setWidget(self.company)
        self.tabs.addTab(scroll, '🏢 Company Information')
        self.database_page = DatabaseSettings(database)
        self.tabs.addTab(self.database_page, '💾 Database Management')
        content = QVBoxLayout(self.company)
        content.setContentsMargins(24, 24, 24, 24)
        content.setSpacing(18)
        heading = QLabel('Company Information')
        heading.setObjectName('pageTitle')
        content.addWidget(heading)
        description = QLabel('Manage organization details for your HR system.')
        content.addWidget(description)

        self.card = QFrame()
        self.card.setObjectName('companyCard')
        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(24, 25, 24, 25)
        card_layout.setSpacing(20)
        grid = QGridLayout()
        grid.setHorizontalSpacing(22)
        grid.setVerticalSpacing(19)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        self.inputs = {}
        fields = [
            ('company_name', 'Company Name *'),
            ('registration_number', 'Registration Number'),
            ('email', 'Company Email'),
            ('phone', 'Phone Number'),
            ('address', 'Physical Address'),
            ('website', 'Company Website'),
        ]
        for index, (key, caption) in enumerate(fields):
            holder = QWidget()
            holder_layout = QVBoxLayout(holder)
            holder_layout.setContentsMargins(0, 0, 0, 0)
            holder_layout.setSpacing(7)
            label = QLabel(caption)
            entry = QLineEdit()
            entry.setMinimumHeight(45)
            entry.setPlaceholderText(f'Enter {caption.replace(" *", "").lower()}')
            self.inputs[key] = entry
            holder_layout.addWidget(label)
            holder_layout.addWidget(entry)
            grid.addWidget(holder, index // 2, index % 2)
        card_layout.addLayout(grid)

        logo_label = QLabel('Company Logo')
        card_layout.addWidget(logo_label)
        logo_row = QHBoxLayout()
        logo_row.setSpacing(10)
        self.inputs['logo_path'] = QLineEdit()
        self.inputs['logo_path'].setMinimumHeight(45)
        self.inputs['logo_path'].setPlaceholderText('Choose a PNG, JPG or WEBP logo')
        logo_row.addWidget(self.inputs['logo_path'], 1)
        self.browse_button = QPushButton('📁 Browse Logo')
        self.browse_button.setMinimumHeight(45)
        self.browse_button.clicked.connect(self.browse_logo)
        logo_row.addWidget(self.browse_button)
        card_layout.addLayout(logo_row)

        actions = QHBoxLayout()
        actions.addStretch()
        self.reload_button = QPushButton('↻ Reload')
        self.reload_button.setMinimumHeight(45)
        self.reload_button.clicked.connect(self.load_company)
        self.save_button = QPushButton('💾 Save Changes')
        self.save_button.setMinimumHeight(45)
        self.save_button.clicked.connect(self.save_company)
        actions.addWidget(self.reload_button)
        actions.addWidget(self.save_button)
        card_layout.addLayout(actions)
        content.addWidget(self.card)
        content.addStretch()
        self.field_order = [
            self.inputs[key] for key in (
                'company_name', 'registration_number', 'email', 'phone',
                'address', 'website', 'logo_path'
            )
        ]
        for field in self.field_order:
            field.installEventFilter(self)
        self.load_company()
        self.set_theme(self.accent, self.dark)

    def set_permissions(self, actor):
        self._rbac_actor = actor
        admin = PermissionService.allowed(actor, 'settings.company.manage')
        for widget in (self.users_page, self.company.parentWidget(), self.database_page):
            index = self.tabs.indexOf(widget)
            if index >= 0:
                self.tabs.setTabVisible(index, admin)
        for field in self.inputs.values():
            field.setReadOnly(not admin)
        self.save_button.setEnabled(admin)
        self.browse_button.setEnabled(admin)
        self.database_page.backup_button.setEnabled(PermissionService.allowed(actor, 'settings.database.backup'))
        self.database_page.restore_button.setEnabled(PermissionService.allowed(actor, 'settings.database.restore'))
        self.users_page.set_actor(actor)
        self.tabs.setCurrentWidget(self.appearance)

    def set_current_user(self, user):
        self.users_page.set_actor(user)

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.KeyPress and watched in self.field_order:
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                index = self.field_order.index(watched)
                if index + 1 < len(self.field_order):
                    self.field_order[index + 1].setFocus()
                    self.field_order[index + 1].selectAll()
                else:
                    self.save_button.setFocus()
                return True
        return super().eventFilter(watched, event)

    def set_theme(self, accent, dark=False):
        self.accent, self.dark = accent, dark
        self.users_page.set_theme(accent, dark)
        self.database_page.set_theme(accent, dark)
        bg = '#101827' if dark else '#F8FAFC'
        card_bg = '#1E293B' if dark else '#FFFFFF'
        fg = '#F1F5F9' if dark else '#25334A'
        muted = '#B8C7DB' if dark else '#475569'
        border = '#526174' if dark else '#DCE3EC'
        tab_inactive = '#CBD5E1' if dark else '#334155'
        tab_selected_bg = '#26364C' if dark else '#FFFFFF'
        # Style the actual QTabWidget page surfaces, not only the outer window.
        self.tabs.setStyleSheet(f"""
            QTabWidget::pane {{background-color: {bg}; border: 1px solid {border};
                border-radius: 8px;}}
            QTabBar::tab {{background-color: transparent; color: {tab_inactive};
                padding: 10px 18px; border: none;}}
            QTabBar::tab:selected {{background-color: {tab_selected_bg};
                color: {fg}; border-top-left-radius: 7px;
                border-top-right-radius: 7px;}}
            QTabBar::tab:hover {{color: {accent};}}
        """)
        self.appearance.setStyleSheet(f"""
            QWidget#appearanceContent {{background-color: {bg};}}
            QLabel {{color: {fg}; background-color: transparent;}}
            QCheckBox {{color: {fg}; background-color: transparent;}}
            QComboBox {{background-color: {card_bg}; color: {fg};
                border: 1px solid {border}; border-radius: 9px;
                padding: 8px 12px;}}
        """)
        self.company.setStyleSheet(f"""
            QWidget#companyContent {{background-color: {bg};}}
            QLabel {{color: {fg}; background-color: transparent;}}
        """)
        self.card.setStyleSheet(
            f'QFrame#companyCard {{background-color:{card_bg};'
            f'border:1px solid {border};border-radius:14px;}}'
            f'QFrame#companyCard QLabel {{color:{fg};background:transparent;border:none;}}'
        )
        for entry in self.inputs.values():
            entry.setStyleSheet(
                f'QLineEdit {{background:{card_bg};color:{fg};border:1px solid {border};'
                f'border-radius:9px;padding:0 13px;}}'
                f'QLineEdit:focus {{border:2px solid {accent};}}'
            )
        for button in (self.browse_button, self.reload_button):
            button.setStyleSheet(
                f'QPushButton {{background:{card_bg};color:{fg};border:1px solid {border};'
                f'border-radius:9px;padding:0 16px;font-weight:600;}}'
                f'QPushButton:hover {{border:2px solid {accent};}}'
            )
        self.save_button.setStyleSheet(
            f'QPushButton {{background:{accent};color:#FFFFFF;border:none;'
            f'border-radius:9px;padding:0 20px;font-weight:700;}}'
        )

    def browse_logo(self):
        path, _ = QFileDialog.getOpenFileName(
            self, 'Select Company Logo', '', 'Images (*.png *.jpg *.jpeg *.webp)'
        )
        if path:
            self.inputs['logo_path'].setText(path)

    def load_company(self):
        try:
            data = self.company_service.get_company()
            for key, field in self.inputs.items():
                field.setText(data.get(key, '') or '')
        except Exception as exc:
            QMessageBox.warning(self, 'Load failed', str(exc))

    def save_company(self):
        try:
            PermissionService.require(get_actor(), "settings.company.manage")
        except PermissionError as exc:
            QMessageBox.warning(self, 'Access denied', str(exc))
            return
        try:
            values = {key: field.text() for key, field in self.inputs.items()}
            self.company_service.save_company(values)
            QMessageBox.information(self, 'Saved', 'Company information saved successfully.')
        except Exception as exc:
            QMessageBox.warning(self, 'Save failed', str(exc))
