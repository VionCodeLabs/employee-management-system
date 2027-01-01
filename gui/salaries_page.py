from services.permission_service import PermissionService
from services.session_context import get_actor
"""Salary Management GUI for existing SalaryService; no payment processing."""
from datetime import date
from html import escape
from PySide6.QtCore import Qt, QEvent, QSize
from PySide6.QtGui import QTextDocument
from PySide6.QtPrintSupport import QPrinter, QPrintDialog
from PySide6.QtWidgets import (QWidget, QDialog, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QComboBox, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QMessageBox, QFileDialog, QStyle)
from models.salary import Salary

COLUMNS = ('salary_id', 'employee_id', 'basic_salary', 'allowances',
           'bonus', 'effective_date', 'created_at')
HEADERS = ('Salary ID', 'Employee ID', 'Basic Salary', 'Allowances',
           'Bonus', 'Effective Date', 'Created At')


class SalaryDialog(QDialog):
    def __init__(self, employee_service, parent=None, on_save=None,
                 accent='#467B62', dark=False):
        super().__init__(parent)
        self.on_save = on_save
        self.inputs = {}
        self._order = []
        self.setModal(True)
        self.setWindowTitle('Salary Registration')
        self.resize(650, 510)
        self.setMinimumWidth(570)
        bg = '#1E293B' if dark else '#FFFFFF'
        fg = '#F1F5F9' if dark else '#243247'
        muted = '#CBD5E1' if dark else '#64748B'
        field_bg = '#27364A' if dark else '#F8FAFC'
        border = '#475569' if dark else '#D8E1EA'
        self.setStyleSheet(f'''QDialog{{background:{bg};}}
            QLabel{{color:{fg};font-size:12px;font-weight:600;}}
            QLabel#heading{{font-size:23px;font-weight:700;}}
            QLabel#subtitle{{font-size:12px;color:{muted};font-weight:400;}}
            QLineEdit,QComboBox{{background:{field_bg};color:{fg};border:1px solid {border};
                border-radius:9px;padding:9px;font-size:13px;min-height:27px;}}
            QLineEdit:focus,QComboBox:focus{{border:2px solid {accent};}}
            QPushButton{{min-height:42px;border-radius:9px;padding:0 22px;font-weight:700;}}
            QPushButton#save{{background:{accent};color:white;border:none;}}
            QPushButton#cancel{{background:{field_bg};color:{fg};border:1px solid {border};}}''')
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 25, 30, 25)
        root.setSpacing(12)
        heading = QLabel('Register Salary')
        heading.setObjectName('heading')
        root.addWidget(heading)
        subtitle = QLabel('Enter amounts and the actual effective date. Existing records are preserved.')
        subtitle.setObjectName('subtitle')
        root.addWidget(subtitle)
        grid = QGridLayout()
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(12)
        fields = ('employee_id', 'basic_salary', 'allowances', 'bonus', 'effective_date')
        for index, field in enumerate(fields):
            if field == 'employee_id':
                widget = QComboBox()
                for employee in employee_service.get_all_employees():
                    widget.addItem(f"{employee['full_name']} ({employee['employee_id']})", employee['employee_id'])
            else:
                widget = QLineEdit()
                if field == 'effective_date':
                    widget.setPlaceholderText('YYYY-MM-DD')
                elif field in ('allowances', 'bonus'):
                    widget.setText('0.00')
                else:
                    widget.setPlaceholderText('Amount, e.g. 500000.00')
            self.inputs[field] = widget
            self._order.append(widget)
            widget.installEventFilter(self)
            row, col = divmod(index, 2)
            grid.addWidget(QLabel(field.replace('_', ' ').title() + ':'), row * 2, col)
            grid.addWidget(widget, row * 2 + 1, col)
        root.addLayout(grid)
        root.addStretch()
        actions = QHBoxLayout()
        actions.addStretch()
        cancel = QPushButton('Cancel')
        cancel.setObjectName('cancel')
        cancel.clicked.connect(self.reject)
        save = QPushButton('Save Salary')
        save.setObjectName('save')
        save.setAutoDefault(False)
        save.setDefault(False)
        save.clicked.connect(self._try_save)
        actions.addWidget(cancel)
        actions.addWidget(save)
        root.addLayout(actions)

    def values(self):
        return {field: widget.currentData() if isinstance(widget, QComboBox)
                else widget.text().strip() for field, widget in self.inputs.items()}

    def _try_save(self):
        try:
            self.on_save(self.values())
        except Exception as exc:
            message = str(exc)
            QMessageBox.warning(self, 'Please correct the information', message)
            lookup = {'basic salary':'basic_salary', 'allowances':'allowances',
                      'bonus':'bonus', 'effective date':'effective_date',
                      'employee':'employee_id'}
            for keyword, field in lookup.items():
                if keyword in message.lower():
                    self.inputs[field].setFocus()
                    if isinstance(self.inputs[field], QLineEdit):
                        self.inputs[field].selectAll()
                    break
            return
        self.accept()

    def eventFilter(self, watched, event):
        if watched in self._order and event.type() == QEvent.Type.KeyPress:
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                index = self._order.index(watched)
                if index < len(self._order) - 1:
                    self._order[index + 1].setFocus()
                return True
        return super().eventFilter(watched, event)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            event.accept()
            return
        super().keyPressEvent(event)


class SalariesPage(QWidget):
    def __init__(self, salary_service, employee_service):
        super().__init__()
        self.service = salary_service
        self.employees = employee_service
        self.accent, self.dark = '#467B62', False
        root = QVBoxLayout(self)
        root.setContentsMargins(25, 25, 25, 25)
        root.setSpacing(16)
        heading = QLabel('Salaries Management')
        heading.setObjectName('pageTitle')
        root.addWidget(heading)
        bar = QHBoxLayout()
        bar.setSpacing(8)
        self.search = QLineEdit()
        self.search.setPlaceholderText('Search salary records...')
        self.search.setMinimumHeight(44)
        self.search.textChanged.connect(self.filter_rows)
        bar.addWidget(self.search, 1)
        self.buttons = {}
        actions = [('Register Salary', 'add', self.register_salary),
                   ('Salary History', 'history', self.salary_history),
                   ('Current Salary', 'current', self.current_salary),
                   ('Future Salaries', 'future', self.future_salaries),
                   ('Refresh', 'refresh', self.refresh),
                   ('Export Excel', 'export', self.export_excel),
                   ('Print', 'print', self.print_rows)]
        icons = {'add':QStyle.StandardPixmap.SP_FileDialogNewFolder,
                 'history':QStyle.StandardPixmap.SP_FileDialogDetailedView,
                 'current':QStyle.StandardPixmap.SP_DialogApplyButton,
                 'future':QStyle.StandardPixmap.SP_ArrowForward,
                 'refresh':QStyle.StandardPixmap.SP_BrowserReload,
                 'export':QStyle.StandardPixmap.SP_DialogSaveButton,
                 'print':QStyle.StandardPixmap.SP_FileIcon}
        for label, key, callback in actions:
            button = QPushButton(label)
            button.setMinimumHeight(44)
            button.setMinimumWidth(100)
            button.setIcon(self.style().standardIcon(icons[key]))
            button.setIconSize(QSize(18, 18))
            button.clicked.connect(callback)
            self.buttons[key] = button
            bar.addWidget(button)
        root.addLayout(bar)
        self.table = QTableWidget(0, len(COLUMNS))
        self.table.setHorizontalHeaderLabels(HEADERS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.table.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        for index, width in enumerate((185, 190, 160, 155, 145, 155, 190)):
            self.table.setColumnWidth(index, width)
        root.addWidget(self.table)
        self.set_theme(self.accent, self.dark)
        self.refresh()

    def set_permissions(self, actor):
        self._rbac_actor = actor
        can_view = PermissionService.allowed(actor, 'salaries.view')
        can_manage = PermissionService.allowed(actor, 'salaries.manage')
        for key, button in self.buttons.items():
            button.setEnabled(can_manage if key == 'add' else can_view)
        self.search.setEnabled(can_view)
        self.table.setEnabled(can_view)
        if not can_view:
            self.table.setRowCount(0)

    def _rbac_check(self, permission):
        actor = getattr(self, '_rbac_actor', get_actor())
        if PermissionService.allowed(actor, permission):
            return True
        QMessageBox.warning(self, 'Access denied', 'Permission denied: ' + permission)
        return False

    def set_theme(self, accent, dark=False):
        self.accent, self.dark = accent, dark
        bg = '#263445' if dark else '#FFFFFF'
        fg = '#F1F5F9' if dark else '#334155'
        border = '#526174' if dark else '#D8E1EA'
        self.search.setStyleSheet(f'background:{bg};color:{fg};border:1px solid {border};border-radius:10px;padding:0 12px;')
        colors = {'add':'#467B62','history':'#537B9A','current':'#467B62',
                  'future':'#537B9A','refresh':bg,'export':'#467B62','print':bg}
        for key, button in self.buttons.items():
            color = colors[key]
            text = fg if key in ('refresh', 'print') else '#FFFFFF'
            button.setStyleSheet(f'QPushButton{{background:{color};color:{text};border:1px solid {border};border-radius:10px;padding:0 12px;font-weight:600;}} QPushButton:hover{{border:2px solid {accent};}}')

    def _show_records(self, records):
        self.table.setRowCount(len(records))
        for r, record in enumerate(records):
            for c, field in enumerate(COLUMNS):
                value = record[field]
                if field in ('basic_salary', 'allowances', 'bonus') and value is not None:
                    display = f'{float(value):,.2f}'
                else:
                    display = str(value) if value is not None else ''
                item = QTableWidgetItem(display)
                item.setToolTip(display)
                self.table.setItem(r, c, item)
        self.filter_rows(self.search.text())

    def refresh(self):
        if not self._rbac_check('salaries.view'):
            return
        try:
            self._show_records(self.service.get_all_salaries())
        except Exception as exc:
            QMessageBox.warning(self, 'Load failed', str(exc))

    def filter_rows(self, query):
        needle = query.strip().casefold()
        for r in range(self.table.rowCount()):
            self.table.setRowHidden(r, bool(needle) and not any(
                needle in (self.table.item(r, c).text().casefold() if self.table.item(r, c) else '')
                for c in range(self.table.columnCount())))

    def _selected_employee(self):
        r = self.table.currentRow()
        if r < 0 or self.table.isRowHidden(r):
            QMessageBox.information(self, 'Selection required', 'Select a salary record for the employee first.')
            return None
        return self.table.item(r, 1).text()

    def register_salary(self):
        if not self._rbac_check('salaries.manage'):
            return
        try:
            def save(values):
                amounts = {}
                for field in ('basic_salary', 'allowances', 'bonus'):
                    try:
                        amounts[field] = float(values[field].replace(',', ''))
                    except (ValueError, AttributeError):
                        raise ValueError(f'{field.replace("_", " ")} must be numeric.')
                salary = Salary(salary_id='', employee_id=values['employee_id'],
                                effective_date=values['effective_date'], **amounts)
                self.service.register_salary(salary)
            dialog = SalaryDialog(self.employees, self, on_save=save,
                                  accent=self.accent, dark=self.dark)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self.refresh()
        except Exception as exc:
            QMessageBox.warning(self, 'Registration failed', str(exc))

    def salary_history(self):
        if not self._rbac_check('salaries.view'):
            return
        employee_id = self._selected_employee()
        if not employee_id:
            return
        try:
            self._show_records(self.service.get_salary_history(employee_id))
        except Exception as exc:
            QMessageBox.warning(self, 'History failed', str(exc))

    def current_salary(self):
        if not self._rbac_check('salaries.view'):
            return
        employee_id = self._selected_employee()
        if not employee_id:
            return
        try:
            record = self.service.get_current_salary(employee_id)
            self._show_records([record] if record else [])
        except Exception as exc:
            QMessageBox.warning(self, 'Current salary failed', str(exc))

    def future_salaries(self):
        if not self._rbac_check('salaries.view'):
            return
        employee_id = self._selected_employee()
        if not employee_id:
            return
        try:
            self._show_records(self.service.get_future_salaries(employee_id))
        except Exception as exc:
            QMessageBox.warning(self, 'Future salaries failed', str(exc))

    def _visible_rows(self):
        return [[self.table.item(r, c).text() if self.table.item(r, c) else ''
                 for c in range(self.table.columnCount())]
                for r in range(self.table.rowCount()) if not self.table.isRowHidden(r)]

    def export_excel(self):
        if not self._rbac_check('salaries.view'):
            return
        path, _ = QFileDialog.getSaveFileName(self, 'Export Salaries', 'salaries.xlsx', 'Excel Workbook (*.xlsx)')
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
            sheet.title = 'Salaries'
            sheet.append(HEADERS)
            for row in self._visible_rows():
                sheet.append(["'" + value if value.startswith(('=', '+', '-', '@')) else value for value in row])
            for cell in sheet[1]:
                cell.fill = PatternFill('solid', fgColor='385B4B')
                cell.font = Font(color='FFFFFF', bold=True)
            sheet.freeze_panes = 'A2'
            sheet.auto_filter.ref = sheet.dimensions
            for c, title in enumerate(HEADERS, 1):
                sheet.column_dimensions[get_column_letter(c)].width = min(max(len(title) + 4, 18), 32)
            book.save(path)
            QMessageBox.information(self, 'Export complete', 'Salary records exported.')
        except Exception as exc:
            QMessageBox.warning(self, 'Export failed', str(exc))

    def print_rows(self):
        if not self._rbac_check('salaries.view'):
            return
        rows = self._visible_rows()
        if not rows:
            QMessageBox.information(self, 'Print', 'No visible salary records.')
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
                    '</style></head><body><h2>Salary Records</h2><table><tr>' + header + '</tr>' + body + '</table></body></html>')
        try:
            doc.print_(printer)
        except Exception as exc:
            QMessageBox.warning(self, 'Print failed', str(exc))
