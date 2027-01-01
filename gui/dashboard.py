from PySide6.QtCore import QVariantAnimation, QEasingCurve
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QGridLayout, QLabel, QFrame,
    QGraphicsDropShadowEffect, QScrollArea,
)
from gui.charts import ReportChart


class StatCard(QFrame):
    def __init__(self, title: str, value: str = "0", accent: str = "#10B981"):
        super().__init__()
        self.setObjectName("statCard")
        self.setMinimumHeight(120)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        self.title_label = QLabel(title)
        self.title_label.setObjectName("cardTitle")
        self.value_label = QLabel(str(value))
        self.value_label.setObjectName("cardValue")
        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        self.shadow = QGraphicsDropShadowEffect(self)
        self.shadow.setBlurRadius(22)
        self.shadow.setOffset(0, 5)
        self.setGraphicsEffect(self.shadow)
        self.animation = QVariantAnimation(self)
        self.animation.setDuration(3600)
        self.animation.setLoopCount(-1)
        self.animation.setEasingCurve(QEasingCurve.Type.InOutSine)
        self.animation.valueChanged.connect(self.animate_border)
        self.set_accent(accent)

    def set_accent(self, accent: str):
        color = QColor(accent)
        self.animation.stop()
        self.animation.setStartValue(color.lighter(165))
        self.animation.setEndValue(color)
        self.animation.start()

    def animate_border(self, color):
        if isinstance(color, QColor):
            self.setStyleSheet(
                f"QFrame#statCard {{ border: 2px solid {color.name()}; border-radius: 16px; }}"
            )
            glow = QColor(color)
            glow.setAlpha(65)
            self.shadow.setColor(glow)

    def set_value(self, value):
        self.value_label.setText(str(value))


class DashboardPage(QWidget):
    def __init__(self, accent: str = "#10B981"):
        super().__init__()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        outer.addWidget(scroll)
        content = QWidget()
        content.setObjectName("dashboardContent")
        scroll.setWidget(content)
        layout = QVBoxLayout(content)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(22)
        title = QLabel("Dashboard Overview")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        cards_layout = QGridLayout()
        cards_layout.setSpacing(18)
        self.cards = {}
        names = [
            "Total Employees", "Active Employees", "Inactive Employees", "Total Departments",
            "Present Today", "Absent Today", "Pending Approvals", "Employees Outside",
        ]
        for index, name in enumerate(names):
            card = StatCard(name, accent=accent)
            cards_layout.addWidget(card, index // 4, index % 4)
            self.cards[name] = card
        layout.addLayout(cards_layout)

        section = QLabel("Analytics & Interactive Charts")
        section.setObjectName("pageTitle")
        layout.addWidget(section)
        chart_grid = QGridLayout()
        chart_grid.setSpacing(18)
        self.charts = {
            "employees": ReportChart("Employees by Status", "donut"),
            "departments": ReportChart("Employees by Department", "bar"),
            "attendance": ReportChart("Attendance by Status (Today)", "bar"),
            "movements": ReportChart("Movement Approvals", "donut"),
        }
        for index, chart in enumerate(self.charts.values()):
            panel = QFrame()
            panel.setObjectName("chartPanel")
            panel_layout = QVBoxLayout(panel)
            panel_layout.addWidget(chart)
            chart_grid.addWidget(panel, index // 2, index % 2)
        layout.addLayout(chart_grid)
        self.set_accent(accent)

    def update_card(self, title: str, value):
        if title in self.cards:
            self.cards[title].set_value(value)

    def update_charts(self, data: dict):
        self.charts["employees"].set_data(data.get("employees", []), "status", "total")
        self.charts["departments"].set_data(data.get("departments", []), "department_name", "total_employees")
        self.charts["attendance"].set_data(data.get("attendance", []), "status", "total")
        self.charts["movements"].set_data(data.get("movements", []), "approval_status", "total")

    def set_accent(self, accent: str, dark: bool = False):
        for card in self.cards.values():
            card.set_accent(accent)
        for chart in self.charts.values():
            chart.set_theme(accent, dark)
