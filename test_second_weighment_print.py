
import sys
import os
from PyQt6.QtWidgets import QApplication

# Add project root to path
sys.path.append(os.getcwd())

from ui.weighing_widget import WeighingWidget
from database.models import WeighmentModel

def test_second_weighment_flow():
    app = QApplication(sys.argv)
    
    # 1. Setup: Create a pending ticket in DB
    model = WeighmentModel()
    # Clean up test data
    vehicle_no = "TEST-9999"
    model.execute_query("DELETE FROM weighments WHERE vehicle_no = ?", (vehicle_no,))
    
    print("Creating First Weighment...")
    ticket_id = model.create_ticket(vehicle_no, "TEST_CUST", "TEST_MAT", 1000.0, "admin")
    print(f"Created Ticket ID: {ticket_id}")
    
    # 2. Initialize Widget
    widget = WeighingWidget(user_role='admin', username='admin')
    widget.show()
    
    # 3. Simulate User Actions for Second Weighment
    print("Simulating Second Weighment...")
    
    # Switch to Second Weight Mode
    widget.rb_second.setChecked(True)
    widget.on_mode_changed()
    
    # Enter Vehicle Number
    widget.vehicle_input.setText(vehicle_no)
    widget.vehicle_input.returnPressed.emit() 
    # This triggers fetch_vehicle_details -> load_pending_ticket
    
    # Wait for async stuff (though execute_query is sync, QTimer might delay)
    QApplication.processEvents()
    
    # Check if pending data loaded
    if widget.pending_ticket_data:
        print(f"Pending data loaded: {widget.pending_ticket_data[1]}")
    else:
        print("ERROR: Pending data NOT loaded via returnPressed.")
        # Try manual fetching if returnPressed didn't work in test env
        widget.fetch_vehicle_details()
    
    if not widget.pending_ticket_data:
        print("FATAL: Could not load pending data.")
        return

    # Capture Second Weight
    widget.current_weight = 500.0 # Tare
    # widget.capture_weight() 
    # capturing weight via button click simulation
    widget.btn_capture.click()
    
    print(f"Captured Weight: {widget.captured_weight}")
    
    if widget.captured_weight is None:
        print("FATAL: Weight not captured.")
        return

    # Simulate Print Click
    print("Clicking Print...")
    # This calls print_ticket -> save_weighment -> complete_ticket -> print
    widget.btn_print.click()
    
    # Check if a new ticket was created (Completed)
    # The ID should be stored in widget.current_ticket_id
    if widget.current_ticket_id:
        print(f"Success! Current Ticket ID set to: {widget.current_ticket_id}")
        
        # Verify in DB
        row = model.execute_query("SELECT * FROM weighments WHERE id = ?", (widget.current_ticket_id,), fetch_one=True)
        if row:
            print(f"Ticket found in DB. Status: {row[10]}, Net Weight: {row[9]}")
        else:
            print("Error: Ticket ID set but row not found in DB.")
    else:
        print("FAILURE: Current Ticket ID is None after Print.")

if __name__ == "__main__":
    test_second_weighment_flow()
