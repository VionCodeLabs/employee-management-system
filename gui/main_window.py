from services.session_context import get_actor
from services.permission_service import PermissionService
from PySide6.QtWidgets import QApplication
from datetime import date

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QFrame,
    QStackedWidget,
    QMessageBox,
)

from gui.dashboard import DashboardPage
from gui.settings_page import SettingsPage
from gui.styles import THEMES, get_style
from gui.dashboard_controller import DashboardController

from gui.departments_page import DepartmentsPage
from gui.employees_page import EmployeesPage
from gui.attendance_page import AttendancePage
from gui.movements_page import MovementsPage
from gui.salaries_page import SalariesPage
from gui.reports_page import ReportsPage

from repositories.department_repository import DepartmentRepository
from repositories.employee_repository import EmployeeRepository
from repositories.attendance_repository import AttendanceRepository
from repositories.movement_repository import MovementRepository
from repositories.salary_repository import SalaryRepository

from services.department_service import DepartmentService
from services.employee_service import EmployeeService
from services.attendance_service import AttendanceService
from services.movement_service import MovementService
from services.salary_service import SalaryService


class MainWindow(QMainWindow):

    def __init__(self, database):
        super().__init__()

        self.database = database

        self.setWindowTitle("Employee Management System")
        self.resize(1400, 850)

        # ==========================================
        # SETTINGS
        # ==========================================

        self.settings = QSettings(
            "SofticatedCode",
            "EmployeeManagement"
        )

        saved_theme = self.settings.value(
            "theme",
            "Emerald"
        )

        if saved_theme not in THEMES:
            saved_theme = "Emerald"

        saved_dark = self.settings.value(
            "dark_mode",
            False,
            type=bool
        )

        # ==========================================
        # CENTRAL WIDGET
        # ==========================================

        central = QWidget()
        central.setObjectName("central")

        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ==========================================
        # SIDEBAR
        # ==========================================

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(15, 25, 15, 20)
        sidebar_layout.setSpacing(10)

        app_title = QLabel("HR MANAGEMENT")
        app_title.setObjectName("appTitle")

        sidebar_layout.addWidget(app_title)
        sidebar_layout.addSpacing(30)

        # ==========================================
        # STACKED PAGES
        # ==========================================

        self.pages = QStackedWidget()

        # ==========================================
        # DASHBOARD
        # ==========================================

        self.dashboard = DashboardPage(
            THEMES[saved_theme]["accent"]
        )

        self.pages.addWidget(self.dashboard)

        self.dashboard_controller = DashboardController(
            database
        )

        # ==========================================
        # SETTINGS PAGE
        # ==========================================

        self.appearance = SettingsPage(database, self.apply_theme)

        # ==========================================
        # DEPARTMENT SERVICE AND PAGE
        # ==========================================

        self.department_service = DepartmentService(
            database,
            DepartmentRepository(database)
        )

        self.departments_page = DepartmentsPage(
            self.department_service,
            on_changed=self.refresh_dashboard
        )

        # ==========================================
        # EMPLOYEE SERVICE AND PAGE
        # ==========================================

        self.employee_service = EmployeeService(
            database,
            EmployeeRepository(database),
            DepartmentRepository(database)
        )

        self.employees_page = EmployeesPage(
            self.employee_service,
            self.department_service,
            on_changed=self.refresh_dashboard
        )

        # ==========================================
        # ATTENDANCE SERVICE AND PAGE
        # ==========================================

        self.attendance_service = AttendanceService(
            database,
            AttendanceRepository(database),
            EmployeeRepository(database)
        )

        self.attendance_page = AttendancePage(
            self.attendance_service,
            self.employee_service,
            on_changed=self.refresh_dashboard
        )

        # ==========================================
        # MOVEMENT SERVICE AND PAGE
        # ==========================================

        self.movement_service = MovementService(
            database,
            MovementRepository(database),
            EmployeeRepository(database)
        )

        self.movements_page = MovementsPage(
            self.movement_service,
            self.employee_service,
            on_changed=self.refresh_dashboard
        )

        # ==========================================
        # SALARY SERVICE AND PAGE
        # ==========================================

        self.salary_service = SalaryService(
            database,
            SalaryRepository(database),
            EmployeeRepository(database)
        )

        self.salaries_page = SalariesPage(
            self.salary_service,
            self.employee_service
        )

        # ==========================================
        # REPORTS PAGE
        # ==========================================

        self.reports_page = ReportsPage(
            database,
            self.employee_service
        )

        # ==========================================
        # NAVIGATION
        # ==========================================

        self.nav_buttons = []

        navigation = [
            "Dashboard",
            "Employees",
            "Departments",
            "Attendance",
            "Movements",
            "Salaries",
            "Reports",
            "Settings",
        ]

        for index, name in enumerate(navigation):

            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setCheckable(True)

            button.clicked.connect(
                lambda checked=False, i=index: self.change_page(i)
            )

            sidebar_layout.addWidget(button)
            self.nav_buttons.append(button)

            if name == "Dashboard":
                continue

            elif name == "Employees":
                self.pages.addWidget(
                    self.employees_page
                )

            elif name == "Departments":
                self.pages.addWidget(
                    self.departments_page
                )

            elif name == "Attendance":
                self.pages.addWidget(
                    self.attendance_page
                )

            elif name == "Movements":
                self.pages.addWidget(
                    self.movements_page
                )

            elif name == "Salaries":
                self.pages.addWidget(
                    self.salaries_page
                )

            elif name == "Reports":
                self.pages.addWidget(
                    self.reports_page
                )

            elif name == "Settings":
                self.pages.addWidget(
                    self.appearance
                )

        # ==========================================
        # FINALIZE LAYOUT
        # ==========================================

        self.logout_button = QPushButton('🔒 Logout')
        self.logout_button.setObjectName('navButton')
        self.logout_button.clicked.connect(self.logout)
        sidebar_layout.addWidget(self.logout_button)
        sidebar_layout.addStretch()

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.pages)

        # ==========================================
        # RESTORE APPEARANCE SETTINGS
        # ==========================================

        self.appearance.theme_combo.blockSignals(True)
        self.appearance.dark_checkbox.blockSignals(True)

        self.appearance.theme_combo.setCurrentText(
            saved_theme
        )

        self.appearance.dark_checkbox.setChecked(
            saved_dark
        )

        self.appearance.theme_combo.blockSignals(False)
        self.appearance.dark_checkbox.blockSignals(False)

        self.apply_theme(
            saved_theme,
            saved_dark
        )

        self.change_page(0)

    # ==========================================
    # REFRESH DASHBOARD
    # ==========================================

    def logout(self):
        response = QMessageBox.question(
            self, 'Logout', 'Do you want to sign out?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if response == QMessageBox.StandardButton.Yes:
            self.logout_requested = True
            QApplication.instance().quit()

    def refresh_dashboard(self):
        actor = getattr(self, 'current_user', get_actor())
        if not PermissionService.allowed(actor, "dashboard.view"):
            return


        try:
            statistics = (
                self.dashboard_controller
                .get_dashboard_statistics()
            )

            today = date.today().isoformat()

            chart_data = {
                "employees": (
                    self.dashboard_controller
                    .employee_reports
                    .employees_by_status()
                ),

                "departments": (
                    self.dashboard_controller
                    .employee_reports
                    .employees_by_department()
                ),

                "attendance": (
                    self.dashboard_controller
                    .attendance_reports
                    .attendance_by_status(today, today)
                ),

                "movements": (
                    self.dashboard_controller
                    .movement_reports
                    .movements_by_approval_status()
                ),
            }

            for title, value in statistics.items():
                self.dashboard.update_card(
                    title,
                    value
                )

            self.dashboard.update_charts(
                chart_data
            )

        except Exception as exc:

            QMessageBox.warning(
                self,
                "Dashboard data unavailable",
                str(exc)
            )

    # ==========================================
    # CHANGE PAGE
    # ==========================================

    def set_current_user(self, user):
        self.salaries_page.set_permissions(user)
        self.reports_page.set_permissions(user)
        self.appearance.set_permissions(user)
        self.employees_page.set_permissions(user)
        self.departments_page.set_permissions(user)
        self.attendance_page.set_permissions(user)
        self.movements_page.set_permissions(user)
        self.current_user = user
        names = ["Dashboard", "Employees", "Departments", "Attendance",
                 "Movements", "Salaries", "Reports", "Settings"]
        for button, name in zip(self.nav_buttons, names):
            button.setEnabled(PermissionService.can_open(user, name))
        if not PermissionService.can_open(user, "Dashboard"):
            self.pages.setCurrentIndex(0)

    def change_page(self, index: int):

        if not 0 <= index < self.pages.count():
            return

        names = ["Dashboard", "Employees", "Departments", "Attendance",
                 "Movements", "Salaries", "Reports", "Settings"]
        if hasattr(self, "current_user") and not PermissionService.can_open(self.current_user, names[index]):
            QMessageBox.warning(self, "Access denied", "You do not have permission to open this page.")
            return
        self.pages.setCurrentIndex(index)

        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)

        if index == 0:
            self.refresh_dashboard()

        elif index == 1:
            self.employees_page.refresh()

        elif index == 2:
            self.departments_page.refresh()

        elif index == 3:
            self.attendance_page.refresh()

        elif index == 4:
            self.movements_page.refresh()

        elif index == 5:
            self.salaries_page.refresh()

        elif index == 6:
            try:
                self.reports_page._load_employees()

            except Exception as exc:
                QMessageBox.warning(
                    self,
                    "Reports unavailable",
                    str(exc)
                )

    # ==========================================
    # APPLY THEME
    # ==========================================

    def apply_theme(self, theme_name: str, dark: bool):

        if theme_name not in THEMES:
            theme_name = "Emerald"

        accent = THEMES[theme_name]["accent"]

        self.setStyleSheet(
            get_style(theme_name, dark)
        )

        self.dashboard.set_accent(
            accent,
            dark
        )

        self.departments_page.set_theme(
            accent,
            dark
        )

        self.employees_page.set_theme(
            accent,
            dark
        )

        self.attendance_page.set_theme(
            accent,
            dark
        )

        self.movements_page.set_theme(
            accent,
            dark
        )

        self.salaries_page.set_theme(
            accent,
            dark
        )

        self.reports_page.set_theme(
            accent,
            dark
        )

        self.appearance.set_theme(THEMES[theme_name]["accent"], dark)
        self.settings.setValue(
            "theme",
            theme_name
        )

        self.settings.setValue(
            "dark_mode",
            dark
        )