import sqlite3
from database.db_manager import DBManager

class BaseModel:
    def __init__(self):
        self.db = DBManager()

    def execute_query(self, query, params=(), fetch_one=False, fetch_all=False):
        if not self.db.connect():
            return None
        try:
            cursor = self.db.cursor
            cursor.execute(query, params)
            if fetch_one:
                result = cursor.fetchone()
            elif fetch_all:
                result = cursor.fetchall()
            else:
                self.db.conn.commit()
                result = cursor.lastrowid
            return result
        except sqlite3.Error as e:
            print(f"Query Error: {e}")
            return None
        finally:
            self.db.close()

class UserModel(BaseModel):
    def authenticate(self, username, password_hash):
        query = "SELECT * FROM users WHERE username = ? AND password_hash = ? AND is_active = 1"
        return self.execute_query(query, (username, password_hash), fetch_one=True)

    def get_all_users(self):
        return self.execute_query("SELECT * FROM users", fetch_all=True)

    def add_user(self, username, password_hash, role):
        query = "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)"
        return self.execute_query(query, (username, password_hash, role))

class CustomerModel(BaseModel):
    def get_all(self):
        return self.execute_query("SELECT * FROM customers", fetch_all=True)

    def add(self, name, address, contact):
        query = "INSERT INTO customers (name, address, contact) VALUES (?, ?, ?)"
        return self.execute_query(query, (name, address, contact))
    
    def delete(self, id):
        query = "DELETE FROM customers WHERE id = ?"
        return self.execute_query(query, (id,))

    def update(self, id, name, address, contact):
        query = "UPDATE customers SET name=?, address=?, contact=? WHERE id=?"
        return self.execute_query(query, (name, address, contact, id))
    
    def add_if_not_exists(self, name):
        """Add customer if not already exists. Returns customer ID."""
        if not name or not name.strip():
            return None
        
        name = name.strip()
        
        # Check if exists
        existing = self.execute_query(
            "SELECT id FROM customers WHERE name = ?", 
            (name,), 
            fetch_one=True
        )
        
        if existing:
            return existing[0]
        
        # Add new customer with default values
        return self.add(name, "", "")

class VehicleModel(BaseModel):
    def get_all(self):
        return self.execute_query("SELECT * FROM vehicles", fetch_all=True)

    def add(self, vehicle_number, vehicle_type, tare_weight):
        query = "INSERT INTO vehicles (vehicle_number, vehicle_type, tare_weight) VALUES (?, ?, ?)"
        return self.execute_query(query, (vehicle_number, vehicle_type, tare_weight))

    def get_tare(self, vehicle_number):
        query = "SELECT tare_weight FROM vehicles WHERE vehicle_number = ?"
        result = self.execute_query(query, (vehicle_number,), fetch_one=True)
        return result[0] if result else 0.0
    
    def add_if_not_exists(self, vehicle_number):
        """Add vehicle if not already exists. Returns vehicle ID."""
        if not vehicle_number or not vehicle_number.strip():
            return None
        
        vehicle_number = vehicle_number.strip().upper()
        
        # Check if exists (case-insensitive)
        existing = self.execute_query(
            "SELECT id FROM vehicles WHERE UPPER(vehicle_number) = ?", 
            (vehicle_number,), 
            fetch_one=True
        )
        
        if existing:
            return existing[0]
        
        # Add new vehicle with default values
        return self.add(vehicle_number, "Unknown", 0.0)

class MaterialModel(BaseModel):
    def get_all(self):
        return self.execute_query("SELECT * FROM materials", fetch_all=True)

    def add(self, name, price):
        query = "INSERT INTO materials (name, price) VALUES (?, ?)"
        return self.execute_query(query, (name, price))

class WeighmentModel(BaseModel):
    def create_ticket(self, vehicle_no, customer, material, first_weight, operator, is_manual=False, amount=0.0, parent_ticket_no=None):
        import datetime
        now = datetime.datetime.now()
        today = now.date()
        
        # Generate daily ticket number (resets to 1 each day) based on the
        # effective activity date:
        # - Completed / second-weight tickets use second_weight_time
        # - First-weight-only tickets use first_weight_time.
        last_ticket = self.execute_query(
            "SELECT MAX(ticket_no) FROM weighments "
            "WHERE date(COALESCE(second_weight_time, first_weight_time)) = date(?)",
            (now,),
            fetch_one=True
        )
        ticket_no = (last_ticket[0] or 0) + 1
        
        query = '''
            INSERT INTO weighments (ticket_no, vehicle_no, customer_name, material_name, 
                                    first_weight, first_weight_time, status, operator_name, is_manual, amount, parent_ticket_no)
            VALUES (?, ?, ?, ?, ?, ?, 'Pending', ?, ?, ?, ?)
        '''
        # execute_query returns lastrowid for INSERT operations
        record_id = self.execute_query(query, (ticket_no, vehicle_no, customer, material, first_weight, now, operator, is_manual, amount, parent_ticket_no))
        
        return record_id  # Return ID instead of ticket_no

    def create_manual_ticket(self, vehicle_no, customer, material, gross_weight, tare_weight, net_weight, operator, amount=0.0):
        """
        Creates a completed ticket directly with manually entered weights.
        Used for 'Full Manual' mode (Admin only).
        """
        import datetime
        now = datetime.datetime.now()
        
        # Generate daily ticket number based on effective activity date
        last_ticket = self.execute_query(
            "SELECT MAX(ticket_no) FROM weighments "
            "WHERE date(COALESCE(second_weight_time, first_weight_time)) = date(?)",
            (now,),
            fetch_one=True
        )
        ticket_no = (last_ticket[0] or 0) + 1
        
        # Round weights to 2 decimals for consistency with bill and reports
        gross_weight = round(float(gross_weight), 2) if gross_weight is not None else 0.0
        tare_weight = round(float(tare_weight), 2) if tare_weight is not None else 0.0
        net_weight = round(float(net_weight), 2) if net_weight is not None else 0.0
        query = '''
            INSERT INTO weighments (ticket_no, vehicle_no, customer_name, material_name, 
                                    first_weight, second_weight, net_weight,
                                    first_weight_time, second_weight_time, 
                                    status, operator_name, is_manual, amount)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Completed', ?, 1, ?)
        '''
        record_id = self.execute_query(query, (ticket_no, vehicle_no, customer, material, 
                                              gross_weight, tare_weight, net_weight, 
                                              now, now, operator, amount))
        
        return record_id, ticket_no  # Return both ID (for printing) and ticket_no (for display)

    def update_first_weighment_net_weight(self, ticket_id, net_weight):
        """
        Update the net weight for a first weighment ticket.
        Used to set net_weight equal to first_weight (manual weight) for first weighments.
        """
        query = '''
            UPDATE weighments 
            SET net_weight = ?
            WHERE id = ?
        '''
        return self.execute_query(query, (net_weight, ticket_id))

    def get_pending_vehicles_today(self, vehicle_no):
        """
        Return ALL weighment records for the given vehicle *for today* that have a
        first weight recorded, regardless of status.

        This allows the UI to show multiple entries (Pending / Completed) for
        the same vehicle on the same day and let the user pick which one to
        use for second weighment / re-weighment.
        """
        import datetime
        today_date = datetime.date.today()

        # Fetch all tickets for this vehicle today that have a first weight
        query = """
            SELECT * FROM weighments
            WHERE UPPER(vehicle_no) = UPPER(?)
              AND first_weight IS NOT NULL
              AND date(first_weight_time) = date(?)
        """
        return self.execute_query(query, (vehicle_no, today_date), fetch_all=True)

    def get_all_vehicle_records(self, vehicle_no):
        """
        Return ALL weighment records for the given vehicle from all dates.
        Used in second weighment mode to show all records (1st, 2nd, manual) for selection.
        Orders by most recent first.
        """
        query = """
            SELECT * FROM weighments
            WHERE UPPER(vehicle_no) = UPPER(?)
            ORDER BY first_weight_time DESC
        """
        return self.execute_query(query, (vehicle_no,), fetch_all=True)


    def complete_ticket(self, first_ticket_id, vehicle_no, customer, material, second_weight, net_weight, operator, amount=0.0, first_weight_override=None):
        import datetime
        now = datetime.datetime.now()
        
        # Get the first ticket's details to use for the second weighment record
        first_ticket = self.execute_query(
            "SELECT ticket_no, first_weight, first_weight_time, parent_ticket_no, status FROM weighments WHERE id = ?", 
            (first_ticket_id,), 
            fetch_one=True
        )
        if not first_ticket:
            return None
        
        first_ticket_no = first_ticket[0]
        selected_ticket_parent = first_ticket[3]  # parent_ticket_no of the selected ticket
        selected_ticket_status = first_ticket[4]  # status of the selected ticket
        
        # Use override if provided (for chaining weighments), otherwise use original first weight
        if first_weight_override is not None:
            original_first_weight = first_weight_override
        else:
            original_first_weight = first_ticket[1]
        
        original_first_weight_time = first_ticket[2]
        
        # Generate new daily ticket number for second weighment based on
        # effective activity date (second_weight_time for completed tickets).
        last_ticket = self.execute_query(
            "SELECT MAX(ticket_no) FROM weighments "
            "WHERE date(COALESCE(second_weight_time, first_weight_time)) = date(?)",
            (now,),
            fetch_one=True
        )
        new_ticket_no = (last_ticket[0] or 0) + 1
        
        # Store net_weight with 2 decimal rounding for consistency with bill and reports
        net_weight_stored = round(float(net_weight), 2) if net_weight is not None else 0.0
        second_weight_stored = round(float(second_weight), 2) if second_weight is not None else 0.0
        original_first_weight = round(float(original_first_weight), 2) if original_first_weight is not None else 0.0

        # Create a new ticket record for second weighment
        query = '''
            INSERT INTO weighments (ticket_no, vehicle_no, customer_name, material_name, 
                                    first_weight, second_weight, second_weight_time, net_weight,
                                    first_weight_time, status, operator_name, is_manual, amount, parent_ticket_no)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Completed', ?, 0, ?, ?)
        '''
        new_record_id = self.execute_query(query, (new_ticket_no, vehicle_no, customer, material, original_first_weight, second_weight_stored, now, net_weight_stored, original_first_weight_time, operator, amount, first_ticket_no))
        
        # CRITICAL FIX: Only update the selected ticket if it's a FIRST weighment (not already completed 2nd weighment)
        # If the selected ticket already has a parent_ticket_no, it's a 2nd weighment and should NOT be updated
        # This prevents overwriting data when chaining weighments (e.g., 1st -> 2nd -> another 2nd)
        if selected_ticket_parent is None and selected_ticket_status != 'Completed':
            query2 = '''
                UPDATE weighments 
                SET status = 'Completed', net_weight = ?
                WHERE id = ?
            '''
            self.execute_query(query2, (net_weight_stored, first_ticket_id))
        # If it's already a completed 2nd weighment, don't update it - it already has its own net_weight
        
        return new_record_id  # Return ID instead of ticket_no

    def get_pending_vehicle(self, vehicle_no):
        """
        Backwards-compatible helper: return a single *pending* ticket for
        this vehicle (any date). Kept for legacy use in other parts of the app.
        """
        query = """
            SELECT * FROM weighments
            WHERE UPPER(vehicle_no) = UPPER(?)
              AND status = 'Pending'
        """
        return self.execute_query(query, (vehicle_no,), fetch_one=True)

    def get_all_weighments(self):
        return self.execute_query("SELECT * FROM weighments ORDER BY id DESC", fetch_all=True)

    def get_weighments_filtered(self, start_date, end_date, vehicle_no=None, customer=None, material=None):
        # Filter by the *effective* activity date:
        # - Completed/manual tickets use second_weight_time when available
        # - Others fall back to first_weight_time.
        query = """
            SELECT * FROM weighments
            WHERE date(COALESCE(second_weight_time, first_weight_time)) BETWEEN ? AND ?
        """
        params = [start_date, end_date]
        
        if vehicle_no:
            query += " AND vehicle_no LIKE ?"
            params.append(f"%{vehicle_no}%")
        if customer and customer != "All":
            query += " AND customer_name = ?"
            params.append(customer)
        if material and material != "All":
            query += " AND material_name = ?"
            params.append(material)
            
        query += " ORDER BY id DESC"
        return self.execute_query(query, tuple(params), fetch_all=True)

    def get_material_stats(self, start_date, end_date):
        # Material stats should also use the effective activity date so
        # completed tickets are counted on the day they were finished.
        query = """
            SELECT material_name, SUM(net_weight) 
            FROM weighments 
            WHERE date(COALESCE(second_weight_time, first_weight_time)) BETWEEN ? AND ? 
            GROUP BY material_name
        """
        return self.execute_query(query, (start_date, end_date), fetch_all=True)

    def get_customer_stats(self, start_date, end_date):
        # Same effective-date rule for customer stats.
        query = """
            SELECT customer_name, SUM(net_weight) 
            FROM weighments 
            WHERE date(COALESCE(second_weight_time, first_weight_time)) BETWEEN ? AND ? 
            GROUP BY customer_name
        """
        return self.execute_query(query, (start_date, end_date), fetch_all=True)

    def get_daily_income_stats(self, start_date, end_date):
        # Daily income: sum amount for all entities in the date range.
        query = """
            SELECT date(COALESCE(second_weight_time, first_weight_time)) as day,
                   SUM(amount) 
            FROM weighments 
            WHERE date(COALESCE(second_weight_time, first_weight_time)) BETWEEN ? AND ?
            GROUP BY day 
            ORDER BY day
        """
        return self.execute_query(query, (start_date, end_date), fetch_all=True)

class SettingsModel(BaseModel):
    def get_setting(self, key, default=None):
        result = self.execute_query("SELECT value FROM settings WHERE key = ?", (key,), fetch_one=True)
        return result[0] if result else default

    def set_setting(self, key, value):
        # Upsert
        existing = self.get_setting(key)
        if existing is not None:
            query = "UPDATE settings SET value = ? WHERE key = ?"
        else:
            query = "INSERT INTO settings (value, key) VALUES (?, ?)"
        return self.execute_query(query, (value, key))
