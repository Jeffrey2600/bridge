from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTabWidget
from ui.masters.crud_widget import GenericCRUDWidget
from database.models import CustomerModel, VehicleModel, MaterialModel

class MastersWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.tabs = QTabWidget()
        
        # Customers
        # Fields: Name, Address, Contact
        self.customer_model = CustomerModel()
        self.customer_tab = GenericCRUDWidget(
            self.customer_model, 
            [("Name", 1), ("Address", 2), ("Contact", 3)], 
            "Customer"
        )
        self.tabs.addTab(self.customer_tab, "Customers")
        
        # Vehicles
        # Fields: Vehicle No, Type, Tare Weight
        self.vehicle_model = VehicleModel()
        self.vehicle_tab = GenericCRUDWidget(
            self.vehicle_model,
            [("Vehicle No", 1), ("Type", 2), ("Tare Weight", 3)],
            "Vehicle"
        )
        self.tabs.addTab(self.vehicle_tab, "Vehicles")
        
        # Materials
        # Fields: Name, Price
        self.material_model = MaterialModel()
        self.material_tab = GenericCRUDWidget(
            self.material_model,
            [("Name", 1), ("Price", 2)],
            "Material"
        )
        self.tabs.addTab(self.material_tab, "Materials")
        
        layout.addWidget(self.tabs)
        self.setLayout(layout)
