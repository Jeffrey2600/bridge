from database.db_manager import DBManager
import sqlite3

# Initialize DB Manager to force migration
db = DBManager()
print("Initializing database to trigger migrations...")
db.initialize_database()

# Verify Schema
print("\n--- Verifying Schema ---")
conn = sqlite3.connect('weighbridge.db')
cursor = conn.cursor()

cursor.execute("PRAGMA index_list(weighments)")
indices = cursor.fetchall()
found_unique = False
for idx in indices:
    if idx[2] == 1: # Unique
        cursor.execute(f"PRAGMA index_info({idx[1]})")
        cols = cursor.fetchall()
        if len(cols) == 1 and cols[0][2] == 'ticket_no':
            found_unique = True
            print(f"FAILURE: Unique index '{idx[1]}' still exists on ticket_no.")

if not found_unique:
    print("SUCCESS: No unique index found on ticket_no.")

conn.close()
