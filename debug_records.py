from database.models import WeighmentModel, DBManager

model = WeighmentModel()
db = DBManager()
db.connect()

print("--- Last 5 Weighments ---")
cursor = db.cursor
cursor.execute("SELECT id, ticket_no, first_weight, second_weight, net_weight, status, parent_ticket_no, is_manual FROM weighments ORDER BY id DESC LIMIT 5")
rows = cursor.fetchall()
for r in rows:
    print(r)
    
print("\n--- Verifying Child Ticket Data ---")
for r in rows:
    if r[6] is not None: # has parent_ticket_no
        print(f"Child Ticket ID {r[0]} (Ticket #{r[1]}) has parent #{r[6]}")
        print(f"  First Weight: {r[2]}")
        print(f"  Second Weight: {r[3]}")
        print(f"  Net Weight: {r[4]}")
        
        # Check parent
        cursor.execute("SELECT * FROM weighments WHERE ticket_no = ?", (r[6],))
        parent = cursor.fetchone()
        if parent:
             # parent structure: id=0, ticket_no=1, first_weight=5, second_weight=7
             print(f"  Parent Ticket #{parent[1]}: First Weight: {parent[5]}, Second Weight: {parent[7]}")
        else:
             print("  Parent NOT FOUND")
             
db.close()
