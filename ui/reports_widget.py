from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QHeaderView, QLabel, 
                             QDateEdit, QComboBox, QLineEdit, QFileDialog, QMessageBox, QFrame, QTabWidget,
                             QScrollArea, QGridLayout, QSizePolicy)
from PyQt6.QtCore import Qt, QDate, QTimer
from database.models import WeighmentModel, CustomerModel, MaterialModel
from utils.printer import TicketPrinter
import csv
import os

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import numpy as np

class ToastNotification(QWidget):
    """Auto-dismissing toast notification widget"""
    def __init__(self, message, parent=None, duration=2000):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.ToolTip | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Create layout
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        
        # Create label
        label = QLabel(message)
        label.setStyleSheet("""
            QLabel {
                background-color: #27ae60;
                color: white;
                font-size: 14px;
                font-weight: bold;
                padding: 10px 20px;
                border-radius: 8px;
            }
        """)
        layout.addWidget(label)
        
        # Position at top center of parent
        if parent:
            parent_rect = parent.geometry()
            self.move(
                parent_rect.center().x() - self.sizeHint().width() // 2,
                parent_rect.top() + 50
            )
        
        # Auto-dismiss timer
        QTimer.singleShot(duration, self.close)

class ReportsWidget(QWidget):
    def __init__(self, user_role="operator"):
        super().__init__()
        self.user_role = user_role
        self.weighment_model = WeighmentModel()
        self.customer_model = CustomerModel()
        self.material_model = MaterialModel()
        self.init_ui()
        self.load_data()

    def init_ui(self):
        main_layout = QVBoxLayout()
        
        # 1. Stats Section (Global)
        if self.user_role == 'admin':
            # Admin: Show Today, Filtered, Week, and Month income
            stats_layout = QHBoxLayout()
            self.lbl_today_income = self.create_stat_card("Today's Income", "Rs. 0")
            self.lbl_filtered_income = self.create_stat_card("Filtered Income", "Rs. 0")
            self.lbl_week_income = self.create_stat_card("This Week", "Rs. 0")
            self.lbl_month_income = self.create_stat_card("This Month", "Rs. 0")
            
            stats_layout.addWidget(self.lbl_today_income)
            stats_layout.addWidget(self.lbl_filtered_income)
            stats_layout.addWidget(self.lbl_week_income)
            stats_layout.addWidget(self.lbl_month_income)
            main_layout.addLayout(stats_layout)
        else:
            # Non-Admin: Show Today's income and Filtered income
            stats_layout = QHBoxLayout()
            self.lbl_today_income = self.create_stat_card("Today's Income", "Rs. 0")
            self.lbl_filtered_income = self.create_stat_card("Filtered Income", "Rs. 0")
            stats_layout.addWidget(self.lbl_today_income)
            stats_layout.addWidget(self.lbl_filtered_income)
            stats_layout.addStretch()  # Push to left
            main_layout.addLayout(stats_layout)
        
        # 2. Tabs
        self.tabs = QTabWidget()
        
        # Tab 1: Data Report
        self.tab_data = QWidget()
        self.init_data_tab()
        self.tabs.addTab(self.tab_data, "Data Report")
        
        # Tab 2: Analysis (Admin Only)
        if self.user_role == 'admin':
            self.tab_analysis = QWidget()
            self.init_analysis_tab()
            self.tabs.addTab(self.tab_analysis, "Analysis & Trends")
            
        main_layout.addWidget(self.tabs)
        self.setLayout(main_layout)

    def create_stat_card(self, title, value):
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f8f9fa);
                border: 2px solid #3498db;
                border-radius: 12px;
                padding: 15px;
            }
        """)
        l = QVBoxLayout(frame)
        l.setSpacing(10)
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("""
            font-weight: bold; 
            font-size: 14px;
            color: #7f8c8d;
            padding: 5px;
        """)
        value_lbl = QLabel(value)
        value_lbl.setStyleSheet("""
            font-size: 24px; 
            font-weight: bold; 
            color: #2c3e50;
            padding: 5px;
        """)
        l.addWidget(title_lbl)
        l.addWidget(value_lbl)
        return frame

    def init_data_tab(self):
        # Create scroll area for data tab - enable both horizontal and vertical scrolling
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #f8f9fa;
            }
            QScrollBar:vertical {
                background-color: #f1f3f5;
                width: 14px;
                border: 1px solid #dee2e6;
                border-radius: 7px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background-color: #adb5bd;
                min-height: 30px;
                border-radius: 6px;
                margin: 2px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #868e96;
            }
            QScrollBar:horizontal {
                background-color: #f1f3f5;
                height: 14px;
                border: 1px solid #dee2e6;
                border-radius: 7px;
                margin: 0px;
            }
            QScrollBar::handle:horizontal {
                background-color: #adb5bd;
                min-width: 30px;
                border-radius: 6px;
                margin: 2px;
            }
            QScrollBar::handle:horizontal:hover {
                background-color: #868e96;
            }
        """)
        
        # Container widget - allow it to expand fully
        container = QWidget()
        container.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout = QVBoxLayout(container)
        layout.setSpacing(15)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Enhanced Filters with better visibility - using QVBoxLayout for wrapping
        filter_container = QWidget()
        filter_layout = QVBoxLayout(filter_container)
        filter_layout.setSpacing(10)
        filter_layout.setContentsMargins(10, 10, 10, 10)
        
        # First row of filters
        filter_row1 = QHBoxLayout()
        filter_row1.setSpacing(10)
        
        filter_label = QLabel("📅 From:")
        filter_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        filter_row1.addWidget(filter_label)
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(QDate.currentDate().addDays(-30))
        self.date_from.setFixedHeight(42)
        self.date_from.setStyleSheet("font-size: 14px; padding: 8px;")
        filter_row1.addWidget(self.date_from)
        
        filter_label2 = QLabel("📅 To:")
        filter_label2.setStyleSheet("font-weight: bold; font-size: 14px;")
        filter_row1.addWidget(filter_label2)
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setFixedHeight(42)
        self.date_to.setStyleSheet("font-size: 14px; padding: 8px;")
        filter_row1.addWidget(self.date_to)
        
        self.vehicle_input = QLineEdit()
        self.vehicle_input.setPlaceholderText("🚛 Vehicle No")
        self.vehicle_input.setFixedHeight(42)
        self.vehicle_input.setStyleSheet("font-size: 14px; padding: 10px;")
        filter_row1.addWidget(self.vehicle_input)
        filter_row1.addStretch()
        
        # Second row of filters
        filter_row2 = QHBoxLayout()
        filter_row2.setSpacing(10)
        
        customer_label = QLabel("👤 Customer:")
        customer_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        filter_row2.addWidget(customer_label)
        self.customer_filter = QComboBox()
        self.customer_filter.setFixedHeight(42)
        self.customer_filter.setStyleSheet("font-size: 14px; padding: 8px;")
        self.customer_filter.addItem("All")
        self.populate_customers()
        filter_row2.addWidget(self.customer_filter)
        
        # Hide Customer Filter per user request
        customer_label.setVisible(False)
        self.customer_filter.setVisible(False)
        
        material_label = QLabel("📦 Material:")
        material_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        filter_row2.addWidget(material_label)
        self.material_filter = QComboBox()
        self.material_filter.setFixedHeight(42)
        self.material_filter.setStyleSheet("font-size: 14px; padding: 8px;")
        self.material_filter.addItem("All")
        self.populate_materials()
        filter_row2.addWidget(self.material_filter)
        
        self.filter_btn = QPushButton("🔍 Apply Filters")
        self.filter_btn.setFixedHeight(42)
        self.filter_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                font-weight: bold;
                font-size: 14px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.filter_btn.clicked.connect(self.load_data)
        filter_row2.addWidget(self.filter_btn)
        
        self.refresh_btn = QPushButton("🔄 Refresh")
        self.refresh_btn.setFixedHeight(42)
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                font-weight: bold;
                font-size: 14px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        self.refresh_btn.clicked.connect(self.load_data)
        filter_row2.addWidget(self.refresh_btn)
        filter_row2.addStretch()
        
        filter_layout.addLayout(filter_row1)
        filter_layout.addLayout(filter_row2)
        layout.addWidget(filter_container)
        
        # Enhanced Action Buttons
        action_layout = QHBoxLayout()
        action_layout.setSpacing(15)
        action_layout.setContentsMargins(10, 10, 10, 10)
        
        self.print_btn = QPushButton("🖨️ Print Report")
        self.print_btn.setFixedHeight(45)
        self.print_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                font-weight: bold;
                font-size: 15px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.print_btn.clicked.connect(self.print_report)
        action_layout.addWidget(self.print_btn)
        
        self.export_btn = QPushButton("📊 Export CSV")
        self.export_btn.setFixedHeight(45)
        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                font-weight: bold;
                font-size: 15px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        self.export_btn.clicked.connect(self.export_csv)
        action_layout.addWidget(self.export_btn)
        action_layout.addStretch()
        layout.addLayout(action_layout)
        
        # Table (read-only report view) - Enhanced with better visibility and scrolling
        self.table = QTableWidget()
        # New Column Order: Print then PDF, then Status/Operator
        headers = ["Ticket", "Vehicle", "Customer", "Material", "Weight Type", "First Weight", "Second Weight", "Net Wt", "Amount", "Date", "Time", "Print", "PDF", "Status", "Operator"]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        
        # Enable both horizontal and vertical scrolling
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # Set column resize modes - mix of fixed, interactive, and stretch
        header = self.table.horizontalHeader()
        header.setStretchLastSection(False)
        
        # Set minimum and preferred column widths for better visibility
        column_widths = {
            0: (64, 80),    # Ticket - Reduced by 20% (80 -> 64, 100 -> 80)
            1: (120, 150),  # Vehicle
            2: (150, 200),  # Customer
            3: (80, 104),   # Material - Reduced by 20% (100 -> 80, 130 -> 104)
            4: (110, 130),  # Weight Type
            5: (110, 130),  # First Weight
            6: (110, 130),  # Second Weight
            7: (100, 120),  # Net Wt
            8: (100, 120),  # Amount
            9: (100, 120),  # Date
            10: (80, 100),  # Time
            11: (80, 100),  # Print
            12: (80, 100),  # PDF
            13: (90, 110),  # Status
            14: (120, 150), # Operator
        }
        
        for col_idx, (min_width, preferred_width) in column_widths.items():
            if col_idx in (0, 11, 12):  # Fixed columns (Ticket, Print, PDF)
                header.setSectionResizeMode(col_idx, QHeaderView.ResizeMode.Fixed)
                self.table.setColumnWidth(col_idx, preferred_width)
            else:
                header.setSectionResizeMode(col_idx, QHeaderView.ResizeMode.Interactive)
                self.table.setColumnWidth(col_idx, preferred_width)
                header.resizeSection(col_idx, preferred_width)
        
        # Enhanced table styling for better visibility
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #ffffff;
                alternate-background-color: #f8f9fa;
                gridline-color: #dee2e6;
                border: 2px solid #ced4da;
                border-radius: 8px;
                font-size: 13px;
                selection-background-color: #3498db;
                selection-color: white;
            }
            QTableWidget::item {
                padding: 8px 8px;
                border-bottom: 1px solid #e9ecef;
            }
            QTableWidget::item:selected {
                background-color: #3498db;
                color: white;
                font-weight: bold;
            }
            QTableWidget::item:hover {
                background-color: #e3f2fd;
            }
            QHeaderView::section {
                background-color: #2c3e50;
                color: white;
                padding: 12px 8px;
                border: 1px solid #1a252f;
                font-weight: bold;
                font-size: 13px;
                text-align: left;
            }
            QHeaderView::section:hover {
                background-color: #34495e;
            }
            QTableCornerButton::section {
                background-color: #2c3e50;
                border: 1px solid #1a252f;
            }
            QScrollBar:vertical {
                background-color: #f1f3f5;
                width: 14px;
                border: 1px solid #dee2e6;
                border-radius: 7px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background-color: #adb5bd;
                min-height: 30px;
                border-radius: 6px;
                margin: 2px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #868e96;
            }
            QScrollBar:horizontal {
                background-color: #f1f3f5;
                height: 14px;
                border: 1px solid #dee2e6;
                border-radius: 7px;
                margin: 0px;
            }
            QScrollBar::handle:horizontal {
                background-color: #adb5bd;
                min-width: 30px;
                border-radius: 6px;
                margin: 2px;
            }
            QScrollBar::handle:horizontal:hover {
                background-color: #868e96;
            }
        """)
        
        # Enable alternating row colors
        self.table.setAlternatingRowColors(True)
        
        # Set selection behavior
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        
        # Make entire table non-editable
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        # Set row height to show more rows in view - slightly reduced for better density
        self.table.verticalHeader().setDefaultSectionSize(42)
        self.table.verticalHeader().setVisible(False)  # Hide row numbers for cleaner look
        
        # Enable word wrapping for cells with long text
        self.table.setWordWrap(True)
        
        # Set table size policy to expand and fill available space
        self.table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.table.setMinimumHeight(500)  # Minimum height to show many rows at once
        
        # Add table with stretch factor so it takes all available space
        layout.addWidget(self.table, stretch=1)  # stretch=1 makes table expand
        
        # Hide Customer Column (Index 2)
        self.table.setColumnHidden(2, True)
        
        # Hide PDF Column (Index 12) - temporarily disabled
        self.table.setColumnHidden(12, True)
        
        # Remove addStretch() - we want the table to take all available space
        
        # Set scroll area widget
        scroll_area.setWidget(container)
        scroll_area.setWidgetResizable(True)
        
        # Set scroll area as tab layout
        tab_layout = QVBoxLayout(self.tab_data)
        tab_layout.setContentsMargins(0, 0, 0, 0)
        tab_layout.addWidget(scroll_area)

    def init_analysis_tab(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # Date Filter for Analysis
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Analysis Period:"))
        self.an_date_from = QDateEdit()
        self.an_date_from.setCalendarPopup(True)
        self.an_date_from.setDate(QDate.currentDate().addDays(-30))
        filter_layout.addWidget(self.an_date_from)
        
        self.an_date_to = QDateEdit()
        self.an_date_to.setCalendarPopup(True)
        self.an_date_to.setDate(QDate.currentDate())
        filter_layout.addWidget(self.an_date_to)
        
        self.an_refresh_btn = QPushButton("Update Charts")
        self.an_refresh_btn.clicked.connect(self.update_analysis)
        self.an_refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                font-weight: bold;
                padding: 10px 20px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        filter_layout.addWidget(self.an_refresh_btn)
        filter_layout.addStretch()
        main_layout.addLayout(filter_layout)
        
        # Create scroll area for charts
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #f5f6fa;
            }
        """)
        
        # Container widget for charts
        charts_container = QWidget()
        charts_layout = QVBoxLayout(charts_container)
        charts_layout.setContentsMargins(10, 10, 10, 10)
        charts_layout.setSpacing(20)
        
        # Store chart canvases
        self.chart_canvases = []
        
        # Create chart containers
        self.create_chart_container(charts_layout, "Daily Income Trend", "income_chart")
        self.create_chart_container(charts_layout, "Daily Weighments Count", "count_chart")
        self.create_chart_container(charts_layout, "Top Customers by Weight", "customer_chart")
        
        charts_layout.addStretch()
        
        scroll_area.setWidget(charts_container)
        main_layout.addWidget(scroll_area)
        
        self.tab_analysis.setLayout(main_layout)
        
        # Initialize charts with default date range
        QTimer.singleShot(100, self.update_analysis)
    
    def create_chart_container(self, parent_layout, title, chart_id):
        """Create a styled container for each chart"""
        container = QFrame()
        container.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #e0e0e0;
            }
        """)
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(15, 15, 15, 15)
        container_layout.setSpacing(10)
        
        # Title label
        title_label = QLabel(title)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #2c3e50;
                padding: 5px;
            }
        """)
        container_layout.addWidget(title_label)
        
        # Chart canvas
        figure = Figure(figsize=(12, 5))
        figure.patch.set_facecolor('white')
        canvas = FigureCanvas(figure)
        canvas.setMinimumHeight(400)
        canvas.setStyleSheet("background-color: white; border-radius: 5px;")
        
        container_layout.addWidget(canvas)
        parent_layout.addWidget(container)
        
        # Store reference
        setattr(self, f"{chart_id}_figure", figure)
        setattr(self, f"{chart_id}_canvas", canvas)
        self.chart_canvases.append((chart_id, figure, canvas))

    def populate_customers(self):
        customers = self.customer_model.get_all()
        if customers:
            self.customer_filter.addItems([c[1] for c in customers])

    def populate_materials(self):
        materials = self.material_model.get_all()
        if materials:
            self.material_filter.addItems([m[1] for m in materials])

    def load_data(self):
        start_date = self.date_from.date().toString("yyyy-MM-dd")
        end_date = self.date_to.date().toString("yyyy-MM-dd")
        
        # All users (admin and non-admin) can see past reports
        # Removed restriction that limited non-admin users to only today's reports
        
        vehicle_no = self.vehicle_input.text().strip()
        customer = self.customer_filter.currentText()
        material = self.material_filter.currentText()
        
        self.data = self.weighment_model.get_weighments_filtered(start_date, end_date, vehicle_no, customer, material)
        
        self.populate_table(self.data)
        self.update_stats()
        
        if self.user_role == 'admin':
            self.update_analysis()

    def populate_table(self, data):
        self.table.setRowCount(0)
        if not data:
            return
        
        # Helper function to format date and time separately
        def format_datetime(dt_str):
            """Extract date and time from datetime string"""
            if not dt_str:
                return "", ""
            try:
                if " " in str(dt_str):
                    parts = str(dt_str).split(" ")
                    date_part = parts[0]
                    time_part = parts[1][:8] if len(parts[1]) >= 8 else parts[1]  # HH:MM:SS
                    return date_part, time_part
                return str(dt_str), ""
            except:
                return str(dt_str), ""
        
        # Helper function to format weight with decimals
        def format_weight(weight):
            """Format weight value with 2 decimals"""
            if weight is None or weight == "":
                return ""
            try:
                return f"{float(weight):.2f}"
            except (ValueError, TypeError):
                return str(weight)
        
        # Helper function to format amount with currency
        def format_amount(amount):
            """Format amount with 2 decimals"""
            if amount is None or amount == "":
                return "0.00"
            try:
                return f"{float(amount):.2f}"
            except (ValueError, TypeError):
                return str(amount)
        
        # Each record is now a single row
        self.table.setRowCount(len(data))
        
        for row_idx, row_data in enumerate(data):
            # row_data: (id, ticket_no, vehicle_no, customer, material, first_wt, first_time, second_wt, second_time, net_wt, status, operator, manual, amount, parent_ticket_no)
            
            def get_val(idx):
                try:
                    return str(row_data[idx]) if row_data[idx] is not None else ""
                except IndexError:
                    return ""
            
            # Determine if this is a first or second weighment
            parent_ticket_no = row_data[14] if len(row_data) > 14 else None
            is_second_weighment = parent_ticket_no is not None
            is_manual = row_data[12] if len(row_data) > 12 else 0  # is_manual flag (index 12)
            
            # For FIRST WEIGHTMENT records: Show only first weight data
            # For SECOND WEIGHTMENT records: Show first weight (from parent), second weight, and net weight
            # For MANUAL MODE tickets (is_manual=1): Show all weights (gross as first, tare as second, net)
            if is_manual == 1:
                # Full Manual Mode ticket - has both first_weight (gross) and second_weight (tare) and net_weight
                # Show all weights for manual tickets
                first_wt = format_weight(get_val(5))  # Gross weight stored as first_weight
                first_wt_time = get_val(6)  # First weight time
                second_wt = format_weight(get_val(7))  # Tare weight stored as second_weight
                second_wt_time = get_val(8)  # Second weight time
                
                # Use second weight time (or first if not available) for display
                if second_wt_time:
                    date_str, time_str = format_datetime(second_wt_time)
                elif first_wt_time:
                    date_str, time_str = format_datetime(first_wt_time)
                else:
                    date_str, time_str = "", ""
                
                weight_type = "Full Manual (Completed)"
                net_wt = format_weight(get_val(9))  # Net weight from this record
                
            elif is_second_weighment:
                # Second weighment: use THIS row's stored first_weight, second_weight, net_weight
                # (same source as bill print - no parent lookup to avoid inconsistency)
                first_wt = format_weight(get_val(5))   # This row's first weight (used for this bill)
                first_wt_time = get_val(6)
                second_wt = format_weight(get_val(7))
                second_wt_time = get_val(8)
                if second_wt_time:
                    date_str, time_str = format_datetime(second_wt_time)
                elif first_wt_time:
                    date_str, time_str = format_datetime(first_wt_time)
                else:
                    date_str, time_str = "", ""
                weight_type = "Second Weight"
            else:
                # This is a first weighment record - show only first weight data
                first_wt = format_weight(get_val(5))  # First weight from this record
                first_wt_time = get_val(6)  # First weight time
                second_wt = ""  # Don't show second weight for first weighment records
                second_wt_time = ""
                
                # Use first weight time for display
                if first_wt_time:
                    date_str, time_str = format_datetime(first_wt_time)
                else:
                    date_str, time_str = "", ""
                
                # Check if this first weighment is completed (has a child second weighment record)
                ticket_no = get_val(1)
                child_records = [r for r in data if len(r) > 14 and str(r[14]) == str(ticket_no)]
                if child_records:
                    weight_type = "First Weight (Completed)"  # Indicate it has been completed
                else:
                    weight_type = "First Weight"
            
            # Fill all columns for better visibility
            self.table.setItem(row_idx, 0, QTableWidgetItem(get_val(1)))  # Ticket
            self.table.setItem(row_idx, 1, QTableWidgetItem(get_val(2)))  # Vehicle
            self.table.setItem(row_idx, 2, QTableWidgetItem(get_val(3)))  # Customer
            self.table.setItem(row_idx, 3, QTableWidgetItem(get_val(4)))  # Material
            
            # Weight Type column
            self.table.setItem(row_idx, 4, QTableWidgetItem(weight_type))
            
            # Show weights based on record type
            self.table.setItem(row_idx, 5, QTableWidgetItem(first_wt))  # First Weight
            self.table.setItem(row_idx, 6, QTableWidgetItem(second_wt))  # Second Weight
            
            # Net Weight: Show for second weighment records and manual mode tickets
            # (net_wt is already set for manual mode above, but we need to handle it for second weighment here)
            if is_manual != 1:
                # For non-manual tickets
                if is_second_weighment:
                    net_wt = format_weight(get_val(9))  # Net weight from this record
                else:
                    net_wt = ""  # Don't show net weight for first weighment records
            # else: net_wt is already set for manual mode above
            self.table.setItem(row_idx, 7, QTableWidgetItem(net_wt))  # Net Wt
            self.table.setItem(row_idx, 8, QTableWidgetItem(format_amount(get_val(13))))  # Amount
            self.table.setItem(row_idx, 9, QTableWidgetItem(date_str))  # Date
            self.table.setItem(row_idx, 10, QTableWidgetItem(time_str))  # Time

            # Print Button - Moved to column 11
            print_btn = QPushButton("🖨️ Print")
            print_btn.setFixedWidth(75)
            print_btn.setFixedHeight(35)
            print_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            print_btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    font-size: 12px;
                    font-weight: bold;
                    padding: 5px;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
                QPushButton:pressed {
                    background-color: #1f618d;
                }
            """)
            
            # Use data closure
            print_btn.clicked.connect(lambda checked, rd=row_data: self.print_individual_ticket(rd))
            
            # Create a container widget to center the button
            btn_container = QWidget()
            btn_container.setStyleSheet("background-color: transparent;")
            
            btn_layout = QHBoxLayout(btn_container)
            btn_layout.setContentsMargins(3, 3, 3, 3) 
            btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            btn_layout.addWidget(print_btn)
            self.table.setCellWidget(row_idx, 11, btn_container)  # Print button in column 11

            # PDF Download Button - column 12
            pdf_btn = QPushButton("📄 PDF")
            pdf_btn.setFixedWidth(75)
            pdf_btn.setFixedHeight(35)
            pdf_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            pdf_btn.setStyleSheet("""
                QPushButton {
                    background-color: #9b59b6;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    font-size: 12px;
                    font-weight: bold;
                    padding: 5px;
                }
                QPushButton:hover {
                    background-color: #8e44ad;
                }
                QPushButton:pressed {
                    background-color: #7d3c98;
                }
            """)
            pdf_btn.clicked.connect(lambda checked, rd=row_data: self.download_individual_pdf(rd))

            pdf_container = QWidget()
            pdf_container.setStyleSheet("background-color: transparent;")
            pdf_layout = QHBoxLayout(pdf_container)
            pdf_layout.setContentsMargins(3, 3, 3, 3)
            pdf_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            pdf_layout.addWidget(pdf_btn)
            self.table.setCellWidget(row_idx, 12, pdf_container)  # PDF button in column 12

            # Remaining columns shifted to 13, 14
            self.table.setItem(row_idx, 13, QTableWidgetItem(get_val(10)))  # Status
            self.table.setItem(row_idx, 14, QTableWidgetItem(get_val(11)))  # Operator
            
            # Set row height to match default (consistent with header setting)
            # Row height is handled by defaultSectionSize, but we can leave this for consistency


    def update_stats(self):
        today = QDate.currentDate().toString("yyyy-MM-dd")
        
        def get_income(start, end):
            data = self.weighment_model.get_weighments_filtered(start, end)
            total = 0.0
            for row in data:
                try:
                    total += float(row[13]) if row[13] else 0.0
                except (IndexError, ValueError):
                    pass
            return total

        today_inc = get_income(today, today)
        
        # Update today's income for both admin and non-admin
        self.lbl_today_income.layout().itemAt(1).widget().setText(f"Rs. {today_inc:.2f}")
        
        # Calculate filtered income from currently loaded data (all entities matching filter)
        filtered_inc = 0.0
        if hasattr(self, 'data') and self.data:
            for row in self.data:
                try:
                    filtered_inc += float(row[13]) if row[13] else 0.0
                except (IndexError, ValueError):
                    pass
        
        # Update filtered income for both admin and non-admin
        self.lbl_filtered_income.layout().itemAt(1).widget().setText(f"Rs. {filtered_inc:.2f}")
        
        # Update week and month income only for admin
        if self.user_role == 'admin':
            week_start = QDate.currentDate().addDays(-7).toString("yyyy-MM-dd")
            month_start = QDate.currentDate().addDays(-30).toString("yyyy-MM-dd")
            
            week_inc = get_income(week_start, today)
            month_inc = get_income(month_start, today)
            
            self.lbl_week_income.layout().itemAt(1).widget().setText(f"Rs. {week_inc:.2f}")
            self.lbl_month_income.layout().itemAt(1).widget().setText(f"Rs. {month_inc:.2f}")


    def update_analysis(self):
        if not hasattr(self, 'income_chart_figure'):
            return
            
        start_date = self.an_date_from.date().toString("yyyy-MM-dd")
        end_date = self.an_date_to.date().toString("yyyy-MM-dd")
        
        # Update all charts
        self.update_income_chart(start_date, end_date)
        self.update_count_chart(start_date, end_date)
        self.update_customer_chart(start_date, end_date)
    
    def update_income_chart(self, start_date, end_date):
        """Update Daily Income Trend chart with enhanced styling"""
        figure = self.income_chart_figure
        canvas = self.income_chart_canvas
        figure.clear()
        
        ax = figure.add_subplot(111)
        inc_stats = self.weighment_model.get_daily_income_stats(start_date, end_date)
        
        if inc_stats and len(inc_stats) > 0:
            dates = [r[0] for r in inc_stats]
            values = [float(r[1]) if r[1] else 0.0 for r in inc_stats]
            x_pos = range(len(dates))
            
            # Enhanced color scheme: Green gradient (vibrant green theme)
            # Create beautiful green gradient line
            line_color = '#27ae60'  # Rich green
            fill_color_start = '#2ecc71'  # Lighter green
            fill_color_end = '#1abc9c'  # Teal-green
            
            # Enhanced line plot with gradient effect
            ax.plot(x_pos, values, marker='o', linestyle='-', color=line_color, 
                   linewidth=4, markersize=10, markerfacecolor='white', 
                   markeredgewidth=2.5, markeredgecolor=line_color, 
                   zorder=3, label='Daily Income')
            
            # Create beautiful green gradient fill
            if len(values) > 1:
                # Create gradient fill segments with green-to-teal gradient
                for i in range(len(x_pos) - 1):
                    # Use green colormap for smooth gradient
                    gradient_ratio = i / max(1, len(x_pos) - 1)
                    # Blend from green to teal
                    r = int(46 - 26 * gradient_ratio)  # 27ae60 to 1abc9c
                    g = int(174 + 30 * gradient_ratio)
                    b = int(96 + 60 * gradient_ratio)
                    gradient_color = f'#{r:02x}{g:02x}{b:02x}'
                    ax.fill_between([x_pos[i], x_pos[i+1]], 
                                   [values[i], values[i+1]], 
                                   alpha=0.35, 
                                   color=gradient_color,
                                   zorder=1)
            else:
                # Fallback to single color fill
                ax.fill_between(x_pos, values, alpha=0.3, 
                               color=fill_color_start, zorder=1)
            
            # Format dates for x-axis (show only some to avoid crowding)
            step = max(1, len(dates) // 10)
            ax.set_xticks(x_pos[::step])
            ax.set_xticklabels([dates[i] for i in x_pos[::step]], rotation=45, ha='right')
            
            ax.set_ylabel("Income (Rs.)", fontsize=13, fontweight='bold', color='#2c3e50')
            ax.set_xlabel("Date", fontsize=13, fontweight='bold', color='#2c3e50')
            ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.8, color='#95a5a6', zorder=0)
            ax.set_facecolor('#fafbfc')
            
            # Format y-axis with currency
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'₹{int(x):,}' if x >= 1000 else f'₹{int(x)}'))
            
            # Add value annotations on peaks with enhanced styling
            if len(values) > 0:
                max_idx = np.argmax(values)
                ax.annotate(f'₹{int(values[max_idx]):,}', 
                           xy=(max_idx, values[max_idx]),
                           xytext=(max_idx, values[max_idx] + max(values) * 0.1),
                           arrowprops=dict(arrowstyle='->', color='#e67e22', lw=2.5, 
                                         connectionstyle='arc3,rad=0.2'),
                           fontsize=12, fontweight='bold', color='#e67e22',
                           ha='center', bbox=dict(boxstyle='round,pad=0.8', 
                                                 facecolor='#fff9e6', 
                                                 edgecolor='#e67e22', 
                                                 linewidth=2, alpha=0.95))
        else:
            ax.text(0.5, 0.5, "No Data Available", ha='center', va='center', 
                   fontsize=14, color='#7f8c8d', style='italic')
            ax.set_facecolor('#fafbfc')
        
        figure.tight_layout(pad=3.0)
        canvas.draw()
    
    def update_count_chart(self, start_date, end_date):
        """Update Daily Weighments Count chart with enhanced styling"""
        figure = self.count_chart_figure
        canvas = self.count_chart_canvas
        figure.clear()
        
        ax = figure.add_subplot(111)
        # Count weighments by their effective activity date:
        # - Completed/manual tickets by second_weight_time when available
        # - Others by first_weight_time.
        daily_count_query = """
            SELECT date(COALESCE(second_weight_time, first_weight_time)) as day, COUNT(*) 
            FROM weighments 
            WHERE date(COALESCE(second_weight_time, first_weight_time)) BETWEEN ? AND ? 
            GROUP BY day 
            ORDER BY day
        """
        daily_counts = self.weighment_model.execute_query(daily_count_query, (start_date, end_date), fetch_all=True)
        
        if daily_counts and len(daily_counts) > 0:
            dates = [r[0] for r in daily_counts]
            counts = [r[1] for r in daily_counts]
            x_pos = range(len(dates))
            
            # Enhanced color scheme: Orange to Red gradient with vibrant colors
            # Create gradient bars with warm color palette
            colors = plt.cm.Oranges(np.linspace(0.5, 0.95, len(counts)))
            # Alternative: Use a custom gradient from orange to red
            if len(counts) > 1:
                colors = [plt.cm.RdYlGn(0.3 + 0.5 * (i / max(1, len(counts) - 1))) 
                         for i in range(len(counts))]
            
            bars = ax.bar(x_pos, counts, color=colors, edgecolor='#d35400', 
                         linewidth=2, alpha=0.9, zorder=2)
            
            # Add value labels on top of bars
            for i, (bar, count) in enumerate(zip(bars, counts)):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(count)}', ha='center', va='bottom',
                       fontsize=10, fontweight='bold', color='#2c3e50')
            
            # Format dates for x-axis
            step = max(1, len(dates) // 10)
            ax.set_xticks(x_pos[::step])
            ax.set_xticklabels([dates[i] for i in x_pos[::step]], rotation=45, ha='right')
            
            ax.set_ylabel("Number of Weighments", fontsize=13, fontweight='bold', color='#2c3e50')
            ax.set_xlabel("Date", fontsize=13, fontweight='bold', color='#2c3e50')
            ax.grid(True, axis='y', alpha=0.3, linestyle='--', linewidth=0.8, color='#95a5a6', zorder=0)
            ax.set_facecolor('#fafbfc')
        else:
            ax.text(0.5, 0.5, "No Data Available", ha='center', va='center', 
                   fontsize=14, color='#7f8c8d', style='italic')
            ax.set_facecolor('#fafbfc')
        
        figure.tight_layout(pad=3.0)
        canvas.draw()
    
    def update_customer_chart(self, start_date, end_date):
        """Update Top Customers chart with horizontal bar chart"""
        figure = self.customer_chart_figure
        canvas = self.customer_chart_canvas
        figure.clear()
        
        ax = figure.add_subplot(111)
        customer_stats = self.weighment_model.get_customer_stats(start_date, end_date)
        
        if customer_stats and len(customer_stats) > 0:
            # Sort by weight and take top 10
            sorted_stats = sorted(customer_stats, key=lambda x: float(x[1]) if x[1] else 0.0, reverse=True)[:10]
            customers = [r[0] for r in sorted_stats if r[0]]
            weights = [float(r[1]) if r[1] else 0.0 for r in sorted_stats if r[0]]
            
            if len(customers) > 0:
                # Reverse for top-to-bottom display
                customers = customers[::-1]
                weights = weights[::-1]
                y_pos = range(len(customers))
                
                # Create horizontal bars with gradient
                colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(customers)))
                bars = ax.barh(y_pos, weights, color=colors, edgecolor='#2c3e50', 
                              linewidth=1.2, alpha=0.85, zorder=2)
                
                # Add value labels
                for i, (bar, weight) in enumerate(zip(bars, weights)):
                    width = bar.get_width()
                    ax.text(width, bar.get_y() + bar.get_height()/2.,
                           f' {weight:,.0f} kg', ha='left', va='center',
                           fontsize=11, fontweight='bold', color='#2c3e50')
                
                ax.set_yticks(y_pos)
                ax.set_yticklabels(customers, fontsize=11)
                ax.set_xlabel("Total Weight (kg)", fontsize=13, fontweight='bold', color='#2c3e50')
                ax.grid(True, axis='x', alpha=0.3, linestyle='--', linewidth=0.8, color='#95a5a6', zorder=0)
                ax.set_facecolor('#fafbfc')
                
                # Format x-axis
                ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}' if x >= 1000 else f'{int(x)}'))
            else:
                ax.text(0.5, 0.5, "No Customer Data", ha='center', va='center', 
                       fontsize=14, color='#7f8c8d', style='italic')
        else:
            ax.text(0.5, 0.5, "No Data Available", ha='center', va='center', 
                   fontsize=14, color='#7f8c8d', style='italic')
        
        ax.set_facecolor('#fafbfc')
        figure.tight_layout(pad=3.0)
        canvas.draw()

    def print_report(self):
        # Refresh data first to ensure filters match what's printed
        self.load_data()
        
        if not hasattr(self, 'data') or not self.data:
            QMessageBox.warning(self, "No Data", "No data to print.")
            return
            
        start_date = self.date_from.date().toString("yyyy-MM-dd")
        end_date = self.date_to.date().toString("yyyy-MM-dd")
        
        total_count = len(self.data)
        total_income = sum([float(row[13]) if row[13] else 0.0 for row in self.data])
        
        stats = {
            'total_count': total_count,
            'total_income': total_income
        }
        
        # Capture filters
        filters = {
            'vehicle': self.vehicle_input.text().strip(),
            'customer': self.customer_filter.currentText(),
            'material': self.material_filter.currentText()
        }
        
        printer = TicketPrinter()
        if printer.print_report_direct(self.data, start_date, end_date, stats, filters):
             # Toast notification
            toast = ToastNotification("Report sent to printer!", self, duration=2000)
            toast.show()
        else:
            QMessageBox.warning(self, "Print Error", "Failed to print report. Check printer connection.")

    def print_individual_ticket(self, row_data):
        """
        Build ticket_data from this row only (no parent lookup).
        Same source as table display so bill always matches report.
        Row indices: 0=id, 1=ticket_no, 2=vehicle_no, 3=customer, 4=material,
        5=first_weight, 6=first_weight_time, 7=second_weight, 8=second_weight_time,
        9=net_weight, 10=status, 11=operator, 12=is_manual, 13=amount, 14=parent_ticket_no
        """
        try:
            def get_float(idx):
                val = row_data[idx] if len(row_data) > idx else None
                try:
                    return round(float(val), 2) if val is not None else 0.0
                except (ValueError, TypeError):
                    return 0.0

            # Use this row's stored values only (single source of truth)
            first_weight = get_float(5)
            second_weight = get_float(7)
            net_weight = get_float(9)
            first_weight_time = row_data[6] if len(row_data) > 6 else None
            second_weight_time = row_data[8] if len(row_data) > 8 else None

            ticket_data = {
                'ticket_no': row_data[1],
                'vehicle_no': row_data[2],
                'customer_name': row_data[3] if len(row_data) > 3 else "",
                'material_name': row_data[4] if len(row_data) > 4 else "",
                'first_weight': first_weight,
                'first_weight_time': first_weight_time,
                'second_weight': second_weight,
                'second_weight_time': second_weight_time,
                'net_weight': net_weight,
                'operator_name': row_data[11] if len(row_data) > 11 else "",
                'amount': get_float(13),
            }
            # Add company settings for printer
            from database.models import SettingsModel
            settings = SettingsModel()
            ticket_data['company_name'] = settings.get_setting("company_name", "My Company")
            ticket_data['address'] = settings.get_setting("company_address", "")
            ticket_data['city'] = settings.get_setting("company_city", "")

            printer = TicketPrinter()
            if printer.print_ticket_direct(ticket_data):
                toast = ToastNotification(f"Ticket {ticket_data['ticket_no']} sent to printer!", self)
                toast.show()
            else:
                QMessageBox.warning(self, "Print Error", "Failed to print ticket. Check printer connection.")

        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Error", f"Failed to prepare print data: {e}")

    def download_individual_pdf(self, row_data):
        """
        Save the bill for this row as a PDF file.
        Uses the same data source as print_individual_ticket for consistency.
        Row indices: 0=id, 1=ticket_no, 2=vehicle_no, 3=customer, 4=material,
        5=first_weight, 6=first_weight_time, 7=second_weight, 8=second_weight_time,
        9=net_weight, 10=status, 11=operator, 12=is_manual, 13=amount, 14=parent_ticket_no
        """
        try:
            def get_float(idx):
                val = row_data[idx] if len(row_data) > idx else None
                try:
                    return round(float(val), 2) if val is not None else 0.0
                except (ValueError, TypeError):
                    return 0.0

            ticket_data = {
                'ticket_no': row_data[1],
                'vehicle_no': row_data[2],
                'customer_name': row_data[3] if len(row_data) > 3 else "",
                'material_name': row_data[4] if len(row_data) > 4 else "",
                'first_weight': get_float(5),
                'first_weight_time': row_data[6] if len(row_data) > 6 else None,
                'second_weight': get_float(7),
                'second_weight_time': row_data[8] if len(row_data) > 8 else None,
                'net_weight': get_float(9),
                'operator_name': row_data[11] if len(row_data) > 11 else "",
                'amount': get_float(13),
            }

            from database.models import SettingsModel
            settings = SettingsModel()
            ticket_data['company_name'] = settings.get_setting("company_name", "My Company")
            ticket_data['address'] = settings.get_setting("company_address", "")
            ticket_data['city'] = settings.get_setting("company_city", "")

            printer = TicketPrinter()
            temp_pdf = printer.generate_ticket(ticket_data)

            file_name, _ = QFileDialog.getSaveFileName(
                self,
                "Save Ticket PDF",
                f"Ticket_{ticket_data['ticket_no']}.pdf",
                "PDF Files (*.pdf)"
            )
            if file_name:
                import shutil
                shutil.copy(temp_pdf, file_name)
                toast = ToastNotification(f"Ticket {ticket_data['ticket_no']} saved as PDF!", self, duration=2000)
                toast.show()

        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Error", f"Failed to save PDF: {e}")

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save CSV", "report.csv", "CSV Files (*.csv)")
        if not path:
            return
            
        try:
            with open(path, 'w', newline='', encoding='utf-8') as stream:
                writer = csv.writer(stream)
                # Get headers excluding the Print button column (column 13)
                headers = []
                for i in range(self.table.columnCount()):
                    if i != 13:  # Skip Print button column
                        header_item = self.table.horizontalHeaderItem(i)
                        if header_item:
                            headers.append(header_item.text())
                        else:
                            headers.append(f"Column {i}")
                writer.writerow(headers)
                
                for row in range(self.table.rowCount()):
                    row_data = []
                    for col in range(self.table.columnCount()):
                        # Skip print button column (column 13)
                        if col == 13:
                            continue
                        item = self.table.item(row, col)
                        row_data.append(item.text() if item else "")
                    writer.writerow(row_data)
                    
            QMessageBox.information(self, "Success", f"Report exported successfully to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export: {e}")

