"""Database Management tab for SettingsPage."""
from pathlib import Path
from datetime import datetime
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QFileDialog, QMessageBox, QListWidget
)
from services.backup_service import BackupService


class DatabaseSettings(QWidget):
    def __init__(self, database):
        super().__init__()
        self.service = BackupService(database)
        self.accent = '#467B62'
        self.dark = False
        self.backup_paths = []
        root = QVBoxLayout(self)
        root.setContentsMargins(25, 25, 25, 25)
        root.setSpacing(16)
        title = QLabel('Database Management')
        title.setObjectName('pageTitle')
        root.addWidget(title)
        self.card = QFrame()
        self.card.setObjectName('databaseCard')
        card = QVBoxLayout(self.card)
        card.setContentsMargins(24, 24, 24, 24)
        card.setSpacing(15)
        self.info = QLabel()
        self.info.setWordWrap(True)
        self.info.setTextInteractionFlags(self.info.textInteractionFlags())
        card.addWidget(self.info)
        buttons = QHBoxLayout()
        self.backup_button = QPushButton('💾 Backup Database')
        self.restore_button = QPushButton('↩ Restore Database')
        self.refresh_button = QPushButton('↻ Refresh Information')
        for button in (self.backup_button, self.restore_button, self.refresh_button):
            button.setMinimumHeight(45)
            buttons.addWidget(button)
        card.addLayout(buttons)
        self.backup_button.clicked.connect(self.create_backup)
        self.restore_button.clicked.connect(self.restore_backup)
        self.refresh_button.clicked.connect(self.refresh_info)
        root.addWidget(self.card)
        history_title = QLabel('Backups created during this session')
        root.addWidget(history_title)
        self.history_title = history_title
        self.history = QListWidget()
        root.addWidget(self.history)
        root.addStretch()
        self.refresh_info()
        self.set_theme(self.accent, self.dark)

    def refresh_info(self):
        try:
            info = self.service.database_info()
            self.info.setText(
                f"Database: {info['path']}\nSize: {info['size'] / 1024:.1f} KB"
                f"\nUser tables: {info['tables']}"
            )
        except Exception as exc:
            QMessageBox.warning(self, 'Database information', str(exc))

    def create_backup(self):
        name = 'employee_backup_' + datetime.now().strftime('%Y%m%d_%H%M%S') + '.sqlite3'
        path, _ = QFileDialog.getSaveFileName(
            self, 'Create Database Backup', name, 'SQLite Database (*.sqlite3 *.db)'
        )
        if not path:
            return
        try:
            saved = self.service.backup(path)
            self.backup_paths.append(saved)
            self.history.insertItem(0, saved)
            QMessageBox.information(self, 'Backup complete', f'Backup saved to:\n{saved}')
        except Exception as exc:
            QMessageBox.warning(self, 'Backup failed', str(exc))

    def restore_backup(self):
        path, _ = QFileDialog.getOpenFileName(
            self, 'Select Database Backup', '', 'SQLite Database (*.sqlite3 *.db)'
        )
        if not path:
            return
        warning = (
            'RESTORE WILL REPLACE THE CURRENT DATABASE CONTENTS.\n\n'
            'Close any other running instances of this application first.\n'
            'An automatic safety backup will be created before restoring.\n\n'
            'Continue?'
        )
        response = QMessageBox.warning(
            self, 'Confirm Database Restore', warning,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if response != QMessageBox.StandardButton.Yes:
            return
        try:
            safety = self.service.restore(path)
            QMessageBox.information(
                self, 'Restore complete',
                'Database restored successfully.\n\n'
                f'Safety backup:\n{safety}\n\n'
                'Close and restart the application before continuing.'
            )
            self.refresh_info()
        except Exception as exc:
            QMessageBox.critical(self, 'Restore failed', str(exc))

    def set_theme(self, accent, dark=False):
        self.accent, self.dark = accent, dark
        bg = '#101827' if dark else '#F8FAFC'
        card = '#1E293B' if dark else '#FFFFFF'
        fg = '#F1F5F9' if dark else '#25334A'
        border = '#526174' if dark else '#DCE3EC'
        self.setStyleSheet(f'QWidget {{background:{bg};color:{fg};}}')
        self.card.setStyleSheet(
            f'QFrame#databaseCard {{background:{card};border:1px solid {border};border-radius:14px;}}'
            f'QFrame#databaseCard QLabel {{background:transparent;color:{fg};border:none;}}'
        )
        for button in (self.backup_button, self.restore_button, self.refresh_button):
            button.setStyleSheet(
                f'QPushButton {{background:{card};color:{fg};border:1px solid {border};'
                f'border-radius:9px;padding:0 14px;font-weight:600;}}'
                f'QPushButton:hover {{border:2px solid {accent};}}'
            )
        self.backup_button.setStyleSheet(
            f'QPushButton {{background:{accent};color:white;border:none;'
            f'border-radius:9px;padding:0 14px;font-weight:700;}}'
        )
        self.history.setStyleSheet(
            f'QListWidget {{background:{card};color:{fg};border:1px solid {border};border-radius:9px;}}'
        )
