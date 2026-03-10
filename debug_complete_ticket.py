"""
Debug script to understand the complete_ticket flow
"""
from database.models import WeighmentModel

model = WeighmentModel()

# Simulate what happens when we select ticket 13 for a new second weighment
print("=== Simulating selection of Ticket 13 for new second weighment ===\n")

# Get ticket 13 data
ticket_13 = model.execute_query(
    "SELECT * FROM weighments WHERE ticket_no = 13",
    fetch_one=True
)

if ticket_13:
    print(f"Ticket 13 Data:")
    print(f"  ID: {ticket_13[0]}")
    print(f"  Ticket No: {ticket_13[1]}")
    print(f"  First Weight: {ticket_13[5]}")
    print(f"  Second Weight: {ticket_13[7]}")
    print(f"  Net Weight: {ticket_13[9]}")
    print(f"  Parent Ticket No: {ticket_13[14] if len(ticket_13) > 14 else None}")
    print(f"  is_manual: {ticket_13[12] if len(ticket_13) > 12 else None}")
    
    # This is what load_pending_ticket should do
    parent_ticket_no = ticket_13[14] if len(ticket_13) > 14 else None
    is_manual = ticket_13[12] if len(ticket_13) > 12 else 0
    
    if parent_ticket_no is not None:
        # This is a 2nd weighment record
        print(f"\n✓ This is a 2nd weighment record (parent: {parent_ticket_no})")
        print(f"  Should use second_weight ({ticket_13[7]}) as first_weight for new bill")
        weight_to_use = float(ticket_13[7]) if ticket_13[7] is not None else 0.0
    elif is_manual == 1:
        # Manual record
        print(f"\n✓ This is a manual record")
        print(f"  Should use tare_weight (second_weight: {ticket_13[7]}) as first_weight")
        weight_to_use = float(ticket_13[7]) if ticket_13[7] is not None else 0.0
    else:
        # First weighment
        print(f"\n✓ This is a 1st weighment record")
        print(f"  Should use first_weight ({ticket_13[5]})")
        weight_to_use = float(ticket_13[5]) if ticket_13[5] is not None else 0.0
    
    print(f"\n📊 Weight to use for new bill: {weight_to_use} kg")
    
    # Now simulate what complete_ticket does
    print(f"\n=== What complete_ticket() will do ===")
    print(f"  first_ticket_id: {ticket_13[0]}")
    print(f"  first_weight_override: {weight_to_use}")
    print(f"  second_weight: 8000.0 (example)")
    print(f"  net_weight: {8000.0 - weight_to_use}")
    
    # Query what complete_ticket queries
    first_ticket = model.execute_query(
        "SELECT ticket_no, first_weight, first_weight_time FROM weighments WHERE id = ?",
        (ticket_13[0],),
        fetch_one=True
    )
    
    print(f"\n  complete_ticket queries ID {ticket_13[0]}:")
    print(f"    ticket_no: {first_ticket[0]}")
    print(f"    first_weight: {first_ticket[1]}")
    print(f"    first_weight_time: {first_ticket[2]}")
    
    print(f"\n  Since first_weight_override is provided ({weight_to_use}),")
    print(f"  it will use {weight_to_use} as original_first_weight")
    print(f"  and store parent_ticket_no = {first_ticket[0]}")
    
    print(f"\n  ⚠️  It will also UPDATE ticket ID {ticket_13[0]} (ticket #{first_ticket[0]})")
    print(f"      Setting its net_weight to {8000.0 - weight_to_use}")
    print(f"      This OVERWRITES the existing net_weight!")
