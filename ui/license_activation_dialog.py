"""
License Activation Dialog
UI for customers to activate their license using the activation code
"""
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox, QTextEdit,
                             QGroupBox, QFormLayout, QSpacerItem, QSizePolicy)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from utils.license_manager import LicenseManager
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class LicenseActivationDialog(QDialog):
    """Dialog for license activation"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.license_manager = LicenseManager()
        self.setWindowTitle("License Activation")
        self.setModal(True)
        self.resize(600, 500)
        
        # Check if already activated
        self.is_activated = False
        license_info = self.license_manager.get_license_info()
        if license_info:
            self.is_activated = True
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("Weighbridge System - License Activation")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        layout.addItem(QSpacerItem(10, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed))
        
        if self.is_activated:
            # Show current license info
            self.show_license_info(layout)
        else:
            # Show activation form
            self.show_activation_form(layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        if not self.is_activated:
            self.activate_btn = QPushButton("Activate License")
            self.activate_btn.setStyleSheet("""
                QPushButton {
                    background-color: #2ecc71;
                    color: white;
                    padding: 10px 20px;
                    border-radius: 5px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #27ae60;
                }
            """)
            self.activate_btn.clicked.connect(self.activate_license)
            button_layout.addWidget(self.activate_btn)
        else:
            self.close_btn = QPushButton("Close")
            self.close_btn.setStyleSheet("""
                QPushButton {
                    background-color: #95a5a6;
                    color: white;
                    padding: 10px 20px;
                    border-radius: 5px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #7f8c8d;
                }
            """)
            self.close_btn.clicked.connect(self.accept)
            button_layout.addWidget(self.close_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def show_license_info(self, layout):
        """Show current license information"""
        license_info = self.license_manager.get_license_info()
        
        info_group = QGroupBox("Current License Information")
        info_layout = QFormLayout()
        info_layout.setSpacing(10)
        
        # Customer Name
        customer_label = QLabel(f"<b>Customer:</b> {license_info.get('customer_name', 'Unknown')}")
        info_layout.addRow(customer_label)
        
        # Activation Date
        act_date = license_info.get('activation_date', '')
        if act_date:
            try:
                dt = datetime.fromisoformat(act_date)
                act_date = dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                pass
        act_label = QLabel(f"<b>Activation Date:</b> {act_date}")
        info_layout.addRow(act_label)
        
        # Expiry Date + original validity period
        exp_date = license_info.get('expiry_date', '')
        days_remaining = license_info.get('days_remaining')
        validity_days = license_info.get('validity_days')
        if exp_date:
            try:
                dt = datetime.fromisoformat(exp_date)
                exp_date = dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                pass
        
        if days_remaining is not None:
            if days_remaining < 0:
                exp_label = QLabel(f"<b>Expiry Date:</b> <span style='color: red;'>{exp_date} (EXPIRED)</span>")
            elif days_remaining <= 7:
                exp_label = QLabel(f"<b>Expiry Date:</b> <span style='color: orange;'>{exp_date} ({days_remaining} days remaining)</span>")
            else:
                exp_label = QLabel(f"<b>Expiry Date:</b> {exp_date} ({days_remaining} days remaining)")
        else:
            exp_label = QLabel(f"<b>Expiry Date:</b> {exp_date}")
        info_layout.addRow(exp_label)

        # Original validity period (in days), if known
        if validity_days is not None:
            validity_label = QLabel(f"<b>Original Validity:</b> {validity_days} days")
            info_layout.addRow(validity_label)
        
        # Hardware Fingerprint (shortened)
        hw_label = QLabel(f"<b>Hardware ID:</b> {license_info.get('hardware_fingerprint', 'N/A')}")
        info_layout.addRow(hw_label)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        # Warning if expired
        if license_info.get('is_expired', False):
            warning = QLabel("<b style='color: red;'>WARNING: Your license has expired. Please contact support for renewal.</b>")
            warning.setWordWrap(True)
            layout.addWidget(warning)
    
    def show_activation_form(self, layout):
        """Show license activation form"""
        # Instructions
        instructions = QTextEdit()
        instructions.setReadOnly(True)
        instructions.setMaximumHeight(120)
        instructions.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 5px;
                padding: 10px;
            }
        """)
        instructions.setHtml("""
            <p><b>License Activation Instructions:</b></p>
            <ul>
                <li>Enter the activation code provided by your vendor.</li>
                <li>The activation code is tied to this specific computer.</li>
                <li>Once activated, this code cannot be used on another computer.</li>
                <li>Your license is valid for 6 months from activation date.</li>
            </ul>
        """)
        layout.addWidget(instructions)
        
        # Form
        form_group = QGroupBox("Activation Details")
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        # Customer Name
        self.customer_input = QLineEdit()
        self.customer_input.setPlaceholderText("Enter customer name")
        form_layout.addRow("Customer Name:", self.customer_input)
        
        # Master Key
        self.master_key_input = QLineEdit()
        self.master_key_input.setPlaceholderText("Enter master key")
        self.master_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("Master Key:", self.master_key_input)
        
        # Activation Code (masked for security, same as master key)
        self.activation_code_input = QLineEdit()
        self.activation_code_input.setPlaceholderText("XXXX-XXXX-XXXX-XXXX-XXXX-XXXX")
        self.activation_code_input.setMaxLength(35)  # Format: XXXX-XXXX-XXXX-XXXX-XXXX-XXXX
        self.activation_code_input.setEchoMode(QLineEdit.EchoMode.Password)
        # Format input as user types
        self.activation_code_input.textChanged.connect(self.format_activation_code)
        form_layout.addRow("Activation Code:", self.activation_code_input)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # Hardware Fingerprint (read-only, for reference)
        hw_group = QGroupBox("Hardware Information")
        hw_layout = QVBoxLayout()
        fingerprint = self.license_manager.get_hardware_fingerprint()
        hw_label = QLabel(f"<b>Hardware Fingerprint:</b> {fingerprint}")
        hw_label.setWordWrap(True)
        hw_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        hw_layout.addWidget(hw_label)
        hw_group.setLayout(hw_layout)
        layout.addWidget(hw_group)
    
    def format_activation_code(self, text):
        """Format activation code as XXXX-XXXX-XXXX-XXXX-XXXX-XXXX"""
        # Remove any non-alphanumeric characters
        cleaned = ''.join(c for c in text if c.isalnum()).upper()[:24]
        
        # Format with dashes
        if len(cleaned) > 0:
            formatted = '-'.join(
                cleaned[i:i+4] for i in range(0, len(cleaned), 4)
            )
            
            # Only update if different to avoid cursor jumping
            if formatted != text:
                cursor_pos = self.activation_code_input.cursorPosition()
                self.activation_code_input.blockSignals(True)
                self.activation_code_input.setText(formatted)
                # Try to maintain cursor position
                new_pos = min(cursor_pos + (len(formatted) - len(text)), len(formatted))
                self.activation_code_input.setCursorPosition(new_pos)
                self.activation_code_input.blockSignals(False)
    
    def activate_license(self):
        """Activate license with provided code"""
        customer_name = self.customer_input.text().strip()
        master_key = self.master_key_input.text().strip()
        activation_code = self.activation_code_input.text().strip()
        
        # Validation
        if not customer_name:
            QMessageBox.warning(self, "Validation Error", "Please enter customer name.")
            self.customer_input.setFocus()
            return
        
        if not master_key:
            QMessageBox.warning(self, "Validation Error", "Please enter master key.")
            self.master_key_input.setFocus()
            return
        
        if not activation_code:
            QMessageBox.warning(self, "Validation Error", "Please enter activation code.")
            self.activation_code_input.setFocus()
            return
        
        # Validate activation code format
        code_clean = activation_code.replace('-', '').replace(' ', '').upper()
        if len(code_clean) != 24:
            QMessageBox.warning(self, "Validation Error", 
                              "Invalid activation code format. Expected: XXXX-XXXX-XXXX-XXXX-XXXX-XXXX")
            self.activation_code_input.setFocus()
            return
        
        # Validate activation code
        if not self.license_manager.validate_activation_code(activation_code, master_key):
            QMessageBox.critical(self, "Activation Failed", 
                               "Invalid activation code. Please verify:\n"
                               "- The activation code is correct\n"
                               "- The master key matches\n"
                               "- This code has not been used on another computer")
            return
        
        # Save license (6 months validity)
        if self.license_manager.save_license(activation_code, master_key, customer_name, 180):
            QMessageBox.information(self, "Activation Successful", 
                                  "License activated successfully!\n\n"
                                  "Your license is valid for 6 months from today.")
            self.accept()
        else:
            QMessageBox.critical(self, "Activation Failed", 
                               "Failed to save license. Please try again or contact support.")
