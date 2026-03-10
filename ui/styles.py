from PyQt6.QtGui import QColor, QPalette

# Enhanced Modern Color Palette
PRIMARY_COLOR = "#3498db"      # Vibrant blue
SECONDARY_COLOR = "#27ae60"    # Fresh green
ACCENT_COLOR = "#e74c3c"       # Modern red
SUCCESS_COLOR = "#2ecc71"      # Success green
WARNING_COLOR = "#f39c12"      # Orange
INFO_COLOR = "#3498db"         # Info blue
BACKGROUND_COLOR = "#f8f9fa"   # Light gray background
SURFACE_COLOR = "#ffffff"       # White surface
CARD_COLOR = "#ffffff"          # Card white
TEXT_COLOR = "#2c3e50"          # Dark text
TEXT_SECONDARY_COLOR = "#7f8c8d"
BORDER_COLOR = "#dee2e6"        # Lighter border
SHADOW_COLOR = "#e9ecef"        # Shadow color
HOVER_COLOR = "#ecf0f1"         # Hover background

def apply_theme(app):
    """Applies a modern light theme to the QApplication."""
    app.setStyle("Fusion")
    
    # Light Palette
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(BACKGROUND_COLOR))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(TEXT_COLOR))
    palette.setColor(QPalette.ColorRole.Base, QColor(SURFACE_COLOR))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(BACKGROUND_COLOR))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(TEXT_COLOR))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor(TEXT_COLOR))
    palette.setColor(QPalette.ColorRole.Text, QColor(TEXT_COLOR))
    palette.setColor(QPalette.ColorRole.Button, QColor(SURFACE_COLOR))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(TEXT_COLOR))
    palette.setColor(QPalette.ColorRole.BrightText, QColor(ACCENT_COLOR))
    palette.setColor(QPalette.ColorRole.Link, QColor(PRIMARY_COLOR))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(PRIMARY_COLOR))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(TEXT_COLOR))
    app.setPalette(palette)

    # Global Stylesheet
    app.setStyleSheet(f"""
        QMainWindow {{
            background-color: {BACKGROUND_COLOR};
        }}
        QWidget {{
            font-family: 'Segoe UI', 'Arial', sans-serif;
            font-size: 15px;
            color: {TEXT_COLOR};
            font-weight: bold;
        }}
        QGroupBox {{
            border: 2px solid {BORDER_COLOR};
            border-radius: 12px;
            margin-top: 24px;
            font-weight: bold;
            font-size: 16px;
            color: {TEXT_SECONDARY_COLOR};
            background-color: {SURFACE_COLOR};
            padding: 20px;
            padding-top: 25px;
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            padding: 5px 12px;
            left: 15px;
            color: {PRIMARY_COLOR};
            background-color: {SURFACE_COLOR};
            font-size: 17px;
            font-weight: 900;
        }}
        QLineEdit, QComboBox, QDateEdit {{
            background-color: {SURFACE_COLOR};
            border: 2px solid {BORDER_COLOR};
            border-radius: 8px;
            padding: 12px 15px;
            color: {TEXT_COLOR};
            font-size: 15px;
            font-weight: bold;
            selection-background-color: {PRIMARY_COLOR};
            selection-color: white;
            min-height: 20px;
        }}
        QLineEdit:focus, QComboBox:focus, QDateEdit:focus {{
            border: 2px solid {PRIMARY_COLOR};
            background-color: {SURFACE_COLOR};
            outline: none;
        }}
        QLineEdit:hover, QComboBox:hover, QDateEdit:hover {{
            border: 2px solid {QColor(PRIMARY_COLOR).lighter(130).name()};
        }}
        QComboBox::drop-down {{
            border: none;
            width: 30px;
        }}
        QComboBox::down-arrow {{
            image: none;
            border-left: 5px solid transparent;
            border-right: 5px solid transparent;
            border-top: 6px solid {TEXT_COLOR};
            width: 0;
            height: 0;
        }}
        QPushButton {{
            background-color: {PRIMARY_COLOR};
            border: none;
            border-radius: 8px;
            padding: 12px 24px;
            font-weight: 900;
            font-size: 15px;
            color: white;
            min-height: 20px;
        }}
        QPushButton:hover {{
            background-color: {QColor(PRIMARY_COLOR).lighter(115).name()};
            transform: translateY(-1px);
        }}
        QPushButton:pressed {{
            background-color: {QColor(PRIMARY_COLOR).darker(115).name()};
            transform: translateY(0px);
        }}
        QPushButton:disabled {{
            background-color: {BORDER_COLOR};
            color: {TEXT_SECONDARY_COLOR};
        }}
        QTableWidget {{
            background-color: {SURFACE_COLOR};
            gridline-color: {BORDER_COLOR};
            border: 2px solid {BORDER_COLOR};
            border-radius: 10px;
            alternate-background-color: {HOVER_COLOR};
            selection-background-color: {QColor(PRIMARY_COLOR).lighter(180).name()};
            selection-color: {TEXT_COLOR};
            font-weight: bold;
        }}
        QTableWidget::item {{
            padding: 8px;
            border: none;
        }}
        QTableWidget::item:selected {{
            background-color: {QColor(PRIMARY_COLOR).lighter(180).name()};
            color: {TEXT_COLOR};
        }}
        QHeaderView::section {{
            background-color: {PRIMARY_COLOR};
            padding: 12px;
            border: none;
            border-right: 1px solid {QColor(PRIMARY_COLOR).darker(110).name()};
            font-weight: 900;
            font-size: 14px;
            color: white;
        }}
        QHeaderView::section:first {{
            border-top-left-radius: 8px;
        }}
        QHeaderView::section:last {{
            border-top-right-radius: 8px;
            border-right: none;
        }}
        QTabWidget::pane {{
            border: 1px solid {BORDER_COLOR};
            border-radius: 8px;
            background-color: {SURFACE_COLOR};
            top: -1px; 
        }}
        QTabBar::tab {{
            background-color: {BACKGROUND_COLOR};
            color: {TEXT_SECONDARY_COLOR};
            padding: 14px 28px;
            border-top-left-radius: 8px;
            border-top-right-radius: 8px;
            margin-right: 3px;
            border: 2px solid {BORDER_COLOR};
            border-bottom: none;
            font-size: 15px;
            font-weight: bold;
        }}
        QTabBar::tab:hover {{
            background-color: {HOVER_COLOR};
        }}
        QTabBar::tab:selected {{
            background-color: {SURFACE_COLOR};
            color: {PRIMARY_COLOR};
            border: 2px solid {BORDER_COLOR};
            border-bottom: 2px solid {SURFACE_COLOR};
            font-weight: 900;
        }}
        QScrollBar:vertical {{
            border: none;
            background: {BACKGROUND_COLOR};
            width: 12px;
            margin: 0px;
        }}
        QScrollBar::handle:vertical {{
            background: {BORDER_COLOR};
            min-height: 20px;
            border-radius: 6px;
            margin: 2px;
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        QListView {{
            background-color: white;
            color: #2c3e50;
            border: 2px solid {PRIMARY_COLOR};
            selection-background-color: {PRIMARY_COLOR};
            selection-color: white;
            font-weight: bold;
        }}
        QListView::item {{
            padding: 8px;
            border-bottom: 1px solid #ecf0f1;
        }}
        QListView::item:hover {{
            background-color: #ecf0f1;
        }}
    """)
