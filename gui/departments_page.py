from services.permission_service import PermissionService
from services.session_context import get_actor
"""Modern department management page with a styled modal form."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QDialog, QFrame, QGridLayout, QTextEdit, QAbstractItemView, QStyle, QFileDialog,
)
from PySide6.QtCore import Qt, QEvent, QSize
from PySide6.QtGui import QTextDocument
from PySide6.QtPrintSupport import QPrinter, QPrintDialog
from html import escape
from models.department import Department

FIELDS = ("name", "email", "phone", "location", "description")


class DepartmentDialog(QDialog):
    def __init__(self, parent=None, values=None, on_save=None, accent="#4F8A6D", dark=False):
        super().__init__(parent)
        self.setWindowTitle("Department Details")
        self.setMinimumSize(560, 530)
        self.resize(610, 560)
        self.setModal(True)
        self._accent = accent
        self.on_save = on_save
        bg = "#1E293B" if dark else "#FFFFFF"
        text = "#F1F5F9" if dark else "#243247"
        muted = "#CBD5E1" if dark else "#64748B"
        field_bg = "#27364A" if dark else "#F8FAFC"
        border = "#475569" if dark else "#D8E1EA"
        self.setStyleSheet(f"""
            QDialog {{ background: {bg}; }}
            QLabel#dialogHeading {{ color: {text}; font-size: 23px; font-weight: 700; }}
            QLabel#dialogSubheading {{ color: {muted}; font-size: 12px; }}
            QLabel#fieldLabel {{ color: {text}; font-size: 12px; font-weight: 600; }}
            QLineEdit, QTextEdit {{
                background: {field_bg}; color: {text}; border: 1px solid {border};
                border-radius: 9px; padding: 10px; font-size: 13px;
            }}
            QLineEdit:focus, QTextEdit:focus {{ border: 2px solid {accent}; }}
            QPushButton#saveButton {{ background: {accent}; color: white;
                border: none; border-radius: 9px; padding: 12px 24px; font-weight: 700; }}
            QPushButton#cancelButton {{ background: {field_bg}; color: {text};
                border: 1px solid {border}; border-radius: 9px; padding: 12px 24px; }}
        """)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(30, 26, 30, 26)
        outer.setSpacing(16)
        heading = QLabel("Department details")
        heading.setObjectName("dialogHeading")
        outer.addWidget(heading)
        subheading = QLabel("Enter the department information below.")
        subheading.setObjectName("dialogSubheading")
        outer.addWidget(subheading)
        outer.addSpacing(8)
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(14)
        self.inputs = {}
        field_labels = {
            "name": "Department name *", "email": "Email address *",
            "phone": "Phone number *", "location": "Location *",
            "description": "Description (optional)",
        }
        for index, field in enumerate(FIELDS):
            label = QLabel(field_labels[field])
            label.setObjectName("fieldLabel")
            if field == "description":
                edit = QTextEdit()
                edit.setFixedHeight(86)
                edit.setPlainText(str((values or {}).get(field) or ""))
                grid.addWidget(label, 4, 0, 1, 2)
                grid.addWidget(edit, 5, 0, 1, 2)
            else:
                edit = QLineEdit()
                edit.setMinimumHeight(42)
                edit.setText(str((values or {}).get(field) or ""))
                edit.setPlaceholderText(field_labels[field].replace(" *", ""))
                row, col = divmod(index, 2)
                grid.addWidget(label, row * 2, col)
                grid.addWidget(edit, row * 2 + 1, col)
            self.inputs[field] = edit
        # Enter advances through fields; saving requires an explicit click.
        self._field_order = [self.inputs[key] for key in FIELDS]
        for widget in self._field_order:
            widget.installEventFilter(self)
        self.setTabOrder(self._field_order[0], self._field_order[1])
        for first, second in zip(self._field_order[1:], self._field_order[2:]):
            self.setTabOrder(first, second)
        outer.addLayout(grid)
        outer.addStretch()
        actions = QHBoxLayout()
        actions.addStretch()
        cancel = QPushButton("Cancel")
        cancel.setObjectName("cancelButton")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Save Department")
        save.setObjectName("saveButton")
        save.clicked.connect(self._try_save)
        save.setAutoDefault(False)
        save.setDefault(False)
        actions.addWidget(cancel)
        actions.addWidget(save)
        outer.addLayout(actions)

    def _try_save(self):
        if self.on_save is None:
            return
        try:
            self.on_save(self.values())
        except Exception as exc:
            message = str(exc)
            QMessageBox.warning(self, "Please correct the information", message)
            keywords = {"email": "email", "phone": "phone", "name": "name",
                        "location": "location", "description": "description"}
            for keyword, field in keywords.items():
                if keyword in message.lower():
                    widget = self.inputs[field]
                    widget.setFocus()
                    if isinstance(widget, QLineEdit):
                        widget.selectAll()
                    break
            return
        self.accept()

    def eventFilter(self, watched, event):
        if watched in self._field_order and event.type() == QEvent.Type.KeyPress:
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                index = self._field_order.index(watched)
                if index < len(self._field_order) - 1:
                    self._field_order[index + 1].setFocus()
                else:
                    watched.clearFocus()
                return True
        return super().eventFilter(watched, event)

    def keyPressEvent(self, event):
        # Prevent QDialog from accepting on Enter outside the fields.
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            event.accept()
            return
        super().keyPressEvent(event)

    def values(self):
        result = {}
        for field, widget in self.inputs.items():
            result[field] = (
                widget.toPlainText().strip() if isinstance(widget, QTextEdit)
                else widget.text().strip()
            )
        return result


class DepartmentsPage(QWidget):
    def __init__(self, department_service, on_changed=None):
        super().__init__()
        self.service = department_service
        self.on_changed = on_changed
        self.accent = "#4F8A6D"
        self.dark = False
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(16)
        title = QLabel("Departments Management")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        toolbar = QHBoxLayout()
        toolbar.setSpacing(10)
        self.search = QLineEdit()
        self.search.setObjectName("departmentSearch")
        self.search.setMinimumHeight(44)
        self.search.setMinimumWidth(180)
        self.search.setPlaceholderText("Search departments...")
        self.search.textChanged.connect(self.filter_rows)
        toolbar.addWidget(self.search, 1)
        self.action_buttons = {}
        for label, key, callback in (
            ("Add Department", "add", self.add_department),
            ("Edit Selected", "edit", self.edit_department),
            ("Delete Selected", "delete", self.delete_department),
            ("Refresh", "refresh", self.refresh),
            ("Export Excel", "export", self.export_excel),
            ("Print", "print", self.print_departments),
        ):
            button = QPushButton(label)
            button.setObjectName("departmentAction")
            icon_types = {
                "add": QStyle.StandardPixmap.SP_FileDialogNewFolder,
                "edit": QStyle.StandardPixmap.SP_FileDialogDetailedView,
                "delete": QStyle.StandardPixmap.SP_TrashIcon,
                "refresh": QStyle.StandardPixmap.SP_BrowserReload,
                "export": QStyle.StandardPixmap.SP_DialogSaveButton,
                "print": QStyle.StandardPixmap.SP_FileIcon,
            }
            button.setIcon(self.style().standardIcon(icon_types[key]))
            button.setIconSize(QSize(18, 18))
            button.setProperty("actionKind", key)
            button.setMinimumHeight(44)
            button.setMinimumWidth(105 if key != "add" else 145)
            button.clicked.connect(callback)
            self.action_buttons[key] = button
            toolbar.addWidget(button)
        layout.addLayout(toolbar)
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["Department ID", "Name", "Email", "Phone", "Location", "Description"]
        )
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        self.refresh()
        self.set_theme(self.accent, self.dark)

    def set_permissions(self, actor):
        self._permission_actor = actor
        can_manage = PermissionService.allowed(actor, "departments.manage")
        can_view = PermissionService.allowed(actor, "departments.view")
        for key in ('add', 'edit', 'delete'):
            self.action_buttons[key].setEnabled(can_manage)
        for key in ('export', 'print', 'refresh'):
            self.action_buttons[key].setEnabled(can_view)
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
        self.accent = accent
        self.dark = dark
        bg = "#263445" if dark else "#FFFFFF"
        foreground = "#F1F5F9" if dark else "#334155"
        border = "#526174" if dark else "#D8E1EA"
        colors = {
            "add": ("#467B62", "#FFFFFF"),
            "edit": ("#537B9A", "#FFFFFF"),
            "delete": ("#AC6464", "#FFFFFF"),
            "refresh": (bg, foreground),
            "export": ("#467B62", "#FFFFFF"),
            "print": (bg, foreground),
        }
        self.search.setStyleSheet(f"""
            QLineEdit#departmentSearch {{ background: {bg}; color: {foreground};
                border: 1px solid {border}; border-radius: 10px;
                padding: 0 14px; font-size: 13px; }}
            QLineEdit#departmentSearch:focus {{ border: 2px solid {accent}; }}
        """)
        for key, button in self.action_buttons.items():
            background, text = colors[key]
            button.setStyleSheet(f"""
                QPushButton {{ background: {background}; color: {text};
                    border: 1px solid {border if key == 'refresh' else background};
                    border-radius: 10px; padding: 0 16px;
                    font-size: 13px; font-weight: 600; }}
                QPushButton:hover {{ border: 2px solid {accent}; }}
                QPushButton:pressed {{ padding-top: 2px; }}
            """)

    def _visible_data(self):
        headers = [self.table.horizontalHeaderItem(col).text()
                   for col in range(self.table.columnCount())]
        rows = []
        for row in range(self.table.rowCount()):
            if not self.table.isRowHidden(row):
                rows.append([self.table.item(row, col).text()
                             if self.table.item(row, col) else ""
                             for col in range(self.table.columnCount())])
        return headers, rows

    def export_excel(self):
        if not self._check_permission("departments.view"):
            return
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment
            from openpyxl.utils import get_column_letter
        except ImportError:
            QMessageBox.warning(self, "Excel export", "Install openpyxl: pip install openpyxl")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Departments", "departments.xlsx", "Excel Workbook (*.xlsx)")
        if not path:
            return
        if not path.lower().endswith(".xlsx"):
            path += ".xlsx"
        headers, rows = self._visible_data()
        try:
            book = Workbook()
            sheet = book.active
            sheet.title = "Departments"
            sheet.append(headers)
            for row in rows:
                # Preserve user text, preventing spreadsheet formula injection.
                sheet.append(["'" + value if value.startswith(("=", "+", "-", "@"))
                              else value for value in row])
            for cell in sheet[1]:
                cell.fill = PatternFill("solid", fgColor="385B4B")
                cell.font = Font(color="FFFFFF", bold=True)
                cell.alignment = Alignment(vertical="center")
            sheet.row_dimensions[1].height = 26
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            for col, heading in enumerate(headers, 1):
                width = max(len(heading), *(len(row[col - 1]) for row in rows)) if rows else len(heading)
                sheet.column_dimensions[get_column_letter(col)].width = min(max(width + 3, 15), 45)
            book.save(path)
            QMessageBox.information(self, "Excel export", f"Exported {len(rows)} departments.")
        except Exception as exc:
            QMessageBox.warning(self, "Export failed", str(exc))

    def print_departments(self):
        if not self._check_permission("departments.view"):
            return
        headers, rows = self._visible_data()
        if not rows:
            QMessageBox.information(self, "Print", "No visible departments to print.")
            return
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        dialog = QPrintDialog(printer, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        header_html = "".join(f"<th>{escape(value)}</th>" for value in headers)
        rows_html = "".join("<tr>" + "".join(f"<td>{escape(value)}</td>" for value in row)
                            + "</tr>" for row in rows)
        html = ("<html><head><style>body{font-family:sans-serif;color:#253247}"
                "h2{color:#385B4B}table{border-collapse:collapse;width:100%;font-size:9pt}"
                "th{background:#385B4B;color:white}th,td{border:1px solid #CBD5E1;padding:6px}"
                "</style></head><body><h2>Departments Report</h2><table><thead><tr>"
                + header_html + "</tr></thead><tbody>" + rows_html + "</tbody></table></body></html>")
        document = QTextDocument(self)
        document.setHtml(html)
        try:
            document.print_(printer)
        except Exception as exc:
            QMessageBox.warning(self, "Print failed", str(exc))

    def _selected(self):
        row = self.table.currentRow()
        if row < 0 or self.table.isRowHidden(row):
            QMessageBox.information(self, "Selection required", "Select a department first.")
            return None
        item = self.table.item(row, 0)
        return item.text() if item else None

    def refresh(self):
        try:
            records = self.service.get_all_departments()
        except Exception as exc:
            QMessageBox.warning(self, "Load failed", str(exc))
            return
        self.table.setRowCount(len(records))
        columns = ("department_id",) + FIELDS
        for row_index, record in enumerate(records):
            for col_index, field in enumerate(columns):
                value = record[field]
                if value is not None and field in ("name", "location"):
                    value = str(value).title()
                self.table.setItem(row_index, col_index,
                                   QTableWidgetItem(str(value) if value is not None else ""))
        self.filter_rows(self.search.text())

    def filter_rows(self, text):
        query = text.casefold().strip()
        for row in range(self.table.rowCount()):
            values = [self.table.item(row, col).text().casefold()
                      for col in range(self.table.columnCount())]
            self.table.setRowHidden(row, bool(query) and not any(query in v for v in values))

    @staticmethod
    def _model(values, department_id=""):
        values = dict(values)
        for field in ("name", "location"):
            values[field] = " ".join(values[field].split()).title()
        description = values["description"].strip()
        values["description"] = description[:1].upper() + description[1:]
        return Department(department_id=department_id, **values)

    def _changed(self):
        self.refresh()
        if self.on_changed is not None:
            self.on_changed()

    def add_department(self):
        if not self._check_permission("departments.manage"):
            return
        try:
            def save(values):
                self.service.register_department(self._model(values))
            dialog = DepartmentDialog(self, on_save=save,
                                      accent=self.accent, dark=self.dark)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self._changed()
        except Exception as exc:
            QMessageBox.warning(self, "Registration failed", str(exc))

    def edit_department(self):
        if not self._check_permission("departments.manage"):
            return
        department_id = self._selected()
        if department_id is None:
            return
        try:
            record = self.service.get_department(department_id)
            if record is None:
                raise ValueError("Department not found")
            def save(values):
                self.service.update_department(
                    department_id, self._model(values, department_id))
            dialog = DepartmentDialog(self, dict(record), on_save=save,
                                      accent=self.accent, dark=self.dark)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self._changed()
        except Exception as exc:
            QMessageBox.warning(self, "Update failed", str(exc))

    def delete_department(self):
        if not self._check_permission("departments.manage"):
            return
        department_id = self._selected()
        if department_id is None:
            return
        reply = QMessageBox.question(
            self, "Confirm deletion", f"Delete department {department_id}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        try:
            self.service.delete_department(department_id)
            self._changed()
        except Exception as exc:
            QMessageBox.warning(self, "Deletion failed", str(exc))
