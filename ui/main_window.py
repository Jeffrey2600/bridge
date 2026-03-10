from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QListWidget, QStackedWidget, QLabel, QPushButton, QStatusBar, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QIcon
from ui.weighing_widget import WeighingWidget
from ui.masters.masters_widget import MastersWidget
from ui.reports_widget import ReportsWidget
from ui.settings_widget import SettingsWidget
from hardware.serial_manager import SerialManager
from config import DEFAULT_PORT, DEFAULT_BAUD_RATE, DEFAULT_PARITY, DEFAULT_DATA_BITS
from database.models import SettingsModel
import serial
import os

class MainWindow(QMainWindow):
    def __init__(self, user_role, username):
        super().__init__()
        self.user_role = user_role
        self.username = username
        
        self.setWindowTitle(f"Weighbridge System - {username} ({user_role})")
        self.setGeometry(100, 100, 1200, 800)
        
        self.serial_manager = SerialManager()
        self.serial_manager.weight_received.connect(self.on_weight_received)
        self.serial_manager.error_occurred.connect(self.on_serial_error)
        self.serial_manager.connection_status.connect(self.on_connection_status)
        self.serial_manager.raw_data_received.connect(self.on_raw_data_received)
        
        # Set window icon
        icon_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "app_icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.init_ui()
        
        # Auto-connect serial on startup
        self.auto_connect_serial()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Enhanced Sidebar - Reduced width by 20% (260px -> 208px)
        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(208)
        self.sidebar.setStyleSheet("""
            QListWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2c3e50, stop:1 #34495e);
                color: #ecf0f1;
                font-size: 16px;
                font-weight: 500;
                border: none;
                outline: none;
            }
            QListWidget::item {
                padding: 18px 25px;
                border-left: 5px solid transparent;
                border-radius: 0px;
                margin: 2px 5px;
            }
            QListWidget::item:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3498db, stop:1 #2980b9);
                border-left: 5px solid #2ecc71;
                color: white;
                font-weight: bold;
                border-radius: 8px;
            }
            QListWidget::item:hover {
                background-color: #3e5871;
                border-left: 5px solid #3498db;
                border-radius: 8px;
            }
        """)
        
        self.sidebar.addItem("   ⚖️  Weighing")
        self.sidebar.addItem("   📊  Reports")
        
        if self.user_role == 'admin':
            self.sidebar.addItem("   🗂️  Masters")
            self.sidebar.addItem("   ⚙️  Settings")

        self.sidebar.currentRowChanged.connect(self.change_page)
        main_layout.addWidget(self.sidebar)

        # Main Content Area
        content_layout = QVBoxLayout()
        
        # Enhanced Header / Top Bar
        header = QWidget()
        header.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #3498db, stop:1 #2980b9);
            border-bottom: 3px solid #2c3e50;
        """)
        header.setFixedHeight(80)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(25, 0, 25, 0)
        
        # Logo in header
        logo_label = QLabel()
        logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "logo.png")
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            # Scale logo for header (smaller size)
            scaled_pixmap = pixmap.scaled(120, 60, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(scaled_pixmap)
            header_layout.addWidget(logo_label)
        
        self.title_label = QLabel("⚖️ Weighing Operation")
        self.title_label.setStyleSheet("""
            font-size: 24px; 
            font-weight: bold; 
            color: white;
            padding: 5px;
            margin-left: 15px;
        """)
        header_layout.addWidget(self.title_label)
        
        header_layout.addStretch()
        
        # Serial Status with enhanced styling
        self.serial_status_label = QLabel("🔌 Serial: Disconnected")
        self.serial_status_label.setStyleSheet("""
            color: #f39c12; 
            font-weight: bold; 
            font-size: 14px; 
            margin-right: 15px;
            padding: 8px 15px;
            background-color: rgba(255, 255, 255, 0.2);
            border-radius: 6px;
        """)
        header_layout.addWidget(self.serial_status_label)
        
        self.connect_btn = QPushButton("🔗 Connect Serial")
        self.connect_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.connect_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        self.connect_btn.clicked.connect(self.toggle_serial)
        header_layout.addWidget(self.connect_btn)
        
        self.logout_btn = QPushButton("🚪 Logout")
        self.logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c; 
                color: white; 
                font-weight: bold;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        self.logout_btn.clicked.connect(self.logout)
        header_layout.addWidget(self.logout_btn)
        
        content_layout.addWidget(header)
        
        self.logout_requested = False

        # Stacked Widget for Pages with proper sizing
        self.pages = QStackedWidget()
        self.pages.setMinimumWidth(800)  # Ensure minimum width for proper layout
        
        self.weighing_page = WeighingWidget(self.user_role, self.username)
        self.reports_page = ReportsWidget(self.user_role)
        self.pages.addWidget(self.weighing_page)
        self.pages.addWidget(self.reports_page)
        
        if self.user_role == 'admin':
            self.masters_page = MastersWidget()
            self.settings_page = SettingsWidget()
            self.pages.addWidget(self.masters_page)
            self.pages.addWidget(self.settings_page)

        content_layout.addWidget(self.pages)
        main_layout.addLayout(content_layout)

        # Select first page after pages exist so change_page(index) can run safely
        self.sidebar.setCurrentRow(0)

        # Set minimum sizes for proper full screen handling
        self.setMinimumSize(1000, 600)

        # Status Bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")

    def logout(self):
        reply = QMessageBox.question(self, 'Logout', 'Are you sure you want to logout?',
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.logout_requested = True
            self.close()

    def change_page(self, index):
        if not hasattr(self, "pages") or index < 0 or index >= self.pages.count():
            return
        self.pages.setCurrentIndex(index)
        # Force the current page to lay out and display (fixes Reports sometimes not showing for user)
        current_page = self.pages.currentWidget()
        if current_page is not None:
            current_page.updateGeometry()
            current_page.update()
        item = self.sidebar.currentItem()
        if item:
            text = item.text().split("  ")[-1]
            self.title_label.setText(text)

    def get_serial_settings(self):
        """Get serial port settings from database or use defaults."""
        settings_model = SettingsModel()
        port = settings_model.get_setting("com_port", DEFAULT_PORT)
        baud_rate = int(settings_model.get_setting("com_baud_rate", str(DEFAULT_BAUD_RATE)))
        
        # Get parity setting
        parity_str = settings_model.get_setting("com_parity", DEFAULT_PARITY).upper()
        if parity_str == "EVEN":
            parity = serial.PARITY_EVEN
        elif parity_str == "ODD":
            parity = serial.PARITY_ODD
        else:
            parity = serial.PARITY_NONE
        
        # Get data bits setting
        databits_str = settings_model.get_setting("com_databits", str(DEFAULT_DATA_BITS))
        try:
            databits = int(databits_str)
            if databits == 7:
                bytesize = serial.SEVENBITS
            else:
                bytesize = serial.EIGHTBITS
        except:
            bytesize = serial.SEVENBITS if DEFAULT_DATA_BITS == 7 else serial.EIGHTBITS
        
        return port, baud_rate, parity, bytesize
    
    def auto_connect_serial(self):
        """Automatically connect to serial port on startup."""
        try:
            port, baud_rate, parity, bytesize = self.get_serial_settings()
            self.serial_manager.set_settings(port=port, baud_rate=baud_rate, parity=parity, bytesize=bytesize)
            self.serial_manager.start()
        except Exception as e:
            # If auto-connect fails, just log it - user can manually connect later
            print(f"Auto-connect failed: {e}")
            self.status_bar.showMessage(f"Serial auto-connect failed. Please connect manually.")
    
    def toggle_serial(self):
        if self.serial_manager.isRunning():
            self.serial_manager.stop()
            self.connect_btn.setText("🔗 Connect Serial")
        else:
            # Get settings from database or use defaults
            port, baud_rate, parity, bytesize = self.get_serial_settings()
            self.serial_manager.set_settings(port=port, baud_rate=baud_rate, parity=parity, bytesize=bytesize)
            self.serial_manager.start()
            self.connect_btn.setText("🔌 Disconnect")

    def on_raw_data_received(self, raw_data):
        """Debug: Show raw serial data in status bar"""
        # Show raw data in status bar for debugging (last 60 chars)
        if len(raw_data) > 60:
            display_data = "..." + raw_data[-60:]
        else:
            display_data = raw_data
        # Show both text and repr for better debugging
        display_repr = repr(display_data)
        # Only update if we're not showing weight (to avoid flickering)
        if "Weight:" not in self.status_bar.currentMessage():
            self.status_bar.showMessage(f"Raw: {display_data} | {display_repr}", 3000)
    
    def on_weight_received(self, weight, is_stable):
        # Update weighing widget
        # We need to pass this data to the weighing page
        # For now, just update status bar
        self.status_bar.showMessage(f"Weight: {weight} kg {'(Stable)' if is_stable else ''}")
        
        # If the current page is WeighingWidget, update it
        if isinstance(self.pages.currentWidget(), WeighingWidget):
            self.pages.currentWidget().update_weight(weight, is_stable)

    def on_serial_error(self, error_msg):
        self.serial_status_label.setText("Serial: Error")
        self.serial_status_label.setStyleSheet("color: red; font-weight: bold;")
        QMessageBox.warning(self, "Serial Error", error_msg)

    def on_connection_status(self, connected):
        if connected:
            self.serial_status_label.setText("✅ Serial: Connected")
            self.serial_status_label.setStyleSheet("""
                color: #2ecc71; 
                font-weight: bold; 
                font-size: 14px; 
                margin-right: 15px;
                padding: 8px 15px;
                background-color: rgba(46, 204, 113, 0.2);
                border-radius: 6px;
            """)
        else:
            self.serial_status_label.setText("🔌 Serial: Disconnected")
            self.serial_status_label.setStyleSheet("""
                color: #f39c12; 
                font-weight: bold; 
                font-size: 14px; 
                margin-right: 15px;
                padding: 8px 15px;
                background-color: rgba(255, 255, 255, 0.2);
                border-radius: 6px;
            """)
            self.connect_btn.setText("🔗 Connect Serial")

    def closeEvent(self, event):
        self.serial_manager.stop()
        event.accept()
