from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QComboBox,
    QCheckBox
)

from gui.styles import THEMES


class AppearancePage(QWidget):

    def __init__(self, on_change):

        super().__init__()

        self.on_change = on_change

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(
            30, 30, 30, 30
        )

        main_layout.setSpacing(20)

        # ==========================================
        # PAGE TITLE
        # ==========================================

        title = QLabel("Appearance Settings")
        title.setObjectName("pageTitle")

        main_layout.addWidget(title)

        # ==========================================
        # THEME SELECTION
        # ==========================================

        theme_label = QLabel("Choose Color Theme")
        theme_label.setObjectName("settingsLabel")

        self.theme_combo = QComboBox()

        self.theme_combo.addItems(
            list(THEMES.keys())
        )

        main_layout.addWidget(theme_label)
        main_layout.addWidget(self.theme_combo)

        # ==========================================
        # DARK MODE
        # ==========================================

        self.dark_checkbox = QCheckBox(
            "Enable Dark Mode"
        )

        main_layout.addWidget(
            self.dark_checkbox
        )

        main_layout.addStretch()

        # ==========================================
        # SIGNAL CONNECTIONS
        # ==========================================

        self.theme_combo.currentTextChanged.connect(
            self.notify_change
        )

        self.dark_checkbox.toggled.connect(
            self.notify_change
        )

    # ==========================================
    # NOTIFY MAIN WINDOW
    # ==========================================

    def notify_change(self, *_):

        theme_name = self.theme_combo.currentText()

        dark_mode = self.dark_checkbox.isChecked()

        self.on_change(
            theme_name,
            dark_mode
        )