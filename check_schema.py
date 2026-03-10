import sqlite3
import os

DB_PATH = 'weighbridge.db'

def check_schema():
    if not os.path.exists(DB_PATH):
        print("Database not found.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("--- Weighments Table Schema ---")
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='weighments'")
    row = cursor.fetchone()
    if row:
        print(row[0])
        if "ticket_no INTEGER UNIQUE" in row[0]:
            print("\nFAILURE: UNIQUE constraint still exists in SQL definition.")
        else:
            print("\nSUCCESS: UNIQUE constraint not found in SQL definition.")
    else:
        print("Table 'weighments' not found.")
        
    print("\n--- Indices on Weighments ---")
    cursor.execute("PRAGMA index_list(weighments)")
    indices = cursor.fetchall()
    for idx in indices:
        print(f"Index: {idx[1]}, Unique: {idx[2]}")
        cursor.execute(f"PRAGMA index_info({idx[1]})")
        cols = cursor.fetchall()
        print(f"  Columns: {[c[2] for c in cols]}")

    conn.close()

if __name__ == "__main__":
    check_schema()
