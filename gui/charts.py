"""Reusable PySide6 charts with calm colors and semantic approval status colors."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QCursor
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QToolTip
from PySide6.QtCharts import (
    QChart, QChartView, QPieSeries, QBarSeries, QBarSet,
    QBarCategoryAxis, QValueAxis,
)

# Muted, low-saturation palette for general report categories.
PALETTE = ["#6D8E98", "#8A7D9E", "#78977D", "#B39A79", "#A77E80", "#8B969E"]
APPROVAL_COLORS = {
    "APPROVED": "#4F8A6D",  # calm green
    "PENDING": "#C4A35A",   # muted mustard yellow
    "REJECTED": "#B76565",  # soft red
}


class ReportChart(QWidget):
    def __init__(self, title: str, kind: str = "donut", parent=None):
        super().__init__(parent)
        if kind not in ("donut", "bar"):
            raise ValueError("kind must be 'donut' or 'bar'")
        self.title = title
        self.kind = kind
        self._dark = False
        self._accent = PALETTE[0]
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(8, 8, 8, 8)
        self.heading = QLabel(title)
        self.heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.heading)
        self.empty_label = QLabel("No data available")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.empty_label)
        self.view = None
        self.setMinimumHeight(285)
        self.set_theme(self._accent)

    def set_theme(self, accent: str, dark: bool = False):
        # Theme colors affect text, not the meaning of status categories.
        self._accent = accent
        self._dark = dark
        self.heading.setStyleSheet(
            "font-weight: 600; font-size: 15px; color: "
            + ("#E2E8F0;" if dark else "#334155;")
        )
        self.empty_label.setStyleSheet(
            "color: " + ("#AAB6C5;" if dark else "#64748B;")
        )
        if self.view is not None:
            self._style_chart(self.view.chart())

    def _style_chart(self, chart):
        chart.setBackgroundVisible(False)
        chart.setTitle("")
        chart.legend().setLabelColor(
            QColor("#CBD5E1" if self._dark else "#475569")
        )
        chart.legend().setAlignment(Qt.AlignmentFlag.AlignBottom)

    @staticmethod
    def _show_tooltip(label, value, hovered):
        if hovered:
            QToolTip.showText(QCursor.pos(), f"{label}: {value:g}")
        else:
            QToolTip.hideText()

    def _color_for(self, label: str, index: int) -> QColor:
        if self.title == "Movement Approvals":
            color = APPROVAL_COLORS.get(label.upper())
            if color:
                return QColor(color)
        return QColor(PALETTE[index % len(PALETTE)])

    def set_data(self, rows: list[dict], label_key: str, value_key: str):
        pairs = []
        for row in rows:
            label = str(row[label_key])
            value = float(row[value_key] or 0)
            if value < 0:
                raise ValueError("Chart values cannot be negative")
            if value > 0:
                pairs.append((label, value))

        if self.view is not None:
            self.layout.removeWidget(self.view)
            self.view.deleteLater()
            self.view = None
        self.empty_label.setVisible(not pairs)
        if not pairs:
            return

        chart = QChart()
        if self.kind == "donut":
            series = QPieSeries()
            series.setHoleSize(0.52)
            for index, (label, value) in enumerate(pairs):
                piece = series.append(label, value)
                piece.setBrush(self._color_for(label, index))
                piece.hovered.connect(
                    lambda hovered, name=label, count=value:
                    self._show_tooltip(name, count, hovered)
                )
            chart.addSeries(series)
        else:
            series = QBarSeries()
            bars = QBarSet("Count")
            bars.append([value for _, value in pairs])
            bars.setColor(QColor(PALETTE[0]))
            series.append(bars)
            chart.addSeries(series)
            axis_x = QBarCategoryAxis()
            axis_x.append([label for label, _ in pairs])
            chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
            series.attachAxis(axis_x)
            axis_y = QValueAxis()
            axis_y.setRange(0, max(value for _, value in pairs) * 1.15)
            axis_y.setLabelFormat("%.0f")
            chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
            series.attachAxis(axis_y)
            chart.legend().hide()

        self._style_chart(chart)
        self.view = QChartView(chart)
        self.view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.view.setMinimumHeight(260)
        self.layout.addWidget(self.view)
