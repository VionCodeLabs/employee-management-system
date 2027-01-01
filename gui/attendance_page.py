from services.permission_service import PermissionService
from services.session_context import get_actor
"""Attendance Management GUI using existing AttendanceService."""
from html import escape
from PySide6.QtCore import Qt, QEvent, QSize
from PySide6.QtGui import QTextDocument
from PySide6.QtPrintSupport import QPrinter, QPrintDialog
from PySide6.QtWidgets import (QWidget, QDialog, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QComboBox, QTextEdit, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QAbstractItemView, QMessageBox, QFileDialog, QStyle)
from models.attendance import Attendance

FIELDS = ('employee_id', 'attendance_date', 'status', 'check_in', 'check_out', 'remarks')
COLUMNS = ('attendance_id', 'employee_id', 'attendance_date', 'check_in',
           'check_out', 'status', 'remarks', 'created_at')
HEADERS = ('Attendance ID', 'Employee ID', 'Attendance Date', 'Check In',
           'Check Out', 'Status', 'Remarks', 'Created At')
STATUSES = ('PRESENT', 'ABSENT', 'PERMISSION', 'LATE', 'HALF-DAY', 'ON LEAVE')


class AttendanceDialog(QDialog):
    def __init__(self, employee_service, parent=None, values=None, on_save=None,
                 accent='#467B62', dark=False):
        super().__init__(parent)
        self.on_save = on_save
        self.inputs = {}
        self._order = []
        self.setWindowTitle('Attendance Details')
        self.resize(670, 560)
        self.setMinimumWidth(590)
        self.setModal(True)
        bg = '#1E293B' if dark else '#FFFFFF'
        fg = '#F1F5F9' if dark else '#243247'
        muted = '#CBD5E1' if dark else '#64748B'
        field_bg = '#27364A' if dark else '#F8FAFC'
        border = '#475569' if dark else '#D8E1EA'
        self.setStyleSheet(f'''QDialog{{background:{bg};}}
            QLabel{{color:{fg};font-size:12px;font-weight:600;}}
            QLabel#heading{{font-size:23px;font-weight:700;}}
            QLabel#subtitle{{font-size:12px;color:{muted};font-weight:400;}}
            QLineEdit,QComboBox,QTextEdit{{background:{field_bg};color:{fg};border:1px solid {border};
                border-radius:9px;padding:9px;font-size:13px;min-height:27px;}}
            QLineEdit:focus,QComboBox:focus,QTextEdit:focus{{border:2px solid {accent};}}
            QPushButton{{min-height:42px;border-radius:9px;padding:0 22px;font-weight:700;}}
            QPushButton#save{{background:{accent};color:white;border:none;}}
            QPushButton#cancel{{background:{field_bg};color:{fg};border:1px solid {border};}}''')
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 25, 30, 25)
        root.setSpacing(12)
        heading = QLabel('Edit Attendance' if values else 'Record Attendance')
        heading.setObjectName('heading')
        root.addWidget(heading)
        subtitle = QLabel('Enter attendance details. Save only after validation succeeds.')
        subtitle.setObjectName('subtitle')
        root.addWidget(subtitle)
        grid = QGridLayout()
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(12)
        for index, field in enumerate(FIELDS):
            if field == 'employee_id':
                widget = QComboBox()
                for employee in employee_service.get_all_employees():
                    widget.addItem(f"{employee['full_name']} ({employee['employee_id']})", employee['employee_id'])
            elif field == 'status':
                widget = QComboBox()
                widget.addItems(STATUSES)
            elif field == 'remarks':
                widget = QTextEdit()
                widget.setFixedHeight(78)
            else:
                widget = QLineEdit()
                widget.setPlaceholderText('YYYY-MM-DD' if field == 'attendance_date'
                                          else 'HH:MM (optional)' if field in ('check_in','check_out') else '')
            if values:
                val = str(values.get(field) or '')
                if isinstance(widget, QComboBox):
                    pos = widget.findData(val) if field == 'employee_id' else widget.findText(val)
                    if pos >= 0:
                        widget.setCurrentIndex(pos)
                elif isinstance(widget, QTextEdit):
                    widget.setPlainText(val)
                else:
                    widget.setText(val)
            if values and field in ('employee_id', 'attendance_date'):
                widget.setEnabled(False)
            self.inputs[field] = widget
            self._order.append(widget)
            widget.installEventFilter(self)
            label = QLabel(field.replace('_', ' ').title() + ':')
            row, col = divmod(index, 2)
            grid.addWidget(label, row * 2, col)
            grid.addWidget(widget, row * 2 + 1, col)
        root.addLayout(grid)
        root.addStretch()
        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton('Cancel')
        cancel.setObjectName('cancel')
        cancel.clicked.connect(self.reject)
        save = QPushButton('Save Attendance')
        save.setObjectName('save')
        save.setAutoDefault(False)
        save.setDefault(False)
        save.clicked.connect(self._try_save)
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        root.addLayout(buttons)

    def values(self):
        result = {}
        for field, widget in self.inputs.items():
            if isinstance(widget, QComboBox):
                value = widget.currentData() if field == 'employee_id' else widget.currentText()
            elif isinstance(widget, QTextEdit):
                value = widget.toPlainText().strip()
            else:
                value = widget.text().strip()
            result[field] = value or None if field in ('check_in', 'check_out', 'remarks') else value
        return result

    def _try_save(self):
        try:
            self.on_save(self.values())
        except Exception as exc:
            message = str(exc)
            QMessageBox.warning(self, 'Please correct the information', message)
            lookup = {'check-in': 'check_in', 'check-out': 'check_out',
                      'date': 'attendance_date', 'employee': 'employee_id',
                      'status': 'status', 'remarks': 'remarks'}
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
                i = self._order.index(watched)
                for widget in self._order[i + 1:]:
                    if widget.isEnabled():
                        widget.setFocus()
                        break
                return True
        return super().eventFilter(watched, event)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            event.accept()
            return
        super().keyPressEvent(event)


class AttendancePage(QWidget):
    def __init__(self, attendance_service, employee_service, on_changed=None):
        super().__init__()
        self.service = attendance_service
        self.employees = employee_service
        self.on_changed = on_changed
        self.accent, self.dark = '#467B62', False
        root = QVBoxLayout(self)
        root.setContentsMargins(25, 25, 25, 25)
        root.setSpacing(16)
        title = QLabel('Attendance Management')
        title.setObjectName('pageTitle')
        root.addWidget(title)
        bar = QHBoxLayout()
        bar.setSpacing(8)
        self.search = QLineEdit()
        self.search.setPlaceholderText('Search attendance...')
        self.search.setMinimumHeight(44)
        self.search.textChanged.connect(self.filter_rows)
        bar.addWidget(self.search, 1)
        self.buttons = {}
        actions = [('Record Attendance', 'add', self.add_attendance),
                   ('Edit Selected', 'edit', self.edit_attendance),
                   ('Refresh', 'refresh', self.refresh),
                   ('Export Excel', 'export', self.export_excel),
                   ('Print', 'print', self.print_rows)]
        icons = {'add': QStyle.StandardPixmap.SP_FileDialogNewFolder,
                 'edit': QStyle.StandardPixmap.SP_FileDialogDetailedView,
                 'refresh': QStyle.StandardPixmap.SP_BrowserReload,
                 'export': QStyle.StandardPixmap.SP_DialogSaveButton,
                 'print': QStyle.StandardPixmap.SP_FileIcon}
        for label, key, callback in actions:
            button = QPushButton(label)
            button.setMinimumHeight(44)
            button.setMinimumWidth(105)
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
        for index, width in enumerate((180, 180, 150, 120, 120, 140, 270, 180)):
            self.table.setColumnWidth(index, width)
        root.addWidget(self.table)
        self.set_theme(self.accent, self.dark)
        self.refresh()

    def set_permissions(self, actor):
        self._permission_actor = actor
        can_manage = PermissionService.allowed(actor, "attendance.manage")
        can_view = PermissionService.allowed(actor, "attendance.view")
        for key in ('add', 'edit'):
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
        colors = {'add':'#467B62','edit':'#537B9A','refresh':bg,'export':'#467B62','print':bg}
        for key, button in self.buttons.items():
            color = colors[key]
            text = fg if key in ('refresh', 'print') else '#FFFFFF'
            button.setStyleSheet(f'QPushButton{{background:{color};color:{text};border:1px solid {border};border-radius:10px;padding:0 12px;font-weight:600;}} QPushButton:hover{{border:2px solid {accent};}}')

    def refresh(self):
        try:
            records = self.service.get_all_attendances()
            self.table.setRowCount(len(records))
            for r, record in enumerate(records):
                for c, field in enumerate(COLUMNS):
                    val = str(record[field] or '')
                    item = QTableWidgetItem(val)
                    item.setToolTip(val)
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
            QMessageBox.information(self, 'Selection required', 'Select an attendance record first.')
            return None
        return self.table.item(r, 0).text()

    def _model(self, values):
        return Attendance(attendance_id='', **values)

    def _changed(self):
        self.refresh()
        if self.on_changed:
            self.on_changed()

    def add_attendance(self):
        if not self._check_permission("attendance.manage"):
            return
        try:
            def save(values):
                self.service.record_attendance(self._model(values))
            dialog = AttendanceDialog(self.employees, self, on_save=save,
                                      accent=self.accent, dark=self.dark)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self._changed()
        except Exception as exc:
            QMessageBox.warning(self, 'Registration failed', str(exc))

    def edit_attendance(self):
        if not self._check_permission("attendance.manage"):
            return
        attendance_id = self._selected_id()
        if not attendance_id:
            return
        try:
            record = self.service.get_attendance(attendance_id)
            if record is None:
                raise ValueError('Attendance not found')
            def save(values):
                self.service.update_attendance(attendance_id, self._model(values))
            dialog = AttendanceDialog(self.employees, self, dict(record), on_save=save,
                                      accent=self.accent, dark=self.dark)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self._changed()
        except Exception as exc:
            QMessageBox.warning(self, 'Update failed', str(exc))

    def _visible_rows(self):
        return [[self.table.item(r, c).text() if self.table.item(r, c) else ''
                 for c in range(self.table.columnCount())]
                for r in range(self.table.rowCount()) if not self.table.isRowHidden(r)]

    def export_excel(self):
        if not self._check_permission("attendance.view"):
            return
        path, _ = QFileDialog.getSaveFileName(self, 'Export Attendance', 'attendance.xlsx', 'Excel Workbook (*.xlsx)')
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
            sheet.title = 'Attendance'
            sheet.append(HEADERS)
            for row in self._visible_rows():
                sheet.append(["'" + value if value.startswith(('=', '+', '-', '@')) else value for value in row])
            for cell in sheet[1]:
                cell.fill = PatternFill('solid', fgColor='385B4B')
                cell.font = Font(color='FFFFFF', bold=True)
            sheet.freeze_panes = 'A2'
            sheet.auto_filter.ref = sheet.dimensions
            for c, heading in enumerate(HEADERS, 1):
                sheet.column_dimensions[get_column_letter(c)].width = min(max(len(heading)+4, 18), 34)
            book.save(path)
            QMessageBox.information(self, 'Export complete', 'Attendance exported.')
        except Exception as exc:
            QMessageBox.warning(self, 'Export failed', str(exc))

    def print_rows(self):
        if not self._check_permission("attendance.view"):
            return
        rows = self._visible_rows()
        if not rows:
            QMessageBox.information(self, 'Print', 'No visible attendance records.')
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
                    '</style></head><body><h2>Attendance Report</h2><table><tr>' + header + '</tr>' + body + '</table></body></html>')
        try:
            doc.print_(printer)
        except Exception as exc:
            QMessageBox.warning(self, 'Print failed', str(exc))
