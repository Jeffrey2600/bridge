from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QFormLayout, QLineEdit, 
                             QComboBox, QPushButton, QGroupBox, QMessageBox, QFileDialog,
                             QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView, QHBoxLayout, QLabel,
                             QScrollArea, QDialog)
from PyQt6.QtCore import Qt
from PyQt6.QtPrintSupport import QPrinterInfo
from hardware.serial_manager import SerialManager
from database.db_manager import DB_PATH
from database.models import UserModel, SettingsModel
from utils.printer import TicketPrinter
from ui.license_activation_dialog import LicenseActivationDialog
from utils.license_manager import LicenseManager
import shutil
import os
import datetime
import hashlib

class SettingsWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.user_model = UserModel()
        self.settings_model = SettingsModel()
        self.license_manager = LicenseManager()
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()
        self.tabs = QTabWidget()
        
        # Tab 1: General & Printer
        self.tab_general = QWidget()
        self.init_general_tab()
        self.tabs.addTab(self.tab_general, "General & Printer")
        
        # Tab 2: User Management
        self.tab_users = QWidget()
        self.init_user_tab()
        self.tabs.addTab(self.tab_users, "User Management")
        
        main_layout.addWidget(self.tabs)
        self.setLayout(main_layout)

    def init_general_tab(self):
        # Create scroll area for general tab
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #f8f9fa;
            }
        """)
        
        # Container widget
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Enhanced General Settings
        general_group = QGroupBox("🏢 General Settings")
        general_form = QFormLayout()
        general_form.setSpacing(18)
        general_form.setContentsMargins(20, 25, 20, 20)
        
        self.company_name = QLineEdit()
        self.company_name.setPlaceholderText("🏢 Enter Company Name")
        self.company_name.setFixedHeight(42)
        self.company_name.setStyleSheet("font-size: 15px; padding: 10px;")
        self.company_name.setText(self.settings_model.get_setting("company_name", "My Company"))
        
        self.address_input = QLineEdit()
        self.address_input.setPlaceholderText("📍 Enter Address")
        self.address_input.setFixedHeight(42)
        self.address_input.setStyleSheet("font-size: 15px; padding: 10px;")
        self.address_input.setText(self.settings_model.get_setting("company_address", ""))
        
        self.contact_input = QLineEdit()
        self.contact_input.setPlaceholderText("📞 Enter Contact Number")
        self.contact_input.setFixedHeight(42)
        self.contact_input.setStyleSheet("font-size: 15px; padding: 10px;")
        self.contact_input.setText(self.settings_model.get_setting("company_contact", ""))
        
        general_form.addRow("Company Name:", self.company_name)
        general_form.addRow("Address:", self.address_input)
        general_form.addRow("Contact:", self.contact_input)
        
        # Enter Key Navigation
        self.company_name.returnPressed.connect(self.address_input.setFocus)
        self.address_input.returnPressed.connect(self.contact_input.setFocus)
        
        self.save_general_btn = QPushButton("💾 Save Company Details")
        self.save_general_btn.setFixedHeight(45)
        self.save_general_btn.setStyleSheet("""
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
        self.save_general_btn.clicked.connect(self.save_general_settings)
        self.contact_input.returnPressed.connect(self.save_general_btn.click)
        general_form.addRow(self.save_general_btn)
        
        general_group.setLayout(general_form)
        layout.addWidget(general_group)
        
        # Enhanced Printer Settings
        printer_group = QGroupBox("🖨️ Printer Settings")
        printer_form = QFormLayout()
        printer_form.setSpacing(18)
        printer_form.setContentsMargins(20, 25, 20, 20)
        
        self.printer_combo = QComboBox()
        self.printer_combo.setFixedHeight(42)
        self.printer_combo.setStyleSheet("font-size: 15px; padding: 8px;")
        printers = QPrinterInfo.availablePrinterNames()
        self.printer_combo.addItems(printers)
        
        # Load saved printer
        saved_printer = self.settings_model.get_setting("printer_name")
        if saved_printer and saved_printer in printers:
            self.printer_combo.setCurrentText(saved_printer)
        
        # Printer format selection (bill/report layout)
        self.printer_format_combo = QComboBox()
        self.printer_format_combo.setFixedHeight(42)
        self.printer_format_combo.setStyleSheet("font-size: 15px; padding: 8px;")
        available_formats = TicketPrinter.get_available_formats()
        self.printer_format_combo.addItems(available_formats)
        # Load saved format, default to first available
        saved_format = self.settings_model.get_setting("printer_format")
        if saved_format and saved_format in available_formats:
            self.printer_format_combo.setCurrentText(saved_format)
        elif available_formats:
            self.printer_format_combo.setCurrentText(available_formats[0])
            
        self.save_printer_btn = QPushButton("💾 Save Printer Settings")
        self.save_printer_btn.setFixedHeight(45)
        self.save_printer_btn.setStyleSheet("""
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
        self.save_printer_btn.clicked.connect(self.save_printer_settings)
        
        printer_form.addRow("Select Printer:", self.printer_combo)
        printer_form.addRow("Print Format:", self.printer_format_combo)
        printer_form.addRow(self.save_printer_btn)
        printer_group.setLayout(printer_form)
        layout.addWidget(printer_group)
        
        # Enhanced COM Port Settings
        com_group = QGroupBox("🔌 COM Port Settings")
        com_form = QFormLayout()
        com_form.setSpacing(18)
        com_form.setContentsMargins(20, 25, 20, 20)
        
        self.port_combo = QComboBox()
        self.port_combo.setFixedHeight(42)
        self.port_combo.setStyleSheet("font-size: 15px; padding: 8px;")
        available_ports = SerialManager.get_available_ports()
        self.port_combo.addItems(available_ports)
        # Add common COM ports if not already in list
        for port in ["COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9", "COM10", "COM11", "COM12"]:
            if port not in available_ports:
                self.port_combo.addItem(port)
        self.port_combo.setEditable(True)
        
        # Load saved COM port
        saved_port = self.settings_model.get_setting("com_port", "COM6")
        if saved_port:
            index = self.port_combo.findText(saved_port)
            if index >= 0:
                self.port_combo.setCurrentIndex(index)
            else:
                self.port_combo.setCurrentText(saved_port)
        
        self.baud_combo = QComboBox()
        self.baud_combo.setFixedHeight(42)
        self.baud_combo.setStyleSheet("font-size: 15px; padding: 8px;")
        self.baud_combo.addItems(["2400", "4800", "9600", "19200", "38400", "57600", "115200"])
        
        # Load saved baud rate
        saved_baud = self.settings_model.get_setting("com_baud_rate", "2400")
        if saved_baud:
            index = self.baud_combo.findText(saved_baud)
            if index >= 0:
                self.baud_combo.setCurrentIndex(index)
        
        self.parity_combo = QComboBox()
        self.parity_combo.setFixedHeight(42)
        self.parity_combo.setStyleSheet("font-size: 15px; padding: 8px;")
        self.parity_combo.addItems(["NONE", "EVEN", "ODD"])
        
        # Load saved parity
        saved_parity = self.settings_model.get_setting("com_parity", "EVEN")
        if saved_parity:
            index = self.parity_combo.findText(saved_parity)
            if index >= 0:
                self.parity_combo.setCurrentIndex(index)
        
        self.databits_combo = QComboBox()
        self.databits_combo.setFixedHeight(42)
        self.databits_combo.setStyleSheet("font-size: 15px; padding: 8px;")
        self.databits_combo.addItems(["7", "8"])
        
        # Load saved data bits
        saved_databits = self.settings_model.get_setting("com_databits", "7")
        if saved_databits:
            index = self.databits_combo.findText(saved_databits)
            if index >= 0:
                self.databits_combo.setCurrentIndex(index)
        
        self.port_combo.lineEdit().returnPressed.connect(self.baud_combo.setFocus)
        
        com_form.addRow("Port:", self.port_combo)
        com_form.addRow("Baud Rate:", self.baud_combo)
        com_form.addRow("Parity:", self.parity_combo)
        com_form.addRow("Data Bits:", self.databits_combo)
        
        self.save_com_btn = QPushButton("💾 Save COM Settings")
        self.save_com_btn.setFixedHeight(45)
        self.save_com_btn.setStyleSheet("""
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
        self.save_com_btn.clicked.connect(self.save_com_settings)
        com_form.addRow(self.save_com_btn)
        
        com_group.setLayout(com_form)
        layout.addWidget(com_group)
        
        # License Information
        license_group = QGroupBox("🔐 License Information")
        license_layout = QVBoxLayout()
        license_layout.setSpacing(15)
        license_layout.setContentsMargins(20, 25, 20, 20)
        
        # License info display
        self.license_info_label = QLabel()
        self.license_info_label.setWordWrap(True)
        self.license_info_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.update_license_info()
        license_layout.addWidget(self.license_info_label)
        
        # Activate/Change License button
        self.activate_license_btn = QPushButton("🔑 Activate / Change License")
        self.activate_license_btn.setFixedHeight(45)
        self.activate_license_btn.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
                font-weight: bold;
                font-size: 15px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
        """)
        self.activate_license_btn.clicked.connect(self.show_license_dialog)
        license_layout.addWidget(self.activate_license_btn)
        
        license_group.setLayout(license_layout)
        layout.addWidget(license_group)
        
        # Enhanced Backup & Restore
        backup_group = QGroupBox("💾 Database Maintenance")
        backup_layout = QVBoxLayout()
        backup_layout.setSpacing(15)
        backup_layout.setContentsMargins(20, 25, 20, 20)
        
        self.backup_btn = QPushButton("📦 Backup Database")
        self.backup_btn.setFixedHeight(45)
        self.backup_btn.setStyleSheet("""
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
        self.backup_btn.clicked.connect(self.backup_database)
        backup_layout.addWidget(self.backup_btn)
        
        self.restore_btn = QPushButton("🔄 Restore Database")
        self.restore_btn.setFixedHeight(45)
        self.restore_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                font-weight: bold;
                font-size: 15px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        self.restore_btn.clicked.connect(self.restore_database)
        backup_layout.addWidget(self.restore_btn)
        
        backup_group.setLayout(backup_layout)
        layout.addWidget(backup_group)
        
        layout.addStretch()
        
        # Set scroll area widget
        scroll_area.setWidget(container)
        
        # Set scroll area as tab layout
        tab_layout = QVBoxLayout(self.tab_general)
        tab_layout.setContentsMargins(0, 0, 0, 0)
        tab_layout.addWidget(scroll_area)

    def init_user_tab(self):
        # Create scroll area for user tab
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #f8f9fa;
            }
        """)
        
        # Container widget
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Enhanced Add User Form
        form_group = QGroupBox("👤 Add New User")
        form_layout = QFormLayout()
        form_layout.setSpacing(18)
        form_layout.setContentsMargins(20, 25, 20, 20)
        
        self.new_username = QLineEdit()
        self.new_username.setPlaceholderText("👤 Enter Username")
        self.new_username.setFixedHeight(42)
        self.new_username.setStyleSheet("font-size: 15px; padding: 10px;")
        
        self.new_password = QLineEdit()
        self.new_password.setPlaceholderText("🔒 Enter Password")
        self.new_password.setFixedHeight(42)
        self.new_password.setStyleSheet("font-size: 15px; padding: 10px;")
        self.new_password.setEchoMode(QLineEdit.EchoMode.Password)
        
        self.new_role = QComboBox()
        self.new_role.setFixedHeight(42)
        self.new_role.setStyleSheet("font-size: 15px; padding: 8px;")
        self.new_role.addItems(["operator", "admin"])
        
        # Enter Key Navigation
        self.new_username.returnPressed.connect(self.new_password.setFocus)
        self.new_password.returnPressed.connect(self.new_role.setFocus)
        
        self.add_user_btn = QPushButton("➕ Add User")
        self.add_user_btn.setFixedHeight(45)
        self.add_user_btn.setStyleSheet("""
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
        self.add_user_btn.clicked.connect(self.add_user)
        self.new_role.currentIndexChanged.connect(lambda: self.add_user_btn.setFocus())
        
        form_layout.addRow("Username:", self.new_username)
        form_layout.addRow("Password:", self.new_password)
        form_layout.addRow("Role:", self.new_role)
        form_layout.addRow(self.add_user_btn)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # User List
        self.user_table = QTableWidget()
        self.user_table.setColumnCount(3)
        self.user_table.setHorizontalHeaderLabels(["ID", "Username", "Role"])
        self.user_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.user_table)
        
        self.load_users()
        
        # Set scroll area widget
        scroll_area.setWidget(container)
        
        # Set scroll area as tab layout
        tab_layout = QVBoxLayout(self.tab_users)
        tab_layout.setContentsMargins(0, 0, 0, 0)
        tab_layout.addWidget(scroll_area)

    def load_users(self):
        users = self.user_model.get_all_users()
        self.user_table.setRowCount(0)
        if users:
            self.user_table.setRowCount(len(users))
            for i, user in enumerate(users):
                # user: (id, username, password_hash, role, is_active)
                self.user_table.setItem(i, 0, QTableWidgetItem(str(user[0])))
                self.user_table.setItem(i, 1, QTableWidgetItem(user[1]))
                self.user_table.setItem(i, 2, QTableWidgetItem(user[3]))

    def add_user(self):
        username = self.new_username.text().strip()
        password = self.new_password.text().strip()
        role = self.new_role.currentText()
        
        if not username or not password:
            QMessageBox.warning(self, "Error", "Username and Password are required")
            return
            
        # Hash password
        hashed_pw = hashlib.sha256(password.encode()).hexdigest()
        
        try:
            self.user_model.add_user(username, hashed_pw, role)
            QMessageBox.information(self, "Success", f"User '{username}' added successfully")
            self.new_username.clear()
            self.new_password.clear()
            self.load_users()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to add user: {e}")

    def save_general_settings(self):
        company_name = self.company_name.text().strip()
        address = self.address_input.text().strip()
        contact = self.contact_input.text().strip()
        
        if not company_name:
            QMessageBox.warning(self, "Error", "Company Name is required")
            return
            
        try:
            self.settings_model.set_setting("company_name", company_name)
            self.settings_model.set_setting("company_address", address)
            self.settings_model.set_setting("company_contact", contact)
            QMessageBox.information(self, "Success", "Company details saved successfully")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save settings: {e}")

    def save_printer_settings(self):
        printer_name = self.printer_combo.currentText()
        printer_format = self.printer_format_combo.currentText() if hasattr(self, "printer_format_combo") else ""
        
        if printer_name:
            self.settings_model.set_setting("printer_name", printer_name)
        if printer_format:
            self.settings_model.set_setting("printer_format", printer_format)
        
        msg = f"Printer set to: {printer_name}"
        if printer_format:
            msg += f"\nFormat: {printer_format}"
        QMessageBox.information(self, "Success", msg)

    def save_com_settings(self):
        port = self.port_combo.currentText().strip()
        baud_rate = self.baud_combo.currentText().strip()
        parity = self.parity_combo.currentText().strip()
        databits = self.databits_combo.currentText().strip()
        
        if not port:
            QMessageBox.warning(self, "Error", "COM Port is required")
            return
        
        if not baud_rate:
            QMessageBox.warning(self, "Error", "Baud Rate is required")
            return
        
        try:
            self.settings_model.set_setting("com_port", port)
            self.settings_model.set_setting("com_baud_rate", baud_rate)
            self.settings_model.set_setting("com_parity", parity)
            self.settings_model.set_setting("com_databits", databits)
            QMessageBox.information(self, "Success", f"COM Settings saved:\nPort: {port}\nBaud: {baud_rate}\nParity: {parity}\nData Bits: {databits}\n\nNote: Restart the serial connection for changes to take effect.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save COM settings: {e}")

    def update_license_info(self):
        """Update license information display"""
        license_info = self.license_manager.get_license_info()
        if not license_info:
            self.license_info_label.setText(
                "<b>Status:</b> <span style='color: red;'>No License Activated</span><br><br>"
                "Please activate your license to use the application."
            )
            return
        
        customer_name = license_info.get('customer_name', 'Unknown')
        activation_date = license_info.get('activation_date', '')
        expiry_date = license_info.get('expiry_date', '')
        days_remaining = license_info.get('days_remaining')
        validity_days = license_info.get('validity_days')
        is_expired = license_info.get('is_expired', False)
        
        # Format dates
        if activation_date:
            try:
                act_dt = datetime.datetime.fromisoformat(activation_date)
                activation_date = act_dt.strftime('%Y-%m-%d')
            except:
                pass
        
        if expiry_date:
            try:
                exp_dt = datetime.datetime.fromisoformat(expiry_date)
                expiry_date = exp_dt.strftime('%Y-%m-%d')
            except:
                pass
        
        # Build info text
        info_html = f"<b>Customer:</b> {customer_name}<br>"
        info_html += f"<b>Activation Date:</b> {activation_date}<br>"
        if validity_days is not None:
            info_html += f"<b>Original Validity:</b> {validity_days} days<br>"
        
        if days_remaining is not None:
            if is_expired:
                info_html += f"<b>Expiry Date:</b> <span style='color: red;'>{expiry_date} (EXPIRED)</span><br>"
                info_html += f"<b>Status:</b> <span style='color: red; font-weight: bold;'>EXPIRED</span>"
            elif days_remaining <= 7:
                info_html += f"<b>Expiry Date:</b> <span style='color: orange;'>{expiry_date}</span><br>"
                info_html += f"<b>Days Remaining:</b> <span style='color: orange; font-weight: bold;'>{days_remaining} days</span><br>"
                info_html += f"<b>Status:</b> <span style='color: orange; font-weight: bold;'>EXPIRING SOON</span>"
            else:
                info_html += f"<b>Expiry Date:</b> {expiry_date}<br>"
                info_html += f"<b>Days Remaining:</b> <span style='color: green;'>{days_remaining} days</span><br>"
                info_html += f"<b>Status:</b> <span style='color: green; font-weight: bold;'>ACTIVE</span>"
        else:
            info_html += f"<b>Expiry Date:</b> {expiry_date}<br>"
            info_html += f"<b>Status:</b> <span style='color: green; font-weight: bold;'>ACTIVE</span>"
        
        self.license_info_label.setText(info_html)
    
    def show_license_dialog(self):
        """Show license activation dialog"""
        dialog = LicenseActivationDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # License activated/updated, refresh display
            self.update_license_info()
            QMessageBox.information(self, "License Updated", 
                                  "License information has been updated successfully.")
    
    def backup_database(self):
        filename, _ = QFileDialog.getSaveFileName(self, "Backup Database", 
                                                f"backup_{datetime.date.today()}.db", 
                                                "SQLite Database (*.db)")
        if filename:
            try:
                shutil.copy(DB_PATH, filename)
                QMessageBox.information(self, "Success", "Database backed up successfully")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Backup failed: {e}")

    def restore_database(self):
        confirm = QMessageBox.warning(self, "Warning", 
                                    "Restoring will overwrite current data. Continue?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm == QMessageBox.StandardButton.Yes:
            filename, _ = QFileDialog.getOpenFileName(self, "Restore Database", "", "SQLite Database (*.db)")
            if filename:
                try:
                    # Close existing connections first? 
                    # In a simple app, we might need to restart or ensure DBManager closes connection.
                    # For now, just copy.
                    shutil.copy(filename, DB_PATH)
                    QMessageBox.information(self, "Success", "Database restored. Please restart the application.")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Restore failed: {e}")
