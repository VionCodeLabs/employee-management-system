from services.permission_service import PermissionService
from services.session_context import get_actor
"""Employees GUI wired to existing EmployeeService and DepartmentService."""
from html import escape
from PySide6.QtCore import Qt, QEvent, QSize
from PySide6.QtGui import QTextDocument
from PySide6.QtPrintSupport import QPrinter, QPrintDialog
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QDialog,
    QLabel, QLineEdit, QComboBox, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QMessageBox, QFileDialog, QStyle)
from models.employee import Employee

FIELDS = ('full_name', 'gender', 'national_ID', 'email', 'phone',
          'department_id', 'position', 'hire_date', 'status')
HEADERS = ('Employee ID', 'Full Name', 'Gender', 'National ID', 'Email',
           'Phone', 'Department', 'Position', 'Hire Date', 'Status')


class EmployeeDialog(QDialog):
    def __init__(self, department_service, parent=None, values=None, on_save=None, accent='#467B62', dark=False):
        super().__init__(parent)
        self.setWindowTitle('Employee Details')
        self.resize(690, 690)
        self.setMinimumWidth(620)
        self.setModal(True)
        self.inputs = {}
        self.on_save = on_save
        self._order = []
        bg = '#1E293B' if dark else '#FFFFFF'
        fg = '#F1F5F9' if dark else '#243247'
        field_bg = '#27364A' if dark else '#F8FAFC'
        border = '#475569' if dark else '#D8E1EA'
        self.setStyleSheet(f'''QDialog {{background:{bg};color:{fg};}}
            QLabel {{color:{fg};font-size:13px;font-weight:600;}}
            QLineEdit,QComboBox {{background:{field_bg};color:{fg};border:1px solid {border};
                border-radius:9px;padding:9px;font-size:13px;min-height:28px;}}
            QLineEdit:focus,QComboBox:focus {{border:2px solid {accent};}}
            QPushButton {{min-height:42px;border-radius:9px;padding:0 22px;font-weight:700;}}
            QPushButton#save {{background:{accent};color:white;border:none;}}
            QPushButton#cancel {{background:{field_bg};color:{fg};border:1px solid {border};}}''')
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 24, 30, 24)
        root.setSpacing(12)
        heading = QLabel('Employee Registration' if not values else 'Edit Employee')
        heading.setStyleSheet('font-size:23px;font-weight:700;')
        root.addWidget(heading)
        form = QGridLayout()
        form.setHorizontalSpacing(18)
        form.setVerticalSpacing(10)
        departments = department_service.get_all_departments()
        for index, field in enumerate(FIELDS):
            if field in ('gender', 'department_id', 'status'):
                widget = QComboBox()
                if field == 'gender':
                    widget.addItems(['Male', 'Female'])
                elif field == 'status':
                    widget.addItems(['ACTIVE', 'INACTIVE', 'TERMINATED'])
                else:
                    for dep in departments:
                        widget.addItem(f"{dep['name']} ({dep['department_id']})", dep['department_id'])
            else:
                widget = QLineEdit()
                widget.setPlaceholderText('YYYY-MM-DD' if field == 'hire_date' else field.replace('_', ' ').title())
            if values:
                value = str(values.get(field) or '')
                if isinstance(widget, QComboBox):
                    index = widget.findData(value) if field == 'department_id' else widget.findText(value)
                    if index >= 0:
                        widget.setCurrentIndex(index)
                else:
                    widget.setText(value)
            self.inputs[field] = widget
            self._order.append(widget)
            widget.installEventFilter(self)
            label = QLabel(field.replace('_', ' ').title() + ':')
            row, col = divmod(index, 2)
            form.addWidget(label, row * 2, col)
            form.addWidget(widget, row * 2 + 1, col)
        root.addLayout(form)
        root.addStretch()
        actions = QHBoxLayout()
        actions.addStretch()
        cancel = QPushButton('Cancel')
        cancel.setObjectName('cancel')
        cancel.clicked.connect(self.reject)
        save = QPushButton('Save Employee')
        save.setObjectName('save')
        save.setAutoDefault(False)
        save.setDefault(False)
        save.clicked.connect(self._try_save)
        actions.addWidget(cancel)
        actions.addWidget(save)
        root.addLayout(actions)

    def _try_save(self):
        if self.on_save is None:
            return
        try:
            self.on_save(self.values())
        except Exception as exc:
            message = str(exc)
            QMessageBox.warning(self, 'Please correct the information', message)
            lower = message.lower()
            matches = {
                'phone': 'phone', 'email': 'email', 'hire date': 'hire_date',
                'date': 'hire_date', 'national id': 'national_ID',
                'full name': 'full_name', 'gender': 'gender',
                'department': 'department_id', 'position': 'position',
                'status': 'status'
            }
            for keyword, field in matches.items():
                if keyword in lower:
                    self.inputs[field].setFocus()
                    if isinstance(self.inputs[field], QLineEdit):
                        self.inputs[field].selectAll()
                    break
            return
        self.accept()

    def eventFilter(self, watched, event):
        if watched in self._order and event.type() == QEvent.Type.KeyPress:
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                i = self._order.index(watched)
                if i < len(self._order) - 1:
                    self._order[i + 1].setFocus()
                else:
                    watched.clearFocus()
                return True
        return super().eventFilter(watched, event)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            event.accept()
            return
        super().keyPressEvent(event)

    def values(self):
        return {field: (widget.currentData() if field == 'department_id'
                        else widget.currentText() if isinstance(widget, QComboBox)
                        else widget.text().strip()) for field, widget in self.inputs.items()}


class EmployeesPage(QWidget):
    def __init__(self, employee_service, department_service, on_changed=None):
        super().__init__()
        self.service = employee_service
        self.departments = department_service
        self.on_changed = on_changed
        self.accent = '#467B62'
        self.dark = False
        root = QVBoxLayout(self)
        root.setContentsMargins(25, 25, 25, 25)
        root.setSpacing(16)
        heading = QLabel('Employees Management')
        heading.setObjectName('pageTitle')
        root.addWidget(heading)
        bar = QHBoxLayout()
        bar.setSpacing(8)
        self.search = QLineEdit()
        self.search.setPlaceholderText('Search employees...')
        self.search.setMinimumHeight(44)
        self.search.textChanged.connect(self.filter_rows)
        bar.addWidget(self.search, 1)
        self.buttons = {}
        actions = [('Add Employee', 'add', self.add_employee),
                   ('Edit Selected', 'edit', self.edit_employee),
                   ('Deactivate', 'deactivate', self.deactivate),
                   ('Refresh', 'refresh', self.refresh),
                   ('Export Excel', 'export', self.export_excel),
                   ('Print', 'print', self.print_rows)]
        for label, key, callback in actions:
            button = QPushButton(label)
            button.setMinimumHeight(44)
            button.setMinimumWidth(105)
            icons = {
                'add': QStyle.StandardPixmap.SP_FileDialogNewFolder,
                'edit': QStyle.StandardPixmap.SP_FileDialogDetailedView,
                'deactivate': QStyle.StandardPixmap.SP_TrashIcon,
                'refresh': QStyle.StandardPixmap.SP_BrowserReload,
                'export': QStyle.StandardPixmap.SP_DialogSaveButton,
                'print': QStyle.StandardPixmap.SP_FileIcon,
            }
            button.setIcon(self.style().standardIcon(icons[key]))
            button.setIconSize(QSize(18, 18))
            button.clicked.connect(callback)
            self.buttons[key] = button
            bar.addWidget(button)
        root.addLayout(bar)
        self.table = QTableWidget(0, len(HEADERS))
        self.table.setHorizontalHeaderLabels(HEADERS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        # Keep readable column widths and allow horizontal scrolling.
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.table.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        widths = (160, 260, 100, 190, 240, 160, 190, 180, 135, 130)
        for index, width in enumerate(widths):
            self.table.setColumnWidth(index, width)
        root.addWidget(self.table)
        self.set_theme(self.accent, False)
        self.refresh()

    def set_permissions(self, actor):
        self._permission_actor = actor
        can_manage = PermissionService.allowed(actor, "employees.manage")
        can_view = PermissionService.allowed(actor, "employees.view")
        for key in ('add', 'edit', 'deactivate'):
            self.buttons[key].setEnabled(can_manage)
        for key in ('export', 'print', 'refresh'):
            self.buttons[key].setEnabled(can_view)
        self.search.setEnabled(can_view)
        self.table.setEnabled(can_view)

    def _check_permission(self, permission):
        actor = getattr(self, '_permission_actor', get_actor())
        if PermissionService.allowed(actor, permission):
            return True
        QMessageBox.warning(self, 'Access denied',
                            f'You do not have permission: {permission}')
        return False

    def set_theme(self, accent, dark=False):
        self.accent, self.dark = accent, dark
        bg = '#263445' if dark else '#FFFFFF'
        fg = '#F1F5F9' if dark else '#334155'
        border = '#526174' if dark else '#D8E1EA'
        self.search.setStyleSheet(f'background:{bg};color:{fg};border:1px solid {border};border-radius:10px;padding:0 12px;')
        colors = {'add':'#467B62','edit':'#537B9A','deactivate':'#AC6464',
                  'refresh':bg,'export':'#467B62','print':bg}
        for key, button in self.buttons.items():
            color = colors[key]
            text = fg if key in ('refresh','print') else '#FFFFFF'
            button.setStyleSheet(f'QPushButton{{background:{color};color:{text};border:1px solid {border};border-radius:10px;padding:0 12px;font-weight:600;}} QPushButton:hover{{border:2px solid {accent};}}')

    def _rows(self):
        return [[self.table.item(r, c).text() if self.table.item(r, c) else ''
                 for c in range(self.table.columnCount())]
                for r in range(self.table.rowCount()) if not self.table.isRowHidden(r)]

    def refresh(self):
        try:
            records = self.service.get_all_employees()
            self.table.setRowCount(len(records))
            fields = ('employee_id',) + FIELDS
            for r, record in enumerate(records):
                for c, field in enumerate(fields):
                    value = str(record[field] or '')
                    if field in ('full_name', 'position'):
                        value = value.title()
                    item = QTableWidgetItem(value)
                    item.setToolTip(value)
                    self.table.setItem(r, c, item)
            self.filter_rows(self.search.text())
        except Exception as exc:
            QMessageBox.warning(self, 'Load failed', str(exc))

    def filter_rows(self, query):
        needle = query.strip().casefold()
        for r in range(self.table.rowCount()):
            self.table.setRowHidden(r, bool(needle) and not any(
                needle in (self.table.item(r, c).text().casefold() if self.table.item(r, c) else '')
                for c in range(self.table.columnCount())))

    def _selected_id(self):
        r = self.table.currentRow()
        if r < 0 or self.table.isRowHidden(r):
            QMessageBox.information(self, 'Selection required', 'Select an employee first.')
            return None
        return self.table.item(r, 0).text()

    def _changed(self):
        self.refresh()
        if self.on_changed:
            self.on_changed()

    def _model(self, values):
        values = dict(values)
        values['full_name'] = ' '.join(values['full_name'].split()).title()
        values['position'] = ' '.join(values['position'].split()).title()
        return Employee(employee_id='', **values)

    def add_employee(self):
        if not self._check_permission("employees.manage"):
            return
        try:
            def save(values):
                self.service.register_employee(self._model(values))
            dialog = EmployeeDialog(self.departments, self, on_save=save,
                                    accent=self.accent, dark=self.dark)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self._changed()
        except Exception as exc:
            QMessageBox.warning(self, 'Registration failed', str(exc))

    def edit_employee(self):
        if not self._check_permission("employees.manage"):
            return
        employee_id = self._selected_id()
        if not employee_id:
            return
        try:
            record = self.service.get_employee(employee_id)
            if record is None:
                raise ValueError('Employee not found')
            def save(values):
                self.service.update_employee(employee_id, self._model(values))
                if values['status'] != record['status']:
                    self.service.change_status(employee_id, values['status'])
            dialog = EmployeeDialog(self.departments, self, dict(record), on_save=save,
                                    accent=self.accent, dark=self.dark)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self._changed()
        except Exception as exc:
            QMessageBox.warning(self, 'Update failed', str(exc))

    def deactivate(self):
        if not self._check_permission("employees.manage"):
            return
        employee_id = self._selected_id()
        if not employee_id:
            return
        if QMessageBox.question(self, 'Confirm deactivation',
                                f'Deactivate employee {employee_id}?') != QMessageBox.StandardButton.Yes:
            return
        try:
            self.service.deactivate_employee(employee_id)
            self._changed()
        except Exception as exc:
            QMessageBox.warning(self, 'Deactivation failed', str(exc))

    def export_excel(self):
        if not self._check_permission("employees.view"):
            return
        path, _ = QFileDialog.getSaveFileName(self, 'Export Employees', 'employees.xlsx', 'Excel Workbook (*.xlsx)')
        if not path:
            return
        if not path.lower().endswith('.xlsx'):
            path += '.xlsx'
        try:
            from openpyxl import Workbook
            from openpyxl.styles import PatternFill, Font
            from openpyxl.utils import get_column_letter
            book = Workbook()
            sheet = book.active
            sheet.title = 'Employees'
            sheet.append(HEADERS)
            for row in self._rows():
                sheet.append(["'" + value if value.startswith(('=', '+', '-', '@')) else value for value in row])
            for cell in sheet[1]:
                cell.fill = PatternFill('solid', fgColor='385B4B')
                cell.font = Font(color='FFFFFF', bold=True)
            sheet.freeze_panes = 'A2'
            sheet.auto_filter.ref = sheet.dimensions
            for c, title in enumerate(HEADERS, 1):
                sheet.column_dimensions[get_column_letter(c)].width = min(max(len(title)+4, 18), 32)
            book.save(path)
            QMessageBox.information(self, 'Export complete', 'Employee data exported.')
        except Exception as exc:
            QMessageBox.warning(self, 'Export failed', str(exc))

    def print_rows(self):
        if not self._check_permission("employees.view"):
            return
        rows = self._rows()
        if not rows:
            QMessageBox.information(self, 'Print', 'No visible employees.')
            return
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        dialog = QPrintDialog(printer, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        header = ''.join(f'<th>{escape(h)}</th>' for h in HEADERS)
        body = ''.join('<tr>' + ''.join(f'<td>{escape(v)}</td>' for v in row) + '</tr>' for row in rows)
        doc = QTextDocument(self)
        doc.setHtml('<html><head><style>table{border-collapse:collapse;font-size:8pt}'
                    'th,td{border:1px solid #CBD5E1;padding:4px}th{background:#385B4B;color:white}'
                    '</style></head><body><h2>Employees Report</h2><table><tr>' + header + '</tr>' + body + '</table></body></html>')
        try:
            doc.print_(printer)
        except Exception as exc:
            QMessageBox.warning(self, 'Print failed', str(exc))
