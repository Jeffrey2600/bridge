from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QLabel, QLineEdit, 
                             QPushButton, QMessageBox, QFormLayout, QWidget, QHBoxLayout)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QIcon
from database.models import UserModel
import os

class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login - Weighbridge System")
        self.setFixedSize(400, 450)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.user_model = UserModel()
        self.user_role = None
        self.username = None
        
        # Set window icon
        icon_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "app_icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Enhanced Main Card Frame
        self.card = QWidget()
        self.card.setObjectName("LoginCard")
        self.card.setStyleSheet("""
            #LoginCard {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #34495e, stop:1 #2c3e50);
                border-radius: 20px;
                border: 3px solid #3498db;
            }
        """)
        card_layout = QVBoxLayout(self.card)
        card_layout.setSpacing(20)
        card_layout.setContentsMargins(30, 30, 30, 40)
        
        # Logo
        logo_label = QLabel()
        logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "logo.png")
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            # Scale logo to fit nicely in the dialog (max width 250px, maintain aspect ratio)
            scaled_pixmap = pixmap.scaled(250, 120, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(scaled_pixmap)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(logo_label)
        
        # Enhanced Title
        title = QLabel("Weighbridge System")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 22px; 
            font-weight: bold; 
            color: #3498db; 
            margin-bottom: 10px;
            padding: 5px;
        """)
        card_layout.addWidget(title)
        
        # Enhanced Inputs
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("👤 Username")
        self.username_input.setFixedHeight(48)
        self.username_input.setStyleSheet("""
            font-size: 15px;
            padding: 12px;
            border-radius: 8px;
            background-color: white;
            border: 2px solid #bdc3c7;
        """)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("🔒 Password")
        self.password_input.setFixedHeight(48)
        self.password_input.setStyleSheet("""
            font-size: 15px;
            padding: 12px;
            border-radius: 8px;
            background-color: white;
            border: 2px solid #bdc3c7;
        """)
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.returnPressed.connect(self.handle_login)
        
        # Enter Key Navigation
        self.username_input.returnPressed.connect(self.password_input.setFocus)
        
        card_layout.addWidget(self.username_input)
        card_layout.addWidget(self.password_input)
        
        # Enhanced Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        
        self.login_btn = QPushButton("🔐 Login")
        self.login_btn.setAutoDefault(False)
        self.login_btn.setFixedHeight(48)
        self.login_btn.clicked.connect(self.handle_login)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db; 
                color: white; 
                font-weight: bold;
                font-size: 16px;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        
        self.cancel_btn = QPushButton("❌ Exit")
        self.cancel_btn.setAutoDefault(False)
        self.cancel_btn.setFixedHeight(48)
        self.cancel_btn.clicked.connect(self.reject)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c; 
                color: white; 
                font-weight: bold;
                font-size: 16px;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        
        btn_layout.addWidget(self.login_btn)
        btn_layout.addWidget(self.cancel_btn)
        card_layout.addLayout(btn_layout)
        
        layout.addWidget(self.card)
        self.setLayout(layout)

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "Error", "Please enter username and password")
            return
            
        import hashlib
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        user = self.user_model.authenticate(username, password_hash)
        if user:
            self.user_role = user[3] # role
            self.username = user[1] # username
            self.accept()
        else:
            QMessageBox.warning(self, "Error", "Invalid username or password")
