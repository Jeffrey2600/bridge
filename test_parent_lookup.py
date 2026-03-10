"""
Test script to verify parent ticket lookup in reports
"""
from database.models import WeighmentModel

model = WeighmentModel()

# Get all records for vehicle 'A'
print("=== All records for vehicle 'A' ===")
records = model.execute_query(
    "SELECT * FROM weighments WHERE vehicle_no = 'A' ORDER BY id",
    fetch_all=True
)

print(f"Total records: {len(records)}")
for r in records:
    print(f"\nID: {r[0]}")
    print(f"  Ticket: {r[1]}")
    print(f"  Vehicle: {r[2]}")
    print(f"  First Weight: {r[5]}")
    print(f"  Second Weight: {r[7]}")
    print(f"  Net Weight: {r[9]}")
    print(f"  Status: {r[10]}")
    print(f"  is_manual: {r[12] if len(r) > 12 else 'N/A'}")
    print(f"  parent_ticket_no: {r[14] if len(r) > 14 else 'N/A'}")
