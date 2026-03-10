from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
                             QPushButton, QComboBox, QGroupBox, QFormLayout, 
                             QMessageBox, QRadioButton, QButtonGroup, QFileDialog, QCompleter,
                             QScrollArea, QDialog, QTableWidget, QTableWidgetItem, QAbstractItemView,
                             QStyledItemDelegate, QStyleOptionViewItem, QStyle)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QTime, QDate, QObject
from PyQt6.QtGui import QFont, QColor, QBrush, QPainter
from PyQt6.QtWidgets import QSizePolicy
from database.models import WeighmentModel, VehicleModel, CustomerModel, MaterialModel, SettingsModel
from utils.printer import TicketPrinter
import os
import datetime

class ToastNotification(QWidget):
    """Auto-dismissing toast notification widget"""
    def __init__(self, message, parent=None, duration=1000):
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

class _HighlightDelegate(QStyledItemDelegate):
    """Paints item background from BackgroundRole so yellow highlight is visible with Fusion style."""
    def paint(self, painter, option, index):
        table = option.widget
        if table is not None and hasattr(table, "item"):
            item = table.item(index.row(), index.column())
            if item is not None:
                bg = item.data(Qt.ItemDataRole.BackgroundRole)
                if isinstance(bg, QBrush) and bg.style() != Qt.BrushStyle.NoBrush:
                    painter.fillRect(option.rect, bg)
        super().paint(painter, option, index)


class PendingSelectionDialog(QDialog):
    def __init__(self, pending_list, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Select Vehicle Record")
        self.setFixedWidth(900)  # Wider to accommodate more columns
        self.pending_list = pending_list
        self.selected_ticket = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        lbl = QLabel("Multiple records found for this vehicle. Please select one:")
        lbl.setStyleSheet("font-size: 14px; font-weight: bold; padding: 10px;")
        layout.addWidget(lbl)
        
        self.table = QTableWidget()
        self.table.setItemDelegate(_HighlightDelegate(self.table))
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "Ticket No", "Type", "Date", "Time", "First Wt", "Second Wt", "Net Wt", "Amount", "Status"
        ])
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        
        # Set column widths
        self.table.setColumnWidth(0, 80)   # Ticket No
        self.table.setColumnWidth(1, 120)  # Type
        self.table.setColumnWidth(2, 100)  # Date
        self.table.setColumnWidth(3, 90)   # Time
        self.table.setColumnWidth(4, 90)   # First Wt
        self.table.setColumnWidth(5, 90)   # Second Wt
        self.table.setColumnWidth(6, 90)   # Net Wt
        self.table.setColumnWidth(7, 80)   # Amount
        self.table.setColumnWidth(8, 100)  # Status
        self.table.setAlternatingRowColors(False)

        self.table.setRowCount(len(self.pending_list))
        for row, data in enumerate(self.pending_list):
            # data structure: (id, ticket_no, vehicle_no, customer, material, first_weight, first_time, 
            #                  second_weight, second_time, net_weight, status, operator, is_manual, amount, parent_ticket_no)
            # Indices: 0=id, 1=ticket_no, 2=vehicle_no, 3=customer, 4=material, 5=first_weight, 6=first_time,
            #          7=second_weight, 8=second_time, 9=net_weight, 10=status, 11=operator, 12=is_manual, 13=amount, 14=parent_ticket_no
            
            ticket_no = str(data[1]) if data[1] else ""
            is_manual = data[12] if len(data) > 12 else 0
            parent_ticket_no = data[14] if len(data) > 14 else None
            
            # Determine record type
            if is_manual == 1:
                record_type = "Full Manual"
            elif parent_ticket_no is not None:
                record_type = "2nd Weighment"
            else:
                record_type = "1st Weighment"
            
            # Extract date and time
            first_time = str(data[6]) if data[6] else ""
            date_str = ""
            time_str = ""
            if first_time:
                try:
                    if " " in first_time:
                        parts = first_time.split(" ")
                        date_str = parts[0]
                        time_str = parts[1][:8] if len(parts) > 1 else ""
                    else:
                        date_str = first_time
                except:
                    date_str = first_time
            
            first_wt = f"{float(data[5]):.2f}" if data[5] is not None else ""
            second_wt = f"{float(data[7]):.2f}" if data[7] is not None else ""
            net_wt = f"{float(data[9]):.2f}" if data[9] is not None else ""
            amount = f"{float(data[13]):.2f}" if len(data) > 13 and data[13] is not None else "0.00"
            status = str(data[10]) if data[10] else ""

            self.table.setItem(row, 0, QTableWidgetItem(ticket_no))
            self.table.setItem(row, 1, QTableWidgetItem(record_type))
            self.table.setItem(row, 2, QTableWidgetItem(date_str))
            self.table.setItem(row, 3, QTableWidgetItem(time_str))
            self.table.setItem(row, 4, QTableWidgetItem(first_wt))
            self.table.setItem(row, 5, QTableWidgetItem(second_wt))
            self.table.setItem(row, 6, QTableWidgetItem(net_wt))
            self.table.setItem(row, 7, QTableWidgetItem(amount))
            self.table.setItem(row, 8, QTableWidgetItem(status))

            # Highlight key weight cell (yellow): 1st weighment -> First Wt; 2nd/Manual -> Second Wt
            yellow = QColor(255, 249, 196)
            brush = QBrush(yellow)
            if record_type == "1st Weighment":
                cell = self.table.item(row, 4)
                cell.setBackground(brush)
                cell.setData(Qt.ItemDataRole.BackgroundRole, brush)
            elif record_type in ("2nd Weighment", "Full Manual"):
                cell = self.table.item(row, 5)
                cell.setBackground(brush)
                cell.setData(Qt.ItemDataRole.BackgroundRole, brush)
            
        layout.addWidget(self.table)
        
        btn_layout = QHBoxLayout()
        btn_select = QPushButton("Select")
        btn_select.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                font-weight: bold;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        btn_select.clicked.connect(self.accept_selection)
        
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                font-weight: bold;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        btn_cancel.clicked.connect(self.reject)
        
        btn_layout.addWidget(btn_select)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)
        
        self.table.doubleClicked.connect(self.accept_selection)

    def accept_selection(self):
        current_row = self.table.currentRow()
        if current_row >= 0:
            self.selected_ticket = self.pending_list[current_row]
            self.accept()
        else:
            QMessageBox.warning(self, "Selection Required", "Please select a record.")

    def get_selected_ticket(self):
        return self.selected_ticket



class WeighingWidget(QWidget):
    def __init__(self, user_role="operator", username="Operator"):
        super().__init__()
        self.user_role = user_role
        self.username = username
        
        self.weighment_model = WeighmentModel()
        self.vehicle_model = VehicleModel()
        self.customer_model = CustomerModel()
        self.material_model = MaterialModel()
        self.settings_model = SettingsModel()
        
        self.current_weight = 0.0
        self.is_stable = False
        self.operator_name = username
        
        self.captured_weight = None
        self.current_ticket_id = None
        self.pending_ticket_data = None
        self._fetch_in_progress = False  # prevent duplicate dialogs from multiple signals
        
        self.init_ui()
        self.setup_autocomplete()
        # Setup enter navigation after all UI elements are created
        self.setup_enter_navigation()
        self.setup_auto_calculate_net_weight()
        self.update_serial_no()

        # Timer for live time
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_live_time)
        self.timer.start(1000)
        self.update_live_time()

    def init_ui(self):
        main_layout = QHBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Main Layout - Split into Left and Right Panels
        main_layout = QHBoxLayout()
        main_layout.setSpacing(30)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # --- LEFT PANEL (Weight, Time, Mode) ---
        left_panel = QWidget()
        left_panel_layout = QVBoxLayout(left_panel)
        left_panel_layout.setSpacing(20)
        left_panel_layout.setContentsMargins(0, 0, 0, 0)
        
        
        # 1. Enhanced Live Weight Display
        display_frame = QWidget()
        display_frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        display_frame.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #ffffff, stop:1 #f8f9fa);
            border: 3px solid #3498db;
            border-radius: 20px;
            padding: 20px;
        """)
        display_layout = QVBoxLayout(display_frame)
        display_layout.setContentsMargins(30, 30, 30, 30)
        
        self.weight_display = QLabel("0.00 kg")
        self.weight_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.weight_display.setWordWrap(True)
        self.weight_display.setStyleSheet("""
            color: #27ae60; 
            font-family: 'Segoe UI', 'Arial', sans-serif;
            font-size: 90px; 
            font-weight: bold;
            padding: 20px;
            min-height: 120px;
        """)
        display_layout.addWidget(self.weight_display)
        
        # Live Time Display
        self.time_label = QLabel()
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.time_label.setStyleSheet("""
            color: #7f8c8d;
            font-size: 24px;
            font-weight: bold;
            font-family: 'Segoe UI', 'Arial', sans-serif;
            margin-top: 5px;
        """)
        display_layout.addWidget(self.time_label)
        
        left_panel_layout.addWidget(display_frame)
        
        # 2. Enhanced Weighing Mode
        mode_group = QGroupBox("⚖️ Weighing Mode")
        mode_layout = QHBoxLayout()
        mode_layout.setSpacing(20)
        mode_layout.setContentsMargins(15, 15, 15, 15)
        self.rb_first = QRadioButton("📥 First Weight (Gross)")
        self.rb_second = QRadioButton("📤 Second Weight (Tare)")
        self.rb_manual = QRadioButton("📝 Full Manual")
        self.rb_first.setChecked(True)
        
        if self.user_role != 'admin':
            self.rb_manual.setVisible(False)
        
        # Enhanced Radio Button Styling
        radio_style = """
            QRadioButton { 
                font-size: 15px; 
                font-weight: 500;
                padding: 10px 15px;
                color: #2c3e50;
            }
            QRadioButton::indicator { 
                width: 22px; 
                height: 22px;
                border-radius: 11px;
                border: 2px solid #3498db;
                background-color: white;
            }
            QRadioButton::indicator:checked {
                background-color: #3498db;
                border: 2px solid #2980b9;
            }
            QRadioButton:hover {
                color: #3498db;
            }
        """
        self.rb_first.setStyleSheet(radio_style)
        self.rb_second.setStyleSheet(radio_style)
        self.rb_manual.setStyleSheet(radio_style)
        
        self.mode_btn_group = QButtonGroup()
        self.mode_btn_group.addButton(self.rb_first)
        self.mode_btn_group.addButton(self.rb_second)
        self.mode_btn_group.addButton(self.rb_manual)
        
        mode_layout.addWidget(self.rb_first)
        mode_layout.addWidget(self.rb_second)
        mode_layout.addWidget(self.rb_manual)
        mode_group.setLayout(mode_layout)
        left_panel_layout.addWidget(mode_group)
        
        left_panel_layout.addStretch() # Push everything up
        
        # Add Left Panel to Main Layout
        main_layout.addWidget(left_panel, stretch=4) # 40% width

        # --- RIGHT PANEL (Inputs, Buttons) ---
        right_panel = QWidget()
        right_panel_layout = QVBoxLayout(right_panel)
        right_panel_layout.setSpacing(20)
        right_panel_layout.setContentsMargins(0, 0, 0, 0)
        
        self.mode_btn_group.buttonClicked.connect(self.on_mode_changed)

        # 3. Enhanced Input Fields with better visibility
        input_group = QGroupBox("📋 Ticket Details")
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form_layout.setSpacing(18)
        form_layout.setContentsMargins(20, 25, 20, 20)
        
        self.vehicle_input = QLineEdit()
        self.vehicle_input.setPlaceholderText("🚛 Enter Vehicle Number")
        self.vehicle_input.setFixedHeight(42)
        self.vehicle_input.setStyleSheet("font-size: 15px; padding: 10px;")
        self.vehicle_input.textChanged.connect(self._convert_to_uppercase_vehicle)
        self.vehicle_input.returnPressed.connect(self.fetch_vehicle_details)

        self.serial_input = QLineEdit()
        self.serial_input.setPlaceholderText("Serial No")
        self.serial_input.setReadOnly(True)
        self.serial_input.setFixedHeight(42)
        self.serial_input.setStyleSheet("font-size: 15px; padding: 10px; background-color: #f0f0f0; color: #555;")
        
        self.customer_input = QComboBox()
        self.customer_input.setEditable(True)
        self.customer_input.setFixedHeight(42)
        self.customer_input.setStyleSheet("font-size: 15px; padding: 8px;")
        self.customer_input.lineEdit().setPlaceholderText("👤 Select or Enter Customer")
        self.customer_input.lineEdit().textChanged.connect(self._convert_to_uppercase_customer)
        self.populate_customers()
        
        self.material_input = QComboBox()
        self.material_input.setEditable(False)  # Not editable - only predefined options
        self.material_input.setFixedHeight(42)
        self.material_input.setStyleSheet("font-size: 15px; padding: 8px;")
        # Fixed material options: LOAD or EMPTY
        self.material_input.addItems(["LOAD", "EMPTY"])
        
        # New Inputs for Full Manual Mode
        self.gross_weight_input = QLineEdit()
        self.gross_weight_input.setPlaceholderText("Gross Weight")
        self.gross_weight_input.setFixedHeight(42)
        self.gross_weight_input.setStyleSheet("font-size: 15px; padding: 10px;")
        self.gross_weight_input.textChanged.connect(self._convert_to_uppercase_gross)
        self.gross_weight_input.setVisible(False)

        self.tare_weight_input = QLineEdit()
        self.tare_weight_input.setPlaceholderText("Tare Weight")
        self.tare_weight_input.setFixedHeight(42)
        self.tare_weight_input.setStyleSheet("font-size: 15px; padding: 10px;")
        self.tare_weight_input.textChanged.connect(self._convert_to_uppercase_tare)
        self.tare_weight_input.setVisible(False)
        
        # First Weightment Weight display field (for Second Weight mode)
        self.first_weightment_weight_input = QLineEdit()
        self.first_weightment_weight_input.setPlaceholderText("First Weightment Weight")
        self.first_weightment_weight_input.setFixedHeight(42)
        self.first_weightment_weight_input.setReadOnly(True)
        self.first_weightment_weight_input.setStyleSheet("font-size: 15px; padding: 10px; background-color: #e8f5e9; color: #2e7d32; font-weight: bold;")
        self.first_weightment_weight_input.setVisible(False)
        
        # Manual Weight override field (for First/Second Weight modes - Admin only)
        self.manual_weight_input = QLineEdit()
        self.manual_weight_input.setPlaceholderText("Manual Weight Override (Admin)")
        self.manual_weight_input.setFixedHeight(42)
        self.manual_weight_input.setStyleSheet("font-size: 15px; padding: 10px; background-color: #fff9e6;")
        self.manual_weight_input.textChanged.connect(self._convert_to_uppercase_manual_weight)
        self.manual_weight_input.setVisible(True)
        if self.user_role != 'admin':
            self.manual_weight_input.setVisible(False)

        
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("💰 Enter Amount (Fee)")
        self.amount_input.setFixedHeight(42)
        self.amount_input.setStyleSheet("font-size: 15px; padding: 10px;")
        self.amount_input.textChanged.connect(self._convert_to_uppercase_amount)

        self.net_weight_input = QLineEdit()
        self.net_weight_input.setPlaceholderText("Net Weight")
        if self.user_role == 'admin':
            self.net_weight_input.setReadOnly(False)
            self.net_weight_input.setStyleSheet("font-size: 15px; padding: 10px; font-weight: bold;")
        else:
            self.net_weight_input.setReadOnly(True)
            self.net_weight_input.setStyleSheet("font-size: 15px; padding: 10px; background-color: #f0f0f0; color: #333; font-weight: bold;")
        self.net_weight_input.setFixedHeight(42)
        
        # Set up Enter key navigation - will be configured in setup_enter_navigation
        # This will be called after all fields are set up and when mode changes

        
        input_group.setLayout(form_layout)
        form_layout.addRow("Serial No:", self.serial_input)
        form_layout.addRow("Vehicle No:", self.vehicle_input)
        # form_layout.addRow("Customer:", self.customer_input) # Hidden per user request
        self.customer_input.setVisible(False)
        form_layout.addRow("Material:", self.material_input)
        
        # Add manual mode specific rows (hidden by default)
        self.lbl_gross = QLabel("Gross Weight:")
        self.lbl_tare = QLabel("Tare Weight:")
        form_layout.addRow(self.lbl_gross, self.gross_weight_input)
        form_layout.addRow(self.lbl_tare, self.tare_weight_input)
        self.lbl_gross.setVisible(False)
        self.lbl_tare.setVisible(False)

        self.lbl_gross.setVisible(False)
        self.lbl_tare.setVisible(False)

        # First Weightment Weight field (for Second Weight mode)
        self.lbl_first_weightment = QLabel("First Weightment Weight:")
        self.lbl_first_weightment.setVisible(False)
        form_layout.addRow(self.lbl_first_weightment, self.first_weightment_weight_input)
        
        # Manual Weight field (for First/Second Weight modes - Admin only)
        self.lbl_manual_weight = QLabel("Manual Weight:")
        self.lbl_manual_weight.setVisible(self.user_role == 'admin')
        form_layout.addRow(self.lbl_manual_weight, self.manual_weight_input)
        
        form_layout.addRow("Net Weight:", self.net_weight_input)
        form_layout.addRow("Amount:", self.amount_input)
        
        input_group.setLayout(form_layout)
        right_panel_layout.addWidget(input_group)
        
        # 4. Action Buttons - Wrap on smaller screens
        btn_container = QWidget()
        btn_layout = QHBoxLayout(btn_container)
        btn_layout.setSpacing(10)
        btn_layout.setContentsMargins(0, 0, 0, 0)
        
        def create_btn(text, color, handler, icon=""):
            btn = QPushButton(f"{icon} {text}" if icon else text)
            btn.setFixedHeight(55)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {color}; 
                    color: white; 
                    font-size: 16px; 
                    font-weight: bold;
                    border: none;
                    border-radius: 10px;
                    padding: 12px;
                }}
                QPushButton:hover {{
                    background-color: {QColor(color).lighter(115).name()};
                }}
                QPushButton:pressed {{
                    background-color: {QColor(color).darker(115).name()};
                }}
                QPushButton:disabled {{
                    background-color: #bdc3c7;
                    color: #7f8c8d;
                }}
            """)
            btn.clicked.connect(handler)
            return btn
        
        self.btn_capture = create_btn("Capture Weight", "#f39c12", self.capture_weight, "📸")
        self.amount_input.returnPressed.connect(self.btn_capture.click)
        
        self.btn_print = create_btn("Print", "#3498db", self.print_ticket, "🖨️")
        self.btn_print.setEnabled(False)
        
        self.btn_download = create_btn("PDF", "#9b59b6", self.download_pdf, "📄")
        self.btn_download.setEnabled(False)
        
        self.btn_clear = create_btn("Clear", "#95a5a6", self.clear_form, "🗑️")
        
        btn_layout.addWidget(self.btn_capture)
        btn_layout.addWidget(self.btn_print)
        btn_layout.addWidget(self.btn_download)
        btn_layout.addWidget(self.btn_clear)
        btn_layout.addStretch()
        right_panel_layout.addWidget(btn_container)
        
        right_panel_layout.addStretch()
        
        # Add Right Panel to Main Layout
        main_layout.addWidget(right_panel, stretch=6) # 60% width
        


        self.setLayout(main_layout)

    def update_live_time(self):
        current_time = QTime.currentTime().toString("hh:mm:ss AP")
        current_date = QDate.currentDate().toString("dd-MMM-yyyy")
        self.time_label.setText(f"{current_date}  {current_time}")

    def update_serial_no(self):
        try:
            now = datetime.datetime.now()
            # Query for max ticket number for today using the same
            # \"effective date\" rule as ticket generation:
            # - Completed / second-weight tickets -> second_weight_time
            # - First-weight-only tickets        -> first_weight_time
            last_ticket = self.weighment_model.execute_query(
                "SELECT MAX(ticket_no) FROM weighments "
                "WHERE date(COALESCE(second_weight_time, first_weight_time)) = date(?)",
                (now,),
                fetch_one=True
            )
            next_ticket = (last_ticket[0] or 0) + 1
            self.serial_input.setText(str(next_ticket))
        except Exception as e:
            print(f"Error updating serial no: {e}")
            self.serial_input.setText("Error")

    def update_weight(self, weight, is_stable):
        self.current_weight = weight
        self.is_stable = is_stable
        self.weight_display.setText(f"{weight:.2f} kg")
        if is_stable:
            self.weight_display.setStyleSheet("""
                color: #27ae60; 
                font-family: 'Segoe UI', 'Arial', sans-serif;
                font-size: 90px; 
                font-weight: bold;
                padding: 20px;
            """)
        else:
            self.weight_display.setStyleSheet("""
                color: #e74c3c; 
                font-family: 'Segoe UI', 'Arial', sans-serif;
                font-size: 90px; 
                font-weight: bold;
                padding: 20px;
            """)

    def populate_customers(self):
        customers = self.customer_model.get_all()
        if customers:
            self.customer_input.addItems([c[1] for c in customers])

    def populate_materials(self):
        materials = self.material_model.get_all()
        if materials:
            self.material_input.addItems([m[1] for m in materials])

    def setup_autocomplete(self):
        # Vehicle Number Autocomplete with enhanced visibility
        vehicles = self.vehicle_model.get_all()
        if vehicles:
            vehicle_numbers = [v[1] for v in vehicles]  # Assuming column 1 is vehicle_number
            vehicle_completer = QCompleter(vehicle_numbers, self)
            vehicle_completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
            vehicle_completer.setFilterMode(Qt.MatchFlag.MatchContains)
            vehicle_completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
            vehicle_completer.setMaxVisibleItems(10)  # Show up to 10 suggestions
            
            # Style the popup to make it more visible
            popup = vehicle_completer.popup()
            popup.setStyleSheet("""
                QListView {
                    background-color: white;
                    color: #2c3e50;
                    font-size: 14px;
                    border: 2px solid #3498db;
                    selection-background-color: #3498db;
                    selection-color: white;
                    padding: 5px;
                    max-height: 200px;
                }
                QListView::item {
                    padding: 8px;
                    border-bottom: 1px solid #ecf0f1;
                }
                QListView::item:hover {
                    background-color: #ecf0f1;
                }
            """)
            # Limit visible items to prevent hiding content
            vehicle_completer.setMaxVisibleItems(5)
            
            # Adjust popup position to show above when possible
            def adjust_vehicle_popup():
                if popup.isVisible():
                    input_rect = self.vehicle_input.geometry()
                    input_global = self.vehicle_input.mapToGlobal(input_rect.topLeft())
                    widget_global = self.mapToGlobal(self.rect().topLeft())
                    
                    # Calculate available space above
                    space_above = input_global.y() - widget_global.y()
                    popup_height = min(200, popup.sizeHint().height())
                    
                    # If enough space above, show popup above the input
                    if space_above > popup_height + 10:
                        popup.move(
                            input_global.x(),
                            input_global.y() - popup_height
                        )
            
            # Override show event to adjust position
            original_show = popup.showEvent
            def show_event_override(event):
                original_show(event)
                QTimer.singleShot(5, adjust_vehicle_popup)
            
            popup.showEvent = show_event_override
            
            self.vehicle_input.setCompleter(vehicle_completer)
            # Connect signals: activated triggers fetch. 
            # We DO NOT connect editingFinished to avoid double-firing with returnPressed or on dialog focus loss.
            vehicle_completer.activated.connect(self.fetch_vehicle_details)

        
        # Customer Name Autocomplete
        # QComboBox already has built-in completion, but we can enhance it
        customers = self.customer_model.get_all()
        if customers:
            customer_names = [c[1] for c in customers]  # Assuming column 1 is name
            customer_completer = QCompleter(customer_names, self)
            customer_completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
            customer_completer.setFilterMode(Qt.MatchFlag.MatchContains)
            customer_completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
            
            # Style the customer completer popup and prevent hiding content
            customer_popup = customer_completer.popup()
            customer_popup.setStyleSheet("""
                QListView {
                    background-color: white;
                    color: #2c3e50;
                    font-size: 14px;
                    border: 2px solid #3498db;
                    selection-background-color: #3498db;
                    selection-color: white;
                    padding: 5px;
                    max-height: 200px;
                }
                QListView::item {
                    padding: 8px;
                    border-bottom: 1px solid #ecf0f1;
                }
                QListView::item:hover {
                    background-color: #ecf0f1;
                }
            """)
            # Limit visible items to prevent hiding content
            customer_completer.setMaxVisibleItems(5)
            
            # Adjust popup position to show above when possible
            def adjust_customer_popup():
                if customer_popup.isVisible():
                    input_rect = self.customer_input.geometry()
                    input_global = self.customer_input.mapToGlobal(input_rect.topLeft())
                    widget_global = self.mapToGlobal(self.rect().topLeft())
                    
                    # Calculate available space above
                    space_above = input_global.y() - widget_global.y()
                    popup_height = min(200, customer_popup.sizeHint().height())
                    
                    # If enough space above, show popup above the input
                    if space_above > popup_height + 10:
                        customer_popup.move(
                            input_global.x(),
                            input_global.y() - popup_height
                        )
            
            original_customer_show = customer_popup.showEvent
            def customer_show_event_override(event):
                original_customer_show(event)
                QTimer.singleShot(5, adjust_customer_popup)
            
            customer_popup.showEvent = customer_show_event_override
            
            self.customer_input.setCompleter(customer_completer)

    def setup_enter_navigation(self):
        """Set up Enter key navigation for all fields based on current mode"""
        # Safety check: ensure all widgets exist
        if not all(hasattr(self, attr) for attr in ['vehicle_input', 'customer_input', 'material_input', 
                                                     'gross_weight_input', 'tare_weight_input', 
                                                     'net_weight_input', 'amount_input', 'rb_manual', 'rb_second']):
            return  # Widgets not ready yet
        
        # Clear existing connections first - use disconnect with no args to disconnect all
        try:
            self.vehicle_input.returnPressed.disconnect()
        except TypeError:
            pass  # No connections to disconnect
        
        try:
            if self.customer_input.lineEdit():
                self.customer_input.lineEdit().returnPressed.disconnect()
        except (TypeError, AttributeError):
            pass
        
        try:
            self.gross_weight_input.returnPressed.disconnect()
        except TypeError:
            pass
        
        try:
            self.tare_weight_input.returnPressed.disconnect()
        except TypeError:
            pass
        
        try:
            self.net_weight_input.returnPressed.disconnect()
        except TypeError:
            pass
        
        try:
            self.amount_input.returnPressed.disconnect()
        except TypeError:
            pass
        
        # Remove existing Material activated connection
        try:
            self.material_input.activated.disconnect()
        except TypeError:
            pass
        
        # Disconnect manual weight input if it exists
        if hasattr(self, 'manual_weight_input'):
            try:
                self.manual_weight_input.returnPressed.disconnect()
            except TypeError:
                pass
        
        # Vehicle -> Material (Skip Customer)
        def vehicle_enter_handler():
            # In all modes (First, Second, Manual), skip customer and go to material
            self.material_input.setFocus()
            # Try to open the dropdown
            self.material_input.showPopup()
        self.vehicle_input.returnPressed.connect(vehicle_enter_handler)
        
        # Customer -> Material (Kept as backup but effectively unused)
        def customer_enter_handler():
            self.material_input.setFocus()
            self.material_input.showPopup()
        self.customer_input.lineEdit().returnPressed.connect(customer_enter_handler)
        
        # Material -> Next field (depends on mode)
        # For Material ComboBox, handle both activated (selection) and Enter key
        def material_activated_handler():
            # When material is selected from dropdown, move to next field after a short delay
            def move_to_next():
                if self.rb_manual.isChecked() and self.gross_weight_input.isVisible():
                    self.gross_weight_input.setFocus()
                elif hasattr(self, 'manual_weight_input') and self.manual_weight_input.isVisible():
                    self.manual_weight_input.setFocus()
                else:
                    self.amount_input.setFocus()
            QTimer.singleShot(100, move_to_next)
        self.material_input.activated.connect(material_activated_handler)
        
        # Gross Weight (Manual mode only) -> Tare Weight
        def gross_weight_enter_handler():
            if self.rb_manual.isChecked():
                self.tare_weight_input.setFocus()
            else:
                self.amount_input.setFocus()
        self.gross_weight_input.returnPressed.connect(gross_weight_enter_handler)
        
        # Tare Weight (Manual mode only) -> Net Weight
        def tare_weight_enter_handler():
            if self.rb_manual.isChecked():
                # Calculate net weight first
                self.calculate_net_weight()
                self.net_weight_input.setFocus()
            else:
                self.amount_input.setFocus()
        self.tare_weight_input.returnPressed.connect(tare_weight_enter_handler)
        
        # Net Weight -> Amount (or Manual Weight if visible)
        def net_weight_enter_handler():
            if hasattr(self, 'manual_weight_input') and self.manual_weight_input.isVisible():
                self.manual_weight_input.setFocus()
            else:
                self.amount_input.setFocus()
        self.net_weight_input.returnPressed.connect(net_weight_enter_handler)
        
        # Manual Weight -> Amount
        if hasattr(self, 'manual_weight_input'):
            def manual_weight_enter_handler():
                self.amount_input.setFocus()
            self.manual_weight_input.returnPressed.connect(manual_weight_enter_handler)
        
        # Amount -> Capture/Save button
        def amount_enter_handler():
            if self.rb_manual.isChecked():
                # In manual mode, trigger save
                self.save_weighment()
            else:
                # In first/second weight mode, trigger capture
                self.btn_capture.click()
        self.amount_input.returnPressed.connect(amount_enter_handler)
        
        # Also handle Material ComboBox Enter key via event filter
        # Since QComboBox doesn't have returnPressed signal when non-editable
        # Remove old filter if exists
        if hasattr(self, 'material_enter_filter'):
            try:
                self.material_input.removeEventFilter(self.material_enter_filter)
            except:
                pass
        
        class MaterialEnterFilter(QObject):
            def __init__(self, parent_widget):
                super().__init__()
                self.parent = parent_widget
            
            def eventFilter(self, obj, event):
                if obj == self.parent.material_input and event.type() == event.Type.KeyPress:
                    if event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
                        try:
                            # Don't process if dropdown is open
                            view = self.parent.material_input.view()
                            if view and view.isVisible():
                                return False  # Let the dropdown handle it
                        except:
                            pass
                        # Move to next field based on mode
                        try:
                            if self.parent.rb_manual.isChecked():
                                if hasattr(self.parent, 'gross_weight_input') and self.parent.gross_weight_input.isVisible():
                                    self.parent.gross_weight_input.setFocus()
                                else:
                                    self.parent.amount_input.setFocus()
                            elif hasattr(self.parent, 'manual_weight_input') and self.parent.manual_weight_input.isVisible():
                                self.parent.manual_weight_input.setFocus()
                            else:
                                self.parent.amount_input.setFocus()
                            return True
                        except Exception as e:
                            print(f"Error in Material Enter handler: {e}")
                            return False
                return False
        
        self.material_enter_filter = MaterialEnterFilter(self)
        self.material_input.installEventFilter(self.material_enter_filter)

    def _convert_to_uppercase_vehicle(self):
        """Convert vehicle input to uppercase"""
        cursor_pos = self.vehicle_input.cursorPosition()
        self.vehicle_input.blockSignals(True)
        self.vehicle_input.setText(self.vehicle_input.text().upper())
        self.vehicle_input.setCursorPosition(cursor_pos)
        self.vehicle_input.blockSignals(False)
    
    def _convert_to_uppercase_customer(self):
        """Convert customer input to uppercase"""
        cursor_pos = self.customer_input.lineEdit().cursorPosition()
        self.customer_input.lineEdit().blockSignals(True)
        self.customer_input.lineEdit().setText(self.customer_input.lineEdit().text().upper())
        self.customer_input.lineEdit().setCursorPosition(cursor_pos)
        self.customer_input.lineEdit().blockSignals(False)
    
    def _convert_to_uppercase_gross(self):
        """Convert gross weight input to uppercase"""
        cursor_pos = self.gross_weight_input.cursorPosition()
        self.gross_weight_input.blockSignals(True)
        self.gross_weight_input.setText(self.gross_weight_input.text().upper())
        self.gross_weight_input.setCursorPosition(cursor_pos)
        self.gross_weight_input.blockSignals(False)
    
    def _convert_to_uppercase_tare(self):
        """Convert tare weight input to uppercase"""
        cursor_pos = self.tare_weight_input.cursorPosition()
        self.tare_weight_input.blockSignals(True)
        self.tare_weight_input.setText(self.tare_weight_input.text().upper())
        self.tare_weight_input.setCursorPosition(cursor_pos)
        self.tare_weight_input.blockSignals(False)
    
    def _convert_to_uppercase_manual_weight(self):
        """Convert manual weight input to uppercase"""
        cursor_pos = self.manual_weight_input.cursorPosition()
        self.manual_weight_input.blockSignals(True)
        self.manual_weight_input.setText(self.manual_weight_input.text().upper())
        self.manual_weight_input.setCursorPosition(cursor_pos)
        self.manual_weight_input.blockSignals(False)
    
    def _convert_to_uppercase_amount(self):
        """Convert amount input to uppercase"""
        cursor_pos = self.amount_input.cursorPosition()
        self.amount_input.blockSignals(True)
        self.amount_input.setText(self.amount_input.text().upper())
        self.amount_input.setCursorPosition(cursor_pos)
        self.amount_input.blockSignals(False)

    def setup_auto_calculate_net_weight(self):
        """Set up automatic net weight calculation in manual mode"""
        def calculate_net():
            if self.rb_manual.isChecked():
                self.calculate_net_weight()
        
        # Connect gross and tare weight inputs to auto-calculate
        # Note: We need to disconnect the uppercase converter first to avoid conflicts
        try:
            self.gross_weight_input.textChanged.disconnect(self._convert_to_uppercase_gross)
            self.tare_weight_input.textChanged.disconnect(self._convert_to_uppercase_tare)
        except:
            pass
        
        # Reconnect with both uppercase and calculation
        def gross_changed():
            self._convert_to_uppercase_gross()
            calculate_net()
        
        def tare_changed():
            self._convert_to_uppercase_tare()
            calculate_net()
        
        self.gross_weight_input.textChanged.connect(gross_changed)
        self.tare_weight_input.textChanged.connect(tare_changed)

    def calculate_net_weight(self):
        """Calculate net weight from gross and tare weights in manual mode"""
        # Safety check: ensure we're in manual mode and widgets exist
        if not hasattr(self, 'rb_manual') or not self.rb_manual.isChecked():
            return
        
        if not hasattr(self, 'net_weight_input') or not hasattr(self, 'gross_weight_input') or not hasattr(self, 'tare_weight_input'):
            return
        
        # Don't auto-calculate if user is currently editing the net weight field
        try:
            if self.net_weight_input.hasFocus():
                return
        except:
            pass
        
        try:
            gross_text = self.gross_weight_input.text().strip()
            tare_text = self.tare_weight_input.text().strip()
            
            # Only calculate if both values are provided and valid
            if gross_text and tare_text:
                try:
                    gross = float(gross_text)
                    tare = float(tare_text)
                    net = abs(gross - tare)  # Net weight is absolute difference
                    # Update net weight field with calculated value
                    self.net_weight_input.setText(f"{net:.2f}")
                except ValueError:
                    # Invalid number format, don't update
                    pass
        except Exception as e:
            # Any error, don't update (silently fail)
            print(f"Error calculating net weight: {e}")
            pass

    def on_mode_changed(self):
        if self.rb_second.isChecked():
            self.customer_input.setEnabled(False)
            # Material field stays enabled for second weight to allow LOAD/EMPTY changes
            self.toggle_manual_inputs(False)
            # Show first weightment weight field in second weight mode
            if hasattr(self, 'first_weightment_weight_input'):
                self.first_weightment_weight_input.setVisible(True)
            if hasattr(self, 'lbl_first_weightment'):
                self.lbl_first_weightment.setVisible(True)
        elif self.rb_manual.isChecked():
            self.customer_input.setEnabled(True)
            self.material_input.setEnabled(True)
            self.toggle_manual_inputs(True)
            # Hide first weightment weight field in manual mode
            if hasattr(self, 'first_weightment_weight_input'):
                self.first_weightment_weight_input.setVisible(False)
            if hasattr(self, 'lbl_first_weightment'):
                self.lbl_first_weightment.setVisible(False)
        else: # First Weight
            self.customer_input.setEnabled(True)
            self.material_input.setEnabled(True)
            self.toggle_manual_inputs(False)
            # Hide first weightment weight field in first weight mode
            if hasattr(self, 'first_weightment_weight_input'):
                self.first_weightment_weight_input.setVisible(False)
            if hasattr(self, 'lbl_first_weightment'):
                self.lbl_first_weightment.setVisible(False)
        
        # Re-setup navigation when mode changes (only if UI is fully initialized)
        if hasattr(self, 'amount_input') and self.amount_input is not None:
            try:
                self.setup_enter_navigation()
            except Exception as e:
                print(f"Error setting up navigation: {e}")

    def toggle_manual_inputs(self, show_manual):
        """Show/Hide inputs for Full Manual Mode"""
        self.gross_weight_input.setVisible(show_manual)
        self.tare_weight_input.setVisible(show_manual)
        self.lbl_gross.setVisible(show_manual)
        self.lbl_tare.setVisible(show_manual)
        
        # Manual weight override field: visible in first/second weight modes, hidden in full manual mode
        show_manual_weight = not show_manual and self.user_role == 'admin'
        if hasattr(self, 'manual_weight_input'):
            self.manual_weight_input.setVisible(show_manual_weight)
        if hasattr(self, 'lbl_manual_weight'):
            self.lbl_manual_weight.setVisible(show_manual_weight)
        
        if show_manual:
            # In manual mode: net weight is auto-calculated, but admin can override if needed
            # For better UX, make it read-only by default (auto-calculated)
            # Admin can still edit if absolutely necessary, but calculation happens automatically
            if self.user_role == 'admin':
                # Admin can override, but it's auto-calculated initially
                self.net_weight_input.setReadOnly(False)
                self.net_weight_input.setStyleSheet("font-size: 15px; padding: 10px; font-weight: bold; background-color: #fff9e6;")
            else:
                # Operator: read-only, auto-calculated
                self.net_weight_input.setReadOnly(True)
                self.net_weight_input.setStyleSheet("font-size: 15px; padding: 10px; background-color: #f0f0f0; color: #333; font-weight: bold;")
            # Calculate net weight if gross and tare are already entered
            self.calculate_net_weight()
        else:
            # Not in manual mode: restore normal behavior
            if self.user_role == 'admin':
                self.net_weight_input.setReadOnly(False) 
                self.net_weight_input.setStyleSheet("font-size: 15px; padding: 10px; font-weight: bold;")
            else:
                self.net_weight_input.setReadOnly(True)
                self.net_weight_input.setStyleSheet("font-size: 15px; padding: 10px; background-color: #f0f0f0; color: #333; font-weight: bold;")

    def fetch_vehicle_details(self):
        # Guard against re-entrancy caused by multiple signals firing
        if self._fetch_in_progress:
            return
        self._fetch_in_progress = True
        vehicle_no = self.vehicle_input.text().strip()
        if not vehicle_no:
            self._fetch_in_progress = False
            return
            
        # Check if there are any records for this vehicle
        # In Second Weight mode, show ALL records (1st, 2nd, manual) from all dates
        if self.rb_second.isChecked():
            # Get ALL records for this vehicle (not just today's pending)
            all_records = self.weighment_model.get_all_vehicle_records(vehicle_no)
            
            if all_records:
                if len(all_records) == 1:
                    # Case 1: Single record found
                    record = all_records[0]
                    # Determine record type for display
                    is_manual = record[12] if len(record) > 12 else 0
                    parent_ticket_no = record[14] if len(record) > 14 else None
                    
                    if is_manual == 1:
                        record_type = "Full Manual"
                    elif parent_ticket_no is not None:
                        record_type = "2nd Weighment"
                    else:
                        record_type = "1st Weighment"
                    
                    # Ask user if they want to use this record
                    reply = QMessageBox.question(
                        self, 
                        "Record Found", 
                        f"Found {record_type} record (Ticket #{record[1]}) for {vehicle_no}.\nFirst Weight: {record[5]} kg\nStatus: {record[10]}\n\nUse this record for second weight?",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                        QMessageBox.StandardButton.Yes
                    )
                    
                    if reply == QMessageBox.StandardButton.Yes:
                        self.load_pending_ticket(record)
                    else:
                        self.customer_input.setFocus()
                else:
                    # Case 2: Multiple records found - show selection dialog
                    dialog = PendingSelectionDialog(all_records, self)
                    if dialog.exec():
                        selected_ticket = dialog.get_selected_ticket()
                        if selected_ticket:
                            self.load_pending_ticket(selected_ticket)
                    else:
                        self.customer_input.setFocus()

            else:
                # No records found for this vehicle
                QMessageBox.information(self, "Not Found", f"No records found for vehicle {vehicle_no}.\n\nYou can proceed with a new first weighment.")
                # Switch to First Weight mode
                self.rb_first.setChecked(True)
                self.on_mode_changed()

            
            # If first weight, move to customer
            if self.rb_first.isChecked():
                self.customer_input.setFocus()

        # Allow future fetches
        self._fetch_in_progress = False

    def load_pending_ticket(self, pending_data):
        """Helper to load pending ticket data into form"""
        from logger import log
        
        self.pending_ticket_data = pending_data
        # Proceed to second weight
        self.rb_second.setChecked(True)
        self.on_mode_changed()
        
        # pending structure: (id, ticket_no, vehicle_no, customer, material, first_weight, first_time,
        #                     second_weight, second_time, net_weight, status, operator, is_manual, amount, parent_ticket_no)
        # Indices: 0=id, 1=ticket_no, 2=vehicle_no, 3=customer, 4=material, 5=first_weight, 6=first_time,
        #          7=second_weight, 8=second_time, 9=net_weight, 10=status, 11=operator, 12=is_manual, 13=amount, 14=parent_ticket_no
        
        # Populate customer and material fields
        self.customer_input.setCurrentText(pending_data[3] or "")
        self.material_input.setCurrentText(pending_data[4] or "")
        
        # Rule: first weight of current bill = second weight of selected entity (when selected is 2nd or manual)
        # so that chained weighments are correct (e.g. 1st -> 2nd A -> 2nd B: B's first = A's second)
        is_manual = pending_data[12] if len(pending_data) > 12 else 0
        parent_ticket_no = pending_data[14] if len(pending_data) > 14 else None

        weight_to_use = None
        weight_source = ""

        if parent_ticket_no is not None:
            # Selected row is a 2nd weighment: use its second_weight as first_weight of current bill
            if pending_data[7] is not None:
                weight_to_use = round(float(pending_data[7]), 2)
                weight_source = "second weight from selected 2nd weighment"
                log(f"Loading 2nd weighment. Using second_weight ({weight_to_use}) as first_weight for current bill")
            else:
                weight_to_use = round(float(pending_data[5] or 0), 2)
                weight_source = "first weight (fallback)"
        elif is_manual == 1:
            if pending_data[7] is not None:
                weight_to_use = round(float(pending_data[7]), 2)
                weight_source = "tare weight from selected manual entry"
                log(f"Loading manual entry. Using tare ({weight_to_use}) as first_weight for current bill")
            else:
                weight_to_use = round(float(pending_data[5] or 0), 2)
                weight_source = "gross weight (fallback)"
        else:
            # 1st weighment: use its first_weight as first weight of current bill
            weight_to_use = round(float(pending_data[5] or 0), 2)
            weight_source = "first weight from 1st weighment"
            log(f"Loading 1st weighment. Using first_weight ({weight_to_use})")
        
        # Update the pending_ticket_data to reflect the weight we're using
        # We need to modify index 5 (first_weight) to be the weight we want to use
        pending_data_list = list(pending_data)
        pending_data_list[5] = weight_to_use
        self.pending_ticket_data = tuple(pending_data_list)
        
        # Display the weight in the UI
        if hasattr(self, 'first_weightment_weight_input') and weight_to_use is not None:
            self.first_weightment_weight_input.setText(f"{weight_to_use:.2f} kg")
            log(f"Displayed first weight: {weight_to_use:.2f} kg (from {weight_source})")
        
        self.amount_input.setFocus() # Jump to amount for second weight

    def focus_next_after_material(self):
        self.amount_input.setFocus()


    def capture_weight(self):
        # In Full Manual Mode, 'Capture' acts as 'Save' directly
        if self.rb_manual.isChecked():
            self.save_weighment()
            return
            
        # Lock the current weight
        weight = self.current_weight
        
        # Manual override for admin (in first/second weight modes)
        if self.manual_weight_input.text() and self.user_role == 'admin' and not self.rb_manual.isChecked():
            try:
                manual_weight = float(self.manual_weight_input.text())
                if manual_weight > 0:
                    weight = manual_weight
            except ValueError:
                pass  # Use serial weight if manual input is invalid

        if weight <= 0:
            QMessageBox.warning(self, "Error", "Weight must be greater than 0")
            return
            
        # Auto-calculate Net Weight if in Second Weight Mode (rounded to match DB/bill)
        if self.rb_second.isChecked() and self.pending_ticket_data:
            first_weight = float(self.pending_ticket_data[5]) if self.pending_ticket_data[5] is not None else 0.0
            net_weight = round(abs(first_weight - weight), 2)
            self.net_weight_input.setText(f"{net_weight:.2f}")
        
        # For First Weight Mode: Net weight will be calculated during second weighment
        # Do not set net_weight here as it requires both weights



        
        # Auto-save vehicle and customer to master tables
        vehicle_no = self.vehicle_input.text().strip()
        customer_name = self.customer_input.currentText().strip()

        if vehicle_no:
            self.vehicle_model.add_if_not_exists(vehicle_no)

        if customer_name:
            self.customer_model.add_if_not_exists(customer_name)

        # Refresh autocomplete to include newly added entries
        self.setup_autocomplete()
            
        self.captured_weight = weight
        self.weight_display.setText(f"{weight:.2f} kg (LOCKED)")
        self.weight_display.setStyleSheet("""
            color: #e67e22; 
            font-family: 'Segoe UI', 'Arial', sans-serif;
            font-size: 70px; 
            font-weight: bold;
            padding: 20px;
        """)
        
        self.btn_capture.setEnabled(False)
        self.btn_print.setEnabled(True) # Enable print immediately
        self.btn_capture.setEnabled(False)
        self.btn_print.setEnabled(True) # Enable print immediately
        # self.manual_weight_input.setEnabled(False) # Removed
        
    def save_weighment(self):
        from logger import log
        # Only require captured_weight if NOT in manual mode
        if self.captured_weight is None and not self.rb_manual.isChecked():
            return
            
        # Prevent duplicate saves
        if self.current_ticket_id is not None:
            return

        vehicle_no = self.vehicle_input.text().strip()
        customer = self.customer_input.currentText()
        material = self.material_input.currentText()
        weight = self.captured_weight
        
        if not vehicle_no:
            QMessageBox.warning(self, "Error", "Please enter Vehicle Number")
            return

        try:
            amount = float(self.amount_input.text()) if self.amount_input.text() else 0.0
        except ValueError:
            QMessageBox.warning(self, "Error", "Invalid Amount")
            return

        ticket_id = None
        
        if self.rb_first.isChecked():
            # First Weight
            ticket_id = self.weighment_model.create_ticket(vehicle_no, customer, material, weight, self.operator_name, amount=amount)
            
            # NOTE: Do NOT set net_weight for first weighment
            # Net weight should only be calculated when both weights are available (during second weighment)
            # Removed: self.weighment_model.update_first_weighment_net_weight(ticket_id, weight)
            
            # Get ticket_no for display
            ticket_row = self.weighment_model.execute_query("SELECT ticket_no FROM weighments WHERE id = ?", (ticket_id,), fetch_one=True)
            ticket_no = ticket_row[0] if ticket_row else ticket_id
            # Show toast notification
            toast = ToastNotification(f"First Weight Saved. Ticket #{ticket_no}", self, duration=2000)
            toast.show()
            
            # Update serial number after creating ticket
            self.update_serial_no()
            
        elif self.rb_second.isChecked():
            # Second Weight
            # Use the pending ticket data we fetched earlier if available
            pending = self.pending_ticket_data
            
            # Fallback if somehow pending data wasn't set (e.g. manual switch without fetch)
            if not pending:
                from logger import log
                log(f"PENDING DATA MISSING for {vehicle_no}. Attempting fallback search...")
                
                # 1. Try to find ANY pending ticket for this vehicle (any date)
                # This fixes the issue where yesterday's trucks couldn't be weighed out if not explicitly loaded
                pending_ticket = self.weighment_model.get_pending_vehicle(vehicle_no)
                
                if pending_ticket:
                    log(f"Fallback: Found pending ticket #{pending_ticket[1]} (ID: {pending_ticket[0]})")
                    pending = pending_ticket
                    self.pending_ticket_data = pending
                else:
                    # 2. If no strict 'Pending' status found, maybe it's a re-weighment of a completed ticket from today?
                    # (Original logic fallback)
                    log("Fallback: No strictly 'Pending' ticket found. Checking today's vehicles...")
                    pending_list = self.weighment_model.get_pending_vehicles_today(vehicle_no)
                    
                    if pending_list and len(pending_list) == 1:
                        pending = pending_list[0]
                        log(f"Fallback: Found one today-ticket (Status: {pending[10]})")
                    elif pending_list and len(pending_list) > 1:
                        # Ambiguous tickets found during fallback - Show selection dialog
                        log("Fallback: Multiple tickets found. Showing dialog.")
                        dialog = PendingSelectionDialog(pending_list, self)
                        if dialog.exec():
                            selected_ticket = dialog.get_selected_ticket()
                            if selected_ticket:
                                pending = selected_ticket
                                self.pending_ticket_data = pending
                            else:
                                log("Fallback: User cancelled dialog.")
                                return 
                        else:
                            log("Fallback: Dialog rejected.")
                            return
                    else:
                        log("Fallback: No tickets found at all.")
                        QMessageBox.warning(self, "Error", "No pending weighment found for this vehicle.")
                        return
            
            try:
                first_ticket_id = pending[0]  # Use ID (index 0)
                first_weight = float(pending[5]) if pending[5] is not None else 0.0
                
                # Net weight = |first_weight - second_weight|, rounded for consistency with DB/bill
                net_weight = round(abs(first_weight - weight), 2)
                self.net_weight_input.setText(f"{net_weight:.2f}")
                
                # Allow admin to override net weight manually if needed
                if self.user_role == 'admin' and self.net_weight_input.text():
                    try:
                        manual_net = float(self.net_weight_input.text())
                        net_weight = round(manual_net, 2)
                    except ValueError:
                        pass
                
                log(f"Completing ticket ID {first_ticket_id}. First Weight: {first_weight}, 2nd Weight: {weight}, Calculated Net: {net_weight}")
                
                # Create new ticket for second weighment
                # Pass first_weight as override to ensure correct weight is used
                # (this is important when chaining weighments - e.g., using second weight from a 2nd weighment)
                new_ticket_id = self.weighment_model.complete_ticket(
                    first_ticket_id=first_ticket_id,
                    vehicle_no=vehicle_no,
                    customer=customer,
                    material=material,
                    second_weight=weight,
                    net_weight=net_weight,
                    operator=self.operator_name,
                    amount=amount,
                    first_weight_override=first_weight  # Use the weight from pending_ticket_data
                )
                
                log(f"Ticket completed. New ID: {new_ticket_id}")
                
                # Get ticket_no for display
                ticket_row = self.weighment_model.execute_query("SELECT ticket_no FROM weighments WHERE id = ?", (new_ticket_id,), fetch_one=True)
                new_ticket_no = ticket_row[0] if ticket_row else new_ticket_id
                
                # Show notification
                toast = ToastNotification(f"Second Weight Completed. Ticket #{new_ticket_no}", self, duration=2000)
                toast.show()
                
                # Update serial number after creating ticket
                self.update_serial_no()
                
                # Print Ticket
                self.current_ticket_id = new_ticket_id
                self.btn_print.setEnabled(True)
                self.btn_download.setEnabled(True)
                self.btn_capture.setEnabled(False)
                return # Exit early to prevent overwriting current_ticket_id with None
            except Exception as e:
                from logger import log
                log(f"EXCEPTION in save_weighment (2nd): {e}")
                import traceback
                traceback.print_exc()
                QMessageBox.critical(self, "Save Error", f"Error saving weighment: {e}")
                return
            
            # Auto-print if needed? (User didn't specify, stick to button)
            
        elif self.rb_manual.isChecked():
            # Full Manual Mode
            try:
                gross_wt = float(self.gross_weight_input.text() or 0)
                tare_wt = float(self.tare_weight_input.text() or 0)
                # Net weight should be auto-calculated, but use input value if admin overrode it
                net_wt_text = self.net_weight_input.text().strip()
                if net_wt_text:
                    net_wt = float(net_wt_text)
                else:
                    # Auto-calculate if not set
                    net_wt = abs(gross_wt - tare_wt)
                    self.net_weight_input.setText(f"{net_wt:.2f}")
            except ValueError:
                QMessageBox.warning(self, "Error", "Invalid weight values")
                return

            if gross_wt <= 0 or tare_wt < 0:
                 QMessageBox.warning(self, "Error", "Gross weight must be greater than 0, and tare weight cannot be negative")
                 return
            
            # Ensure net weight is not negative
            if net_wt < 0:
                QMessageBox.warning(self, "Error", "Net weight cannot be negative")
                return
                 
            record_id, ticket_no = self.weighment_model.create_manual_ticket(
                vehicle_no=vehicle_no,
                customer=customer,
                material=material,
                gross_weight=gross_wt,
                tare_weight=tare_wt,
                net_weight=net_wt,
                operator=self.operator_name,
                amount=amount
            )
            
            self.current_ticket_id = record_id # Store ID for printing
            
            toast = ToastNotification(f"Manual Ticket Saved. Ticket #{ticket_no}", self, duration=2000)
            toast.show()
            
            # Update serial number after creating ticket
            self.update_serial_no()
            
            self.btn_capture.setEnabled(False)
            self.btn_print.setEnabled(True) # Enable print button
            self.btn_download.setEnabled(True)
            
            # Do NOT clear form automatically. Let user print first.
            # self.clear_form()
            return  # Exit early for manual mode - ID already set above
            
        # For First/Second weight modes only
        self.current_ticket_id = ticket_id
        self.btn_print.setEnabled(True)
        self.btn_download.setEnabled(True)

    def print_ticket(self):
        """
        Print the current ticket.
        Simplified version that directly uses database values without complex parent/child logic.
        This matches the approach used in reports_widget.py which works correctly.
        """
        from logger import log
        log(f"Starting print_ticket. Current ID: {self.current_ticket_id}")
        
        # Ensure we have a ticket to print
        if not self.current_ticket_id:
            log("No ID. Attempting save...")
            # Try to save if not saved
            self.save_weighment()
            
        if not self.current_ticket_id:
            log("Still no ID after save. Aborting.")
            return
        
        try:
            log(f"Querying ticket ID: {self.current_ticket_id}")
            # Query the ticket data by ID
            row = self.weighment_model.execute_query(
                "SELECT * FROM weighments WHERE id = ?", 
                (self.current_ticket_id,), 
                fetch_one=True
            )
            
            if not row:
                log("Ticket not found in DB.")
                QMessageBox.warning(self, "Error", "Ticket not found for printing")
                return
            
            log(f"Ticket found. Ticket No: {row[1]}, First Wt: {row[5]}, Second Wt: {row[7]}, Net Wt: {row[9]}")
            
            # Helper function to safely convert to float
            def get_float(idx):
                """Safely extract float value from row data."""
                val = row[idx]
                try:
                    return float(val) if val is not None else 0.0
                except (ValueError, TypeError):
                    return 0.0
            
            # Simple direct mapping - same approach as reports_widget.py
            # This is the correct approach: trust the database values
            # The complete_ticket() method already stores all values correctly
            ticket_data = {
                'ticket_no': row[1],                    # Ticket number
                'vehicle_no': row[2],                   # Vehicle number
                'customer_name': row[3],                # Customer name
                'material_name': row[4],                # Material name
                'first_weight': get_float(5),           # First weight
                'first_weight_time': row[6],            # First weight time
                'second_weight': get_float(7),          # Second weight
                'second_weight_time': row[8],           # Second weight time
                'net_weight': get_float(9),             # Net weight
                'operator_name': row[11],               # Operator name
                'amount': get_float(13),                # Amount
                'company_name': self.settings_model.get_setting("company_name", "My Company"),
                'address': self.settings_model.get_setting("company_address", ""),
                'city': self.settings_model.get_setting("company_city", "")
            }
            
            log(f"Ticket data prepared: ticket_no={ticket_data['ticket_no']}, "
                f"first_wt={ticket_data['first_weight']}, second_wt={ticket_data['second_weight']}, "
                f"net_wt={ticket_data['net_weight']}, amount={ticket_data['amount']}")
            
            log("Initializing printer...")
            printer = TicketPrinter()
            
            # Generate PDF
            printer.generate_ticket(ticket_data)
            log("PDF Generated.")
            
            # Print Direct
            log("Calling print_ticket_direct...")
            success = printer.print_ticket_direct(ticket_data)
            log(f"Print result: {success}")
            
            if success:
                toast = ToastNotification("Ticket printed successfully!", self, duration=1000)
                toast.show()
                # Clear form ONLY after successful print
                self.clear_form()
            else:
                log("Print failed (returned False).")
                QMessageBox.critical(self, "Printing Failed", 
                    "Could not print to printer.\\nPlease check:\\n1. Printer on/connected\\n2. Default printer selected in Settings\\n3. Paper loaded")

        except Exception as e:
            log(f"EXCEPTION in print_ticket: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Print Error", f"An unexpected error occurred: {e}")



    def download_pdf(self):
        if not self.current_ticket_id:
            return
        row = self.weighment_model.execute_query(
            "SELECT * FROM weighments WHERE id = ?",
            (self.current_ticket_id,),
            fetch_one=True
        )
        if not row:
            return
        # Use this row only (same as print_ticket / reports) for consistent bill data
        def get_float(idx):
            val = row[idx] if len(row) > idx else None
            try:
                return round(float(val), 2) if val is not None else 0.0
            except (ValueError, TypeError):
                return 0.0
        ticket_data = {
            'ticket_no': row[1],
            'vehicle_no': row[2],
            'customer_name': row[3] if len(row) > 3 else "",
            'material_name': row[4] if len(row) > 4 else "",
            'first_weight': get_float(5),
            'first_weight_time': row[6],
            'second_weight': get_float(7),
            'second_weight_time': row[8] if len(row) > 8 else None,
            'net_weight': get_float(9),
            'operator_name': row[11] if len(row) > 11 else "",
            'amount': get_float(13),
            'company_name': self.settings_model.get_setting("company_name", "My Company"),
            'address': self.settings_model.get_setting("company_address", ""),
            'city': self.settings_model.get_setting("company_city", "")
        }
        
        printer = TicketPrinter()
        # Ensure PDF exists in temp
        temp_pdf = printer.generate_ticket(ticket_data)
        
        file_name, _ = QFileDialog.getSaveFileName(self, "Save Ticket PDF",
                                                 f"Ticket_{ticket_data['ticket_no']}.pdf",
                                                 "PDF Files (*.pdf)")
        if file_name:
            try:
                import shutil
                shutil.copy(temp_pdf, file_name)
                QMessageBox.information(self, "Success", f"Ticket saved to {file_name}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save PDF: {e}")


    def clear_form(self):
        self.vehicle_input.clear()
        self.customer_input.setCurrentIndex(-1)
        self.material_input.setCurrentIndex(-1)
        if hasattr(self, 'manual_weight_input'):
            self.manual_weight_input.clear()
        if hasattr(self, 'first_weightment_weight_input'):
            self.first_weightment_weight_input.clear()
        self.net_weight_input.clear()
        self.amount_input.clear()
        self.gross_weight_input.clear()
        self.tare_weight_input.clear()
        
        self.captured_weight = None
        self.current_ticket_id = None
        self.pending_ticket_data = None
        
        self.btn_capture.setEnabled(True)
        self.btn_print.setEnabled(False)
        self.btn_download.setEnabled(False)
        if hasattr(self, 'manual_weight_input'):
            self.manual_weight_input.setEnabled(self.user_role == 'admin')
        
        # Reset Weight Display
        self.weight_display.setText(f"{self.current_weight:.2f} kg")
        self.weight_display.setStyleSheet("""
            color: #27ae60; 
            font-family: 'Segoe UI', 'Arial', sans-serif;
            font-size: 90px; 
            font-weight: bold;
            padding: 20px;
        """)
        
        # Reset to First Weight default (or stay in Manual?)
        # Typically better to reset to sane default
        if self.rb_manual.isChecked():
            # If in manual mode, maybe stay there?
            pass
        else:
            self.rb_first.setChecked(True)
            self.on_mode_changed()

