from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QLineEdit, QFormLayout, 
                             QDialog, QMessageBox, QHeaderView, QLabel, QScrollArea)
from PyQt6.QtCore import Qt
from PyQt6.QtCore import Qt

class GenericCRUDWidget(QWidget):
    def __init__(self, model, fields, title):
        super().__init__()
        self.model = model
        self.fields = fields # List of tuples: (Label, DB_Column_Index) or (Label, DB_Column_Index, Type)
        self.title = title
        
        self.init_ui()
        self.load_data()

    def init_ui(self):
        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create scroll area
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
        
        # Enhanced Header
        header_layout = QHBoxLayout()
        header_label = QLabel(f"📋 Manage {self.title}")
        header_label.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
            color: #2c3e50;
            padding: 10px;
        """)
        header_layout.addWidget(header_label)
        header_layout.addStretch()
        
        self.add_btn = QPushButton(f"➕ Add {self.title}")
        self.add_btn.setFixedHeight(45)
        self.add_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                font-weight: bold;
                font-size: 15px;
                border-radius: 8px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        self.add_btn.clicked.connect(self.add_item)
        header_layout.addWidget(self.add_btn)
        
        layout.addLayout(header_layout)
        
        # Enhanced Table
        self.table = QTableWidget()
        self.table.setColumnCount(len(self.fields) + 1) # +1 for ID (hidden)
        headers = ["ID"] + [f[0] for f in self.fields]
        self.table.setHorizontalHeaderLabels(headers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.hideColumn(0) # Hide ID
        self.table.cellDoubleClicked.connect(self.edit_item)
        self.table.setAlternatingRowColors(True)
        
        layout.addWidget(self.table)
        
        # Enhanced Delete Button
        self.delete_btn = QPushButton(f"🗑️ Delete Selected {self.title}")
        self.delete_btn.setFixedHeight(45)
        self.delete_btn.setStyleSheet("""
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
        self.delete_btn.clicked.connect(self.delete_item)
        layout.addWidget(self.delete_btn)
        
        layout.addStretch()
        
        # Set scroll area widget
        scroll_area.setWidget(container)
        main_layout.addWidget(scroll_area)
        
        self.setLayout(main_layout)

    def load_data(self):
        data = self.model.get_all()
        self.table.setRowCount(0)
        if not data:
            return
            
        self.table.setRowCount(len(data))
        for row_idx, row_data in enumerate(data):
            # row_data is tuple (id, col1, col2, ...)
            # We assume row_data matches table columns order roughly
            # But we need to map correctly.
            # For simplicity, let's assume the model returns (id, field1, field2...) in order
            
            for col_idx, val in enumerate(row_data):
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(val)))

    def add_item(self):
        dialog = ItemDialog(self.fields, title=f"Add {self.title}")
        if dialog.exec():
            values = dialog.get_values()
            # Call model add method
            # We need to map values to arguments. 
            # This is tricky with generic. Let's assume model has a generic-ish add or we pass *values
            try:
                self.model.add(*values)
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def edit_item(self, row, col):
        # Get current values
        current_values = []
        item_id = self.table.item(row, 0).text()
        
        for i in range(1, self.table.columnCount()):
            current_values.append(self.table.item(row, i).text())
            
        dialog = ItemDialog(self.fields, current_values, title=f"Edit {self.title}")
        if dialog.exec():
            values = dialog.get_values()
            # Call model update method
            try:
                # Assuming model has update(id, *values)
                if hasattr(self.model, 'update'):
                    self.model.update(item_id, *values)
                    self.load_data()
                else:
                    QMessageBox.warning(self, "Error", "Update not supported for this module")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def delete_item(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Warning", "Please select an item to delete")
            return
            
        item_id = self.table.item(row, 0).text()
        confirm = QMessageBox.question(self, "Confirm Delete", 
                                     f"Are you sure you want to delete this {self.title}?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                if hasattr(self.model, 'delete'):
                    self.model.delete(item_id)
                    self.load_data()
                else:
                    QMessageBox.warning(self, "Error", "Delete not supported for this module")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

class ItemDialog(QDialog):
    def __init__(self, fields, values=None, title="Item"):
        super().__init__()
        self.setWindowTitle(title)
        self.fields = fields
        self.values = values
        self.inputs = []
        
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(25, 25, 25, 25)
        
        form = QFormLayout()
        form.setSpacing(18)
        
        for i, field in enumerate(self.fields):
            label = field[0]
            line_edit = QLineEdit()
            line_edit.setFixedHeight(42)
            line_edit.setStyleSheet("font-size: 15px; padding: 10px;")
            if self.values:
                line_edit.setText(self.values[i])
            self.inputs.append(line_edit)
            form.addRow(label, line_edit)
            
        # Enter Key Navigation
        for i in range(len(self.inputs) - 1):
            self.inputs[i].returnPressed.connect(self.inputs[i+1].setFocus)
            
        if self.inputs:
            self.inputs[-1].returnPressed.connect(self.accept)
            
        layout.addLayout(form)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        
        save_btn = QPushButton("💾 Save")
        save_btn.setFixedHeight(45)
        save_btn.setStyleSheet("""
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
        save_btn.clicked.connect(self.accept)
        
        cancel_btn = QPushButton("❌ Cancel")
        cancel_btn.setFixedHeight(45)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                font-weight: bold;
                font-size: 15px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)

    def get_values(self):
        return [inp.text() for inp in self.inputs]
