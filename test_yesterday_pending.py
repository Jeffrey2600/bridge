
import sys
import os
import datetime
from PyQt6.QtWidgets import QApplication

# Add project root to path
sys.path.append(os.getcwd())

from ui.weighing_widget import WeighingWidget
from database.models import WeighmentModel

def test_yesterday_pending_flow():
    app = QApplication(sys.argv)
    
    # 1. Setup: Create a pending ticket in DB with YESTERDAY's date
    model = WeighmentModel()
    # Clean up test data
    vehicle_no = "YESTERDAY-TRUCK"
    model.execute_query("DELETE FROM weighments WHERE vehicle_no = ?", (vehicle_no,))
    
    print("Creating First Weighment (Yesterday)...")
    
    # Manually insert to force date
    yesterday = datetime.datetime.now() - datetime.timedelta(days=1)
    
    record_id = model.execute_query(
        '''
        INSERT INTO weighments (ticket_no, vehicle_no, customer_name, material_name, 
                                first_weight, first_weight_time, status, operator_name, is_manual, amount)
        VALUES (9999, ?, ?, ?, ?, ?, 'Pending', ?, ?, ?)
        ''',
        (vehicle_no, "OLD_CUST", "OLD_MAT", 2000.0, yesterday, "admin", 0, 0.0)
    )
    print(f"Created Old Ticket ID: {record_id} for date {yesterday}")
    
    # 2. Initialize Widget
    widget = WeighingWidget(user_role='admin', username='admin')
    widget.show()
    
    # 3. Simulate Second Weighment WITHOUT fetching first (Force fallback)
    print("Simulating Second Weighment (Direct Print)...")
    
    # Switch to Second Weight Mode
    widget.rb_second.setChecked(True)
    widget.on_mode_changed()
    
    # Enter Vehicle Number but DO NOT fetch details explicitly
    widget.vehicle_input.setText(vehicle_no)
    # widget.fetch_vehicle_details() # Skip this to test fallback
    
    # Capture Weight
    widget.current_weight = 1000.0 # Tare
    widget.btn_capture.click()
    
    # Click Print - should trigger fallback logic
    print("Clicking Print (Expect Fallback)...")
    widget.btn_print.click()
    
    # Check if ticket completed
    if widget.current_ticket_id:
        print(f"Success! Current Ticket ID set to: {widget.current_ticket_id}")
        
        # Verify in DB
        row = model.execute_query("SELECT * FROM weighments WHERE id = ?", (widget.current_ticket_id,), fetch_one=True)
        if row:
            print(f"Ticket found in DB. Status: {row[10]}, Net Weight: {row[9]}")
            if row[10] == 'Completed':
                print("TEST PASSED: Old pending ticket was found and completed.")
            else:
                print("TEST FAILED: Status is not Completed.")
        else:
            print("Error: Ticket ID set but row not found in DB.")
    else:
        print("FAILURE: Current Ticket ID is None after Print.")

if __name__ == "__main__":
    test_yesterday_pending_flow()
