from services.permission_service import PermissionService
from services.session_context import get_actor
"""Unified Reports Management page for the four existing report classes."""
from datetime import date
from html import escape
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QTextDocument
from PySide6.QtPrintSupport import QPrinter, QPrintDialog
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QComboBox, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QAbstractItemView, QMessageBox, QFileDialog, QStyle)
from reports.employee_reports import EmployeeReports
from reports.attendance_reports import AttendanceReports
from reports.movement_reports import MovementReports
from reports.salary_reports import SalaryReports
from PySide6.QtWidgets import QDialog

# (Visible name, report class key, method, filter kind)
REPORTS = [
    ('Employees: Summary', 'employee', 'dashboard_summary', 'none'),
    ('Employees: By Status', 'employee', 'employees_by_status', 'none'),
    ('Employees: By Department', 'employee', 'employees_by_department', 'none'),
    ('Employees: By Gender', 'employee', 'employees_by_gender', 'none'),
    ('Employees: Hired By Month', 'employee', 'employees_hired_by_month', 'none'),
    ('Attendance: Daily Summary', 'attendance', 'daily_attendance_summary', 'single'),
    ('Attendance: By Status', 'attendance', 'attendance_by_status', 'range'),
    ('Attendance: Monthly Trends', 'attendance', 'monthly_attendance_trends', 'year'),
    ('Attendance: Employee History', 'attendance', 'employee_attendance_history', 'employee_range'),
    ('Attendance: Department Statistics', 'attendance', 'department_attendance_statistics', 'range'),
    ('Attendance: Rate', 'attendance', 'attendance_rate', 'range'),
    ('Movements: By Approval Status', 'movement', 'movements_by_approval_status', 'none'),
    ('Movements: By Type', 'movement', 'movements_by_type', 'none'),
    ('Movements: Monthly Trends', 'movement', 'monthly_movement_trends', 'year'),
    ('Movements: Department Statistics', 'movement', 'department_movement_statistics', 'none'),
    ('Movements: Pending Approvals', 'movement', 'pending_approvals_summary', 'none'),
    ('Movements: Open Movements', 'movement', 'open_movements_summary', 'none'),
    ('Salaries: Current Summary', 'salary', 'current_salary_summary', 'asof'),
    ('Salaries: Department Distribution', 'salary', 'salary_distribution_by_department', 'asof'),
    ('Salaries: Employee History', 'salary', 'employee_salary_history', 'employee'),
    ('Salaries: Monthly Trends', 'salary', 'monthly_salary_trends', 'year'),
    ('Salaries: Future Changes', 'salary', 'future_salary_changes', 'asof'),
]


class ReportsPage(QWidget):
    def __init__(self, database, employee_service):
        super().__init__()
        self.sources = {
            'employee': EmployeeReports(database),
            'attendance': AttendanceReports(database),
            'movement': MovementReports(database),
            'salary': SalaryReports(database),
        }
        self.employee_service = employee_service
        self.accent, self.dark = '#467B62', False
        self.last_rows = []
        self.last_headers = []
        root = QVBoxLayout(self)
        root.setContentsMargins(25, 25, 25, 25)
        root.setSpacing(15)
        heading = QLabel('Reports Management')
        heading.setObjectName('pageTitle')
        root.addWidget(heading)
        filter_bar = QHBoxLayout()
        filter_bar.setSpacing(9)
        self.report_combo = QComboBox()
        self.report_combo.setMinimumHeight(43)
        self.report_combo.setMinimumWidth(290)
        for name, *_ in REPORTS:
            self.report_combo.addItem(name)
        self.report_combo.currentIndexChanged.connect(self._update_filters)
        self.report_combo.currentIndexChanged.connect(self._clear_report)
        self.report_combo.currentIndexChanged.connect(self._clear_report_results)
        filter_bar.addWidget(self.report_combo, 2)
        self.employee_combo = QComboBox()
        self.employee_combo.setMinimumHeight(43)
        self.employee_combo.setMinimumWidth(180)
        filter_bar.addWidget(self.employee_combo, 1)
        self.start_date = QLineEdit()
        self.start_date.setPlaceholderText('Start: YYYY-MM-DD')
        self.start_date.setMinimumHeight(43)
        filter_bar.addWidget(self.start_date, 1)
        self.end_date = QLineEdit()
        self.end_date.setPlaceholderText('End: YYYY-MM-DD')
        self.end_date.setMinimumHeight(43)
        filter_bar.addWidget(self.end_date, 1)
        self.year = QLineEdit()
        self.year.setPlaceholderText('Year: YYYY')
        self.year.setMinimumHeight(43)
        self.year.setMaximumWidth(110)
        filter_bar.addWidget(self.year)
        root.addLayout(filter_bar)
        actions = QHBoxLayout()
        actions.setSpacing(9)
        self.search = QLineEdit()
        self.search.setMinimumHeight(44)
        self.search.setPlaceholderText('Search report results...')
        self.search.textChanged.connect(self.filter_rows)
        actions.addWidget(self.search, 1)
        self.buttons = {}
        specs = [('Generate Report', 'generate', self.generate_report,
                  QStyle.StandardPixmap.SP_DialogApplyButton),
                 ('Export Excel', 'export', self.export_excel,
                  QStyle.StandardPixmap.SP_DialogSaveButton),
                 ('Print', 'print', self.print_report,
                  QStyle.StandardPixmap.SP_FileIcon)]
        for label, key, callback, icon in specs:
            button = QPushButton(label)
            button.setMinimumHeight(44)
            button.setMinimumWidth(115)
            button.setIcon(self.style().standardIcon(icon))
            button.setIconSize(QSize(18, 18))
            button.clicked.connect(callback)
            self.buttons[key] = button
            actions.addWidget(button)
        root.addLayout(actions)
        self.info = QLabel('Select a report and click Generate Report.')
        root.addWidget(self.info)
        self.table = QTableWidget(0, 0)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.table.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        root.addWidget(self.table)
        self._load_employees()
        today = date.today()
        self.start_date.setText(today.replace(day=1).isoformat())
        self.end_date.setText(today.isoformat())
        self.year.setText(str(today.year))
        self._update_filters()
        self.set_theme(self.accent, self.dark)

    def set_permissions(self, actor):
        self._rbac_actor = actor
        self.report_combo.blockSignals(True)
        self.report_combo.clear()
        for spec in REPORTS:
            permission = 'reports.salary' if spec[1] == 'salary' else 'reports.hr'
            if PermissionService.allowed(actor, permission):
                self.report_combo.addItem(spec[0], spec)
        self.report_combo.blockSignals(False)
        self._clear_report()
        if self.report_combo.count():
            self._update_filters()
        for button in self.buttons.values():
            button.setEnabled(bool(self.report_combo.count()))

    def _clear_report(self):
        self.last_rows, self.last_headers = [], []
        self.table.clear()
        self.table.setRowCount(0)
        self.table.setColumnCount(0)
        self.info.setText('Select a report and click Generate Report.')

    def _rbac_report(self):
        spec = self.report_combo.currentData()
        if spec is None:
            QMessageBox.warning(self, 'Access denied', 'No permitted report selected.')
            return None
        permission = 'reports.salary' if spec[1] == 'salary' else 'reports.hr'
        actor = getattr(self, '_rbac_actor', get_actor())
        if not PermissionService.allowed(actor, permission):
            QMessageBox.warning(self, 'Access denied', 'Permission denied: ' + permission)
            return None
        return spec

    def _load_employees(self):
        self.employee_combo.clear()
        for employee in self.employee_service.get_all_employees():
            self.employee_combo.addItem(
                f"{employee['full_name']} ({employee['employee_id']})", employee['employee_id'])

    def _clear_report_results(self, *_):
        self.table.clear()
        self.table.setRowCount(0)
        self.table.setColumnCount(0)
        self.last_headers = []
        self.last_rows = []
        self.info.setText('Select a report and click Generate Report.')

    def _update_filters(self, *_):
        kind = (self.report_combo.currentData() or REPORTS[self.report_combo.currentIndex()])[3]
        self.employee_combo.setVisible(kind in ('employee', 'employee_range'))
        self.start_date.setVisible(kind in ('single', 'range', 'employee_range', 'asof'))
        self.end_date.setVisible(kind in ('range', 'employee_range'))
        self.year.setVisible(kind == 'year')
        self.start_date.setPlaceholderText('Date: YYYY-MM-DD' if kind == 'single'
                                           else 'As of: YYYY-MM-DD' if kind == 'asof'
                                           else 'Start: YYYY-MM-DD')

    def set_theme(self, accent, dark=False):
        self.accent, self.dark = accent, dark
        bg = '#263445' if dark else '#FFFFFF'
        fg = '#F1F5F9' if dark else '#334155'
        border = '#526174' if dark else '#D8E1EA'
        fields = (self.report_combo, self.employee_combo, self.start_date,
                  self.end_date, self.year, self.search)
        for field in fields:
            field.setStyleSheet(f'background:{bg};color:{fg};border:1px solid {border};border-radius:9px;padding:0 11px;')
        for key, button in self.buttons.items():
            color = '#467B62' if key in ('generate', 'export') else bg
            text = '#FFFFFF' if key in ('generate', 'export') else fg
            button.setStyleSheet(f'QPushButton{{background:{color};color:{text};border:1px solid {border};border-radius:10px;padding:0 14px;font-weight:600;}} QPushButton:hover{{border:2px solid {accent};}}')

    @staticmethod
    def _validate_date(value):
        return date.fromisoformat(value).isoformat()

    def _arguments(self, kind):
        if kind == 'none':
            return ()
        if kind == 'year':
            value = self.year.text().strip()
            if len(value) != 4 or not value.isdigit():
                raise ValueError('Year must use YYYY.')
            return (int(value),)
        if kind == 'employee':
            employee_id = self.employee_combo.currentData()
            if not employee_id:
                raise ValueError('Select an employee first.')
            return (employee_id,)
        if kind in ('single', 'asof'):
            return (self._validate_date(self.start_date.text().strip()),)
        start = self._validate_date(self.start_date.text().strip())
        end = self._validate_date(self.end_date.text().strip())
        if end < start:
            raise ValueError('End date cannot be earlier than start date.')
        if kind == 'employee_range':
            employee_id = self.employee_combo.currentData()
            if not employee_id:
                raise ValueError('Select an employee first.')
            return (employee_id, start, end)
        return (start, end)

    def _report_permission(self):
        index = self.report_combo.currentIndex()
        if index < 0:
            raise PermissionError('Select a report first.')
        category = REPORTS[index][1]
        return 'reports.salary' if category == 'salary' else 'reports.hr'

    def _require_report_access(self):
        PermissionService.require(get_actor(), self._report_permission())

    def generate_report(self):
        try:
            self._require_report_access()
        except PermissionError as exc:
            QMessageBox.warning(self, 'Access denied', str(exc))
            return
        spec = self._rbac_report()
        if spec is None:
            return
        name, category, method, kind = spec
        try:
            args = self._arguments(kind)
            data = getattr(self.sources[category], method)(*args)
            rows = [data] if isinstance(data, dict) else data
            if isinstance(data, int):
                rows = [{'total': data}]
            if not isinstance(rows, list):
                raise TypeError('Unsupported report result.')
            headers = list(rows[0].keys()) if rows else []
            self.last_headers = headers
            self.last_rows = [[row.get(key) for key in headers] for row in rows]
            self.table.setColumnCount(len(headers))
            self.table.setHorizontalHeaderLabels([h.replace('_', ' ').title() for h in headers])
            self.table.setRowCount(len(rows))
            for r, row in enumerate(self.last_rows):
                for c, value in enumerate(row):
                    if isinstance(value, float):
                        text = f'{value:,.2f}'
                    elif isinstance(value, int):
                        text = f'{value:,}'
                    else:
                        text = '' if value is None else str(value)
                    item = QTableWidgetItem(text)
                    item.setToolTip(text)
                    self.table.setItem(r, c, item)
            for c, h in enumerate(headers):
                self.table.setColumnWidth(c, 230 if 'name' in h else 170)
            self.filter_rows(self.search.text())
            self.info.setText(f'{name} | {len(rows)} result(s)')
        except Exception as exc:
            QMessageBox.warning(self, 'Report failed', str(exc))

    def filter_rows(self, query):
        needle = query.strip().casefold()
        for r in range(self.table.rowCount()):
            self.table.setRowHidden(r, bool(needle) and not any(
                needle in (self.table.item(r, c).text().casefold() if self.table.item(r, c) else '')
                for c in range(self.table.columnCount())))

    def _visible_data(self):
        headers = [self.table.horizontalHeaderItem(c).text()
                   for c in range(self.table.columnCount())]
        rows = [[self.table.item(r, c).text() if self.table.item(r, c) else ''
                 for c in range(self.table.columnCount())]
                for r in range(self.table.rowCount()) if not self.table.isRowHidden(r)]
        return headers, rows

    def export_excel(self):
        if self._rbac_report() is None:
            return
        try:
            self._require_report_access()
        except PermissionError as exc:
            QMessageBox.warning(self, 'Access denied', str(exc))
            return
        headers, rows = self._visible_data()
        if not headers:
            QMessageBox.information(self, 'Export', 'Generate a report first.')
            return
        path, _ = QFileDialog.getSaveFileName(self, 'Export Report', 'hr_report.xlsx', 'Excel Workbook (*.xlsx)')
        if not path:
            return
        if not path.lower().endswith('.xlsx'):
            path += '.xlsx'
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill
            from openpyxl.utils import get_column_letter
            book = Workbook()
            sheet = book.active
            sheet.title = 'HR Report'
            sheet.append(headers)
            for row in rows:
                sheet.append(["'" + value if value.startswith(('=', '+', '-', '@')) else value for value in row])
            for cell in sheet[1]:
                cell.fill = PatternFill('solid', fgColor='385B4B')
                cell.font = Font(color='FFFFFF', bold=True)
            sheet.freeze_panes = 'A2'
            sheet.auto_filter.ref = sheet.dimensions
            for c, heading in enumerate(headers, 1):
                sheet.column_dimensions[get_column_letter(c)].width = min(max(len(heading) + 4, 18), 35)
            book.save(path)
            QMessageBox.information(self, 'Export complete', 'Report exported successfully.')
        except Exception as exc:
            QMessageBox.warning(self, 'Export failed', str(exc))

    def print_report(self):
        if self._rbac_report() is None:
            return
        try:
            self._require_report_access()
        except PermissionError as exc:
            QMessageBox.warning(self, 'Access denied', str(exc))
            return
        headers, rows = self._visible_data()
        if not headers:
            QMessageBox.information(self, 'Print', 'Generate a report first.')
            return
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        dialog = QPrintDialog(printer, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        title = escape(self.report_combo.currentText())
        header = ''.join(f'<th>{escape(h)}</th>' for h in headers)
        body = ''.join('<tr>' + ''.join(f'<td>{escape(v)}</td>' for v in row) + '</tr>' for row in rows)
        doc = QTextDocument(self)
        doc.setHtml('<html><head><style>table{border-collapse:collapse;font-size:9pt}'
                    'th,td{border:1px solid #CBD5E1;padding:5px}th{background:#385B4B;color:white}'
                    '</style></head><body><h2>' + title + '</h2><table><tr>' + header + '</tr>' + body + '</table></body></html>')
        try:
            doc.print_(printer)
        except Exception as exc:
            QMessageBox.warning(self, 'Print failed', str(exc))
