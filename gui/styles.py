"""Theme palettes and Qt styles for Employee Management System."""

THEMES = {
    "Emerald": {"accent": "#10B981", "sidebar": "#103B35", "background": "#F0FDF8", "card": "#FFFFFF", "text": "#12352E"},
    "Royal Purple": {"accent": "#8B5CF6", "sidebar": "#261447", "background": "#F8F5FF", "card": "#FFFFFF", "text": "#281B46"},
    "Sunset": {"accent": "#F97316", "sidebar": "#43251C", "background": "#FFF7ED", "card": "#FFFFFF", "text": "#42271B"},
    "Ocean": {"accent": "#06B6D4", "sidebar": "#103B4A", "background": "#EFFCFF", "card": "#FFFFFF", "text": "#123642"},
}


def get_style(theme_name: str = "Emerald", dark: bool = False) -> str:
    theme = THEMES.get(theme_name, THEMES["Emerald"])
    accent = theme["accent"]
    sidebar = theme["sidebar"]
    background = "#101827" if dark else theme["background"]
    card = "#1E293B" if dark else theme["card"]
    text = "#F8FAFC" if dark else theme["text"]
    muted = "#A9BDD4" if dark else "#64748B"
    return f"""
    QMainWindow, QWidget#central {{ background-color: {background}; }}
    QWidget {{ font-family: "Segoe UI"; font-size: 13px; }}
    QWidget#dashboardContent {{ background-color: {background}; }}
    QFrame#sidebar {{ background-color: {sidebar}; }}
    QLabel#appTitle {{ color: white; font-size: 20px; font-weight: bold; }}
    QPushButton#navButton {{ color: #E2E8F0; background-color: transparent; border: none; text-align: left; padding: 13px 18px; border-radius: 10px; }}
    QPushButton#navButton:hover {{ background-color: #334155; }}
    QPushButton#navButton:checked {{ background-color: {accent}; color: white; font-weight: bold; }}
    QFrame#statCard {{ background-color: {card}; border: 1px solid {accent}; border-radius: 16px; }}
    QLabel#cardTitle {{ color: {muted}; font-size: 13px; }}
    QLabel#cardValue {{ color: {text}; font-size: 27px; font-weight: bold; }}
    QLabel#pageTitle {{ color: {text}; font-size: 25px; font-weight: bold; }}
    QLabel#settingsLabel {{ color: {text}; font-size: 14px; }}
    QComboBox {{ background-color: {card}; color: {text}; padding: 10px; border: 1px solid {accent}; border-radius: 8px; }}
    QComboBox:hover {{ border: 2px solid {accent}; }}
    QComboBox QAbstractItemView {{ background-color: {card}; color: {text}; selection-background-color: {accent}; }}
    QCheckBox {{ color: {text}; spacing: 10px; }}
    QCheckBox::indicator {{ width: 18px; height: 18px; }}
    QFrame#chartPanel {{ background-color: {card}; border: 1px solid {accent}; border-radius: 16px; }}
    QScrollBar:vertical {{ background-color: {background}; width: 10px; margin: 0px; }}
    QScrollBar::handle:vertical {{ background-color: {accent}; border-radius: 5px; min-height: 25px; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
    """
