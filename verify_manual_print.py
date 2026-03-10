
import sys
import os
import datetime

# Add project root to path
sys.path.append(os.getcwd())

from database.models import WeighmentModel, SettingsModel
from ui.weighing_widget import WeighingWidget
from utils.printer import TicketPrinter

def mock_get_setting(key, default=None):
    return "Test Config"

def verify_logic():
    print("--- Starting Verification Script ---")
    model = WeighmentModel()
    
    # 1. Create Manual Ticket
    print("1. Creating Manual Ticket...")
    try:
        record_id, ticket_no = model.create_manual_ticket(
            vehicle_no="TEST-VERIFY-001",
            customer="TEST CUST",
            material="TEST MAT",
            gross_weight=5000.0,
            tare_weight=2000.0,
            net_weight=3000.0,
            operator="Admin",
            amount=100.0
        )
        print(f"   Success. Record ID: {record_id}, Ticket No: {ticket_no}")
    except Exception as e:
        print(f"   FAILED to create ticket: {e}")
        return

    # 2. Retrieve for Printing
    print("2. Retrieving ticket for printing...")
    try:
        row = model.execute_query(
            "SELECT * FROM weighments WHERE id = ?", 
            (record_id,), 
            fetch_one=True
        )
        if row:
            print(f"   Success. Row retrieved: {row}")
            # row indices map: 
            # 0: id, 1: ticket_no, ... 5: first_wt, ... 7: second_wt, ... 9: net_wt
            print(f"   First Wt (Gross): {row[5]}")
            print(f"   Second Wt (Tare): {row[7]}")
            print(f"   Net Wt: {row[9]}")
            print(f"   Status: {row[10]}")
            
            if row[5] == 5000.0 and row[7] == 2000.0 and row[9] == 3000.0:
                print("   Data integrity verified.")
            else:
                print("   DATA MISMATCH ERROR!")
        else:
            print("   FAILED to retrieve ticket!")
            return
    except Exception as e:
        print(f"   FAILED in retrieval query: {e}")
        return

    # 3. Simulate Printer Logic (without actual printer)
    print("3. Simulating Ticket Printer Logic...")
    try:
        settings = SettingsModel() # Real settings model might check DB
        
        ticket_data = {
            'ticket_no': row[1],
            'vehicle_no': row[2],
            'customer_name': row[3],
            'material_name': row[4],
            'first_weight': row[5],
            'first_weight_time': row[6],
            'second_weight': row[7],
            'second_weight_time': row[8],
            'net_weight': row[9],
            'operator_name': row[11],
            'amount': row[13],
            'company_name': "Test Co",
            'address': "Test Addr",
            'city': "Test City"
        }
        
        printer = TicketPrinter()
        # Test generic generation (PDF)
        print("   Generating PDF...")
        pdf_path = printer.generate_ticket(ticket_data)
        print(f"   PDF Generated at: {pdf_path}")
        
    except Exception as e:
        print(f"   FAILED in Printer Simulation: {e}")
        import traceback
        traceback.print_exc()

    print("--- Verification Finished ---")

if __name__ == "__main__":
    verify_logic()
