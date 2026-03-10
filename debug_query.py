from database.models import WeighmentModel, DBManager
import datetime
import time

# Init
db = DBManager()
db.connect()
model = WeighmentModel()
test_vehicle = "TEST-COMPLETE-REUSE"

print(f"--- Simulating Data for {test_vehicle} ---")
# Cleanup
db.cursor.execute("DELETE FROM weighments WHERE vehicle_no = ?", (test_vehicle,))
db.conn.commit()

# 1. Create Pending Ticket (Ticket A)
t1 = model.create_ticket(test_vehicle, "TestCust", "TestMat", 10000, "Admin", amount=100)
print(f"Created Pending Ticket: {t1}")

# 2. Create Completed Ticket (Ticket B -> Completed as Ticket C)
time.sleep(1)
t2_first = model.create_ticket(test_vehicle, "TestCust", "TestMat", 12000, "Admin", amount=200)
print(f"Created First Weight Ticket: {t2_first}")

time.sleep(1)
# Complete it (Creates Ticket C, Updates Ticket B)
t2_second = model.complete_ticket(t2_first, test_vehicle, "TestCust", "TestMat", 15000, 3000, "Admin", amount=200)
print(f"Completed Ticket {t2_first}. New Second Weight Ticket: {t2_second}")

# 3. Query
print("\n--- Querying Suggestions ---")
suggestions = model.get_pending_vehicles_today(test_vehicle)
print(f"Found {len(suggestions)} suggestions:")
for s in suggestions:
    # id, ticket_no, vehicle_no, ..., net_weight, status, ...
    # ticket_no is index 1. first_weight is 5. status is 10.
    t_no = s[1]
    f_wt = s[5]
    status = s[10]
    print(f" - Ticket {t_no}: FW={f_wt}, Status='{status}'")

# 4. Dump All
print("\n--- All Rows ---")
db.cursor.execute("SELECT ticket_no, first_weight, status FROM weighments WHERE vehicle_no = ?", (test_vehicle,))
rows = db.cursor.fetchall()
for r in rows:
    print(f" - Ticket {r[0]}: FW={r[1]}, Status='{r[2]}'")
