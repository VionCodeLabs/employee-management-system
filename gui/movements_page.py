from services.permission_service import PermissionService
from services.session_context import get_actor
"""Movement management GUI wired to existing MovementService."""
from datetime import datetime
from html import escape
from PySide6.QtCore import Qt, QEvent, QSize
from PySide6.QtGui import QTextDocument
from PySide6.QtPrintSupport import QPrinter, QPrintDialog
from PySide6.QtWidgets import (QWidget, QDialog, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QComboBox, QTextEdit, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QAbstractItemView, QMessageBox, QFileDialog, QStyle)
from models.movement import Movement

FIELDS = ('employee_id', 'movement_type', 'destination', 'purpose',
          'departure_time', 'recorded_by', 'remarks')
COLUMNS = ('movement_id', 'employee_id', 'movement_type', 'destination',
           'purpose', 'departure_time', 'return_time', 'approval_status',
           'authorized_by', 'approved_at', 'recorded_by', 'remarks', 'created_at', 'updated_at')
HEADERS = ('Movement ID', 'Employee ID', 'Type', 'Destination', 'Purpose',
           'Departure', 'Return', 'Approval', 'Authorized By', 'Approved At',
           'Recorded By', 'Remarks', 'Created At', 'Updated At')
TYPES = ('OFFICIAL_DUTY', 'PERSONAL_PERMISSION', 'BREAK', 'OTHER')


def timestamp_now():
    return datetime.now().astimezone().isoformat(timespec='seconds')


class MovementDialog(QDialog):
    def __init__(self, employee_service, parent=None, on_save=None, accent='#467B62', dark=False,
                 mode='record', movement=None, decision=None):
        super().__init__(parent)
        self.on_save = on_save
        self.inputs = {}
        self._order = []
        self.mode = mode
        self.setModal(True)
        self.setWindowTitle('Movement Details')
        self.resize(690, 610 if mode == 'record' else 390)
        self.setMinimumWidth(590)
        bg = '#1E293B' if dark else '#FFFFFF'
        fg = '#F1F5F9' if dark else '#243247'
        field_bg = '#27364A' if dark else '#F8FAFC'
        border = '#475569' if dark else '#D8E1EA'
        self.setStyleSheet(f'''QDialog{{background:{bg};}}
            QLabel{{color:{fg};font-size:12px;font-weight:600;}}
            QLabel#heading{{font-size:23px;font-weight:700;}}
            QLineEdit,QComboBox,QTextEdit{{background:{field_bg};color:{fg};border:1px solid {border};
                border-radius:9px;padding:9px;font-size:13px;min-height:27px;}}
            QLineEdit:focus,QComboBox:focus,QTextEdit:focus{{border:2px solid {accent};}}
            QPushButton{{min-height:42px;border-radius:9px;padding:0 22px;font-weight:700;}}
            QPushButton#save{{background:{accent};color:white;border:none;}}
            QPushButton#cancel{{background:{field_bg};color:{fg};border:1px solid {border};}}''')
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 25, 30, 25)
        root.setSpacing(14)
        if mode == 'record':
            heading_text = 'Record Movement'
        elif mode == 'decide':
            heading_text = f'{decision.title()} Movement'
        else:
            heading_text = 'Record Employee Return'
        heading = QLabel(heading_text)
        heading.setObjectName('heading')
        root.addWidget(heading)
        grid = QGridLayout()
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(12)
        fields = FIELDS if mode == 'record' else ('authorized_by', 'approved_at') if mode == 'decide' else ('return_time',)
        employees = employee_service.get_all_employees()
        for index, field in enumerate(fields):
            if field in ('employee_id', 'recorded_by', 'authorized_by'):
                widget = QComboBox()
                if field == 'authorized_by' and movement:
                    employees = [e for e in employees if e['employee_id'] != movement['employee_id']]
                for employee in employees:
                    widget.addItem(f"{employee['full_name']} ({employee['employee_id']})", employee['employee_id'])
            elif field == 'movement_type':
                widget = QComboBox()
                widget.addItems(TYPES)
            elif field in ('purpose', 'remarks'):
                widget = QTextEdit()
                widget.setFixedHeight(70)
            else:
                widget = QLineEdit()
                if field.endswith('_time') or field == 'approved_at':
                    widget.setPlaceholderText('YYYY-MM-DDTHH:MM:SS+03:00')
                    widget.setText(timestamp_now())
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
        save = QPushButton('Save')
        save.setObjectName('save')
        save.setAutoDefault(False)
        save.setDefault(False)
        save.clicked.connect(self._try_save)
        actions.addWidget(cancel)
        actions.addWidget(save)
        root.addLayout(actions)

    def values(self):
        result = {}
        for field, widget in self.inputs.items():
            if isinstance(widget, QComboBox):
                value = widget.currentData() if field in ('employee_id', 'recorded_by', 'authorized_by') else widget.currentText()
            elif isinstance(widget, QTextEdit):
                value = widget.toPlainText().strip()
            else:
                value = widget.text().strip()
            result[field] = value
        return result

    def _try_save(self):
        try:
            self.on_save(self.values())
        except Exception as exc:
            message = str(exc)
            QMessageBox.warning(self, 'Please correct the information', message)
            lookup = {'departure': 'departure_time', 'return': 'return_time',
                      'approval time': 'approved_at', 'authoriz': 'authorized_by',
                      'recorded by': 'recorded_by', 'destination': 'destination',
                      'purpose': 'purpose', 'movement type': 'movement_type'}
            for keyword, field in lookup.items():
                if keyword in message.lower() and field in self.inputs:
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


class MovementsPage(QWidget):
    def __init__(self, movement_service, employee_service, on_changed=None):
        super().__init__()
        self.service = movement_service
        self.employees = employee_service
        self.on_changed = on_changed
        self.accent, self.dark = '#467B62', False
        root = QVBoxLayout(self)
        root.setContentsMargins(25, 25, 25, 25)
        root.setSpacing(16)
        heading = QLabel('Employee Movements Management')
        heading.setObjectName('pageTitle')
        root.addWidget(heading)
        bar = QHBoxLayout()
        bar.setSpacing(8)
        self.search = QLineEdit()
        self.search.setPlaceholderText('Search movements...')
        self.search.setMinimumHeight(44)
        self.search.textChanged.connect(self.filter_rows)
        bar.addWidget(self.search, 1)
        self.buttons = {}
        actions = [('Record Movement','add',self.add_movement),
                   ('Approve','approve',lambda:self.decide('APPROVED')),
                   ('Reject','reject',lambda:self.decide('REJECTED')),
                   ('Record Return','return',self.record_return),
                   ('Refresh','refresh',self.refresh),
                   ('Export Excel','export',self.export_excel),
                   ('Print','print',self.print_rows)]
        icons = {'add':QStyle.StandardPixmap.SP_FileDialogNewFolder,
                 'approve':QStyle.StandardPixmap.SP_DialogApplyButton,
                 'reject':QStyle.StandardPixmap.SP_DialogCancelButton,
                 'return':QStyle.StandardPixmap.SP_ArrowBack,
                 'refresh':QStyle.StandardPixmap.SP_BrowserReload,
                 'export':QStyle.StandardPixmap.SP_DialogSaveButton,
                 'print':QStyle.StandardPixmap.SP_FileIcon}
        for label, key, callback in actions:
            button = QPushButton(label)
            button.setMinimumHeight(44)
            button.setMinimumWidth(100)
            button.setIcon(self.style().standardIcon(icons[key]))
            button.setIconSize(QSize(18,18))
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
        for index, width in enumerate((180,180,180,190,250,220,220,140,180,220,180,250,180,180)):
            self.table.setColumnWidth(index,width)
        root.addWidget(self.table)
        self.set_theme(self.accent,self.dark)
        self.refresh()

    def set_permissions(self, actor):
        self._permission_actor = actor
        can_manage = PermissionService.allowed(actor, "movements.manage")
        can_view = PermissionService.allowed(actor, "movements.view")
        for key in ('add', 'approve', 'reject', 'return'):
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

    def set_theme(self,accent,dark=False):
        self.accent,self.dark=accent,dark
        bg='#263445' if dark else '#FFFFFF'
        fg='#F1F5F9' if dark else '#334155'
        border='#526174' if dark else '#D8E1EA'
        self.search.setStyleSheet(f'background:{bg};color:{fg};border:1px solid {border};border-radius:10px;padding:0 12px;')
        colors={'add':'#467B62','approve':'#467B62','reject':'#AC6464',
                'return':'#537B9A','refresh':bg,'export':'#467B62','print':bg}
        for key,button in self.buttons.items():
            color=colors[key]
            text=fg if key in ('refresh','print') else '#FFFFFF'
            button.setStyleSheet(f'QPushButton{{background:{color};color:{text};border:1px solid {border};border-radius:10px;padding:0 12px;font-weight:600;}} QPushButton:hover{{border:2px solid {accent};}}')

    def refresh(self):
        try:
            records=self.service.get_all_movements()
            self.table.setRowCount(len(records))
            for r,record in enumerate(records):
                for c,field in enumerate(COLUMNS):
                    val=str(record[field] or '')
                    item=QTableWidgetItem(val)
                    item.setToolTip(val)
                    if field=='approval_status':
                        colors={'APPROVED':'#467B62','PENDING':'#A68B36','REJECTED':'#AC6464'}
                        if val in colors:
                            from PySide6.QtGui import QColor
                            item.setForeground(QColor(colors[val]))
                    self.table.setItem(r,c,item)
            self.filter_rows(self.search.text())
        except Exception as exc:
            QMessageBox.warning(self,'Load failed',str(exc))

    def filter_rows(self,query):
        needle=query.strip().casefold()
        for r in range(self.table.rowCount()):
            self.table.setRowHidden(r,bool(needle) and not any(
                needle in (self.table.item(r,c).text().casefold() if self.table.item(r,c) else '')
                for c in range(self.table.columnCount())))

    def _selected_id(self):
        r=self.table.currentRow()
        if r<0 or self.table.isRowHidden(r):
            QMessageBox.information(self,'Selection required','Select a movement first.')
            return None
        return self.table.item(r,0).text()

    def _changed(self):
        self.refresh()
        if self.on_changed:
            self.on_changed()

    def add_movement(self):
        if not self._check_permission("movements.manage"):
            return
        try:
            def save(values):
                values['destination']=' '.join(values['destination'].split()).title()
                values['purpose']=values['purpose'][:1].upper()+values['purpose'][1:]
                values['remarks']=values['remarks'] or None
                movement=Movement(movement_id='',approval_status='PENDING',**values)
                self.service.record_movement(movement)
            dialog=MovementDialog(self.employees,self,on_save=save,
                                  accent=self.accent,dark=self.dark)
            if dialog.exec()==QDialog.DialogCode.Accepted:
                self._changed()
        except Exception as exc:
            QMessageBox.warning(self,'Registration failed',str(exc))

    def decide(self,status):
        if not self._check_permission("movements.manage"):
            return
        movement_id=self._selected_id()
        if not movement_id:
            return
        try:
            record=self.service.get_movement(movement_id)
            if record is None:
                raise ValueError('Movement not found')
            def save(values):
                self.service.decide_movement(movement_id,status,
                    values['authorized_by'],values['approved_at'])
            dialog=MovementDialog(self.employees,self,on_save=save,
                accent=self.accent,dark=self.dark,mode='decide',movement=record,decision=status)
            if dialog.exec()==QDialog.DialogCode.Accepted:
                self._changed()
        except Exception as exc:
            QMessageBox.warning(self,'Decision failed',str(exc))

    def record_return(self):
        if not self._check_permission("movements.manage"):
            return
        movement_id=self._selected_id()
        if not movement_id:
            return
        try:
            def save(values):
                self.service.record_return(movement_id,values['return_time'])
            dialog=MovementDialog(self.employees,self,on_save=save,
                accent=self.accent,dark=self.dark,mode='return')
            if dialog.exec()==QDialog.DialogCode.Accepted:
                self._changed()
        except Exception as exc:
            QMessageBox.warning(self,'Return failed',str(exc))

    def _visible_rows(self):
        return [[self.table.item(r,c).text() if self.table.item(r,c) else ''
                 for c in range(self.table.columnCount())]
                for r in range(self.table.rowCount()) if not self.table.isRowHidden(r)]

    def export_excel(self):
        if not self._check_permission("movements.view"):
            return
        path,_=QFileDialog.getSaveFileName(self,'Export Movements','movements.xlsx','Excel Workbook (*.xlsx)')
        if not path:
            return
        if not path.lower().endswith('.xlsx'):
            path+='.xlsx'
        try:
            from openpyxl import Workbook
            from openpyxl.styles import PatternFill,Font
            from openpyxl.utils import get_column_letter
            book=Workbook()
            sheet=book.active
            sheet.title='Movements'
            sheet.append(HEADERS)
            for row in self._visible_rows():
                sheet.append(["'"+v if v.startswith(('=','+','-','@')) else v for v in row])
            for cell in sheet[1]:
                cell.fill=PatternFill('solid',fgColor='385B4B')
                cell.font=Font(color='FFFFFF',bold=True)
            sheet.freeze_panes='A2'
            sheet.auto_filter.ref=sheet.dimensions
            for c,h in enumerate(HEADERS,1):
                sheet.column_dimensions[get_column_letter(c)].width=min(max(len(h)+4,18),34)
            book.save(path)
            QMessageBox.information(self,'Export complete','Movements exported.')
        except Exception as exc:
            QMessageBox.warning(self,'Export failed',str(exc))

    def print_rows(self):
        if not self._check_permission("movements.view"):
            return
        rows=self._visible_rows()
        if not rows:
            QMessageBox.information(self,'Print','No visible movements.')
            return
        printer=QPrinter(QPrinter.PrinterMode.HighResolution)
        dialog=QPrintDialog(printer,self)
        if dialog.exec()!=QDialog.DialogCode.Accepted:
            return
        header=''.join(f'<th>{escape(h)}</th>' for h in HEADERS)
        body=''.join('<tr>'+''.join(f'<td>{escape(v)}</td>' for v in row)+'</tr>' for row in rows)
        doc=QTextDocument(self)
        doc.setHtml('<html><head><style>table{border-collapse:collapse;font-size:7pt}'
                    'th,td{border:1px solid #CBD5E1;padding:3px}th{background:#385B4B;color:white}'
                    '</style></head><body><h2>Movements Report</h2><table><tr>'+header+'</tr>'+body+'</table></body></html>')
        try:
            doc.print_(printer)
        except Exception as exc:
            QMessageBox.warning(self,'Print failed',str(exc))
