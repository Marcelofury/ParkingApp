import sqlite3
import hashlib
import datetime
import os
from logger import app_logger
from config import app_config


class DB:
    """Database class for parking management system"""
    
    def __init__(self, db_file=None):
        self.db_file = db_file or app_config.get('database.filename', 'parking.db')
        self.conn = None
        self.cursor = None
        self.connect()
        self.create_tables()
        self.create_default_admin()
        app_logger.info(f"Database initialized: {self.db_file}")
    
    def connect(self):
        """Connect to SQLite database"""
        try:
            self.conn = sqlite3.connect(self.db_file, check_same_thread=False)
            self.cursor = self.conn.cursor()
            # Enable foreign keys
            self.cursor.execute("PRAGMA foreign_keys = ON")
            app_logger.info("Database connected successfully")
        except Exception as e:
            app_logger.error(f"Database connection failed: {e}")
            raise
    
    def create_tables(self):
        """Create database tables if they don't exist"""
        try:
            # Users table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    full_name VARCHAR(100) NOT NULL,
                    email VARCHAR(100),
                    role VARCHAR(20) DEFAULT 'user',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1
                )
            ''')
            
            # Parking slots table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS slots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name VARCHAR(20) UNIQUE NOT NULL,
                    type_allowed VARCHAR(20) NOT NULL,
                    status VARCHAR(10) DEFAULT 'free',
                    hourly_rate DECIMAL(10,2) DEFAULT 5.00,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Vehicles table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS vehicles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    number VARCHAR(20) NOT NULL,
                    type VARCHAR(20) NOT NULL,
                    user VARCHAR(50) NOT NULL,
                    slot_id INTEGER,
                    entry_time TIMESTAMP NOT NULL,
                    exit_time TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (slot_id) REFERENCES slots (id),
                    FOREIGN KEY (user) REFERENCES users (username)
                )
            ''')
            
            # Payments table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS payments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vehicle_number VARCHAR(20) NOT NULL,
                    amount DECIMAL(10,2) NOT NULL,
                    paid_at TIMESTAMP NOT NULL,
                    duration_hours DECIMAL(5,2) NOT NULL,
                    generated_by VARCHAR(50) NOT NULL,
                    receipt_path VARCHAR(255),
                    payment_method VARCHAR(20) DEFAULT 'cash',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (generated_by) REFERENCES users (username)
                )
            ''')
            
            # System settings table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    setting_key VARCHAR(100) UNIQUE NOT NULL,
                    setting_value TEXT NOT NULL,
                    updated_by VARCHAR(50),
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (updated_by) REFERENCES users (username)
                )
            ''')
            
            self.conn.commit()
            app_logger.info("Database tables created/verified successfully")
            
        except Exception as e:
            app_logger.error(f"Error creating tables: {e}")
            raise
    
    def create_default_admin(self):
        """Create default admin user if not exists"""
        try:
            admin_username = app_config.get('admin.default_admin_username', 'admin')
            admin_password = app_config.get('admin.default_admin_password', 'admin123')
            
            if not self.get_user(admin_username):
                password_hash = self._hash_password(admin_password)
                self.cursor.execute(
                    'INSERT INTO users (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)',
                    (admin_username, password_hash, 'System Administrator', 'admin')
                )
                self.conn.commit()
                app_logger.info(f"Default admin user created: {admin_username}")
        except Exception as e:
            app_logger.error(f"Error creating default admin: {e}")
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    # --- User methods ---
    def create_user(self, username, password, full_name, role='user', email=None):
        """Create a new user"""
        try:
            password_hash = self._hash_password(password)
            self.cursor.execute(
                'INSERT INTO users (username, password_hash, full_name, role, email) VALUES (?, ?, ?, ?, ?)',
                (username, password_hash, full_name, role, email)
            )
            self.conn.commit()
            app_logger.info(f"User created: {username}")
        except sqlite3.IntegrityError:
            app_logger.warning(f"User creation failed - username exists: {username}")
            raise Exception("Username already exists")
        except Exception as e:
            app_logger.error(f"Error creating user {username}: {e}")
            raise
    
    def validate_user(self, username, password) -> bool:
        """Validate user credentials"""
        try:
            password_hash = self._hash_password(password)
            self.cursor.execute(
                'SELECT id FROM users WHERE username = ? AND password_hash = ? AND is_active = 1',
                (username, password_hash)
            )
            result = self.cursor.fetchone() is not None
            if result:
                # Update last login
                self.cursor.execute(
                    'UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE username = ?',
                    (username,)
                )
                self.conn.commit()
                app_logger.info(f"User logged in: {username}")
            else:
                app_logger.warning(f"Failed login attempt: {username}")
            return result
        except Exception as e:
            app_logger.error(f"Error validating user {username}: {e}")
            return False
    
    def get_user(self, username):
        """Get user information"""
        try:
            self.cursor.execute(
                'SELECT id, username, full_name, role, email, created_at, last_login, is_active FROM users WHERE username = ?',
                (username,)
            )
            return self.cursor.fetchone()
        except Exception as e:
            app_logger.error(f"Error getting user {username}: {e}")
            return None
    
    def list_users(self):
        """List all users"""
        try:
            self.cursor.execute(
                'SELECT id, username, full_name, role, email, created_at, last_login, is_active FROM users ORDER BY created_at DESC'
            )
            return self.cursor.fetchall()
        except Exception as e:
            app_logger.error(f"Error listing users: {e}")
            return []
    
    def update_password(self, username, new_password):
        """Update user password"""
        try:
            password_hash = self._hash_password(new_password)
            self.cursor.execute(
                'UPDATE users SET password_hash = ? WHERE username = ?',
                (password_hash, username)
            )
            self.conn.commit()
            app_logger.info(f"Password updated for user: {username}")
        except Exception as e:
            app_logger.error(f"Error updating password for {username}: {e}")
            raise
    
    def delete_user(self, username):
        """Delete user (soft delete by setting is_active = 0)"""
        try:
            self.cursor.execute(
                'UPDATE users SET is_active = 0 WHERE username = ?',
                (username,)
            )
            self.conn.commit()
            app_logger.info(f"User deactivated: {username}")
        except Exception as e:
            app_logger.error(f"Error deactivating user {username}: {e}")
            raise
    
    # --- Slot methods ---
    def create_slot(self, name, type_allowed, hourly_rate=None):
        """Create a new parking slot"""
        try:
            if hourly_rate is None:
                if type_allowed.lower() == 'car':
                    hourly_rate = app_config.get('parking_fees.car_hourly_rate', 5.0)
                else:
                    hourly_rate = app_config.get('parking_fees.motorcycle_hourly_rate', 3.0)
            
            self.cursor.execute(
                'INSERT INTO slots (name, type_allowed, hourly_rate) VALUES (?, ?, ?)',
                (name, type_allowed, hourly_rate)
            )
            self.conn.commit()
            app_logger.info(f"Slot created: {name}")
        except sqlite3.IntegrityError:
            app_logger.warning(f"Slot creation failed - name exists: {name}")
            raise Exception("Slot name already exists")
        except Exception as e:
            app_logger.error(f"Error creating slot {name}: {e}")
            raise
    
    def list_slots(self):
        """List all parking slots"""
        try:
            self.cursor.execute(
                'SELECT id, name, type_allowed, status, hourly_rate, created_at, updated_at FROM slots ORDER BY name'
            )
            return self.cursor.fetchall()
        except Exception as e:
            app_logger.error(f"Error listing slots: {e}")
            return []
    
    def update_slot(self, slot_id, **kwargs):
        """Update slot information"""
        try:
            set_clauses = []
            values = []
            for key, value in kwargs.items():
                if key in ['name', 'type_allowed', 'status', 'hourly_rate']:
                    set_clauses.append(f"{key} = ?")
                    values.append(value)
            
            if set_clauses:
                set_clauses.append("updated_at = CURRENT_TIMESTAMP")
                values.append(slot_id)
                query = f"UPDATE slots SET {', '.join(set_clauses)} WHERE id = ?"
                self.cursor.execute(query, values)
                self.conn.commit()
                app_logger.info(f"Slot updated: {slot_id}")
        except Exception as e:
            app_logger.error(f"Error updating slot {slot_id}: {e}")
            raise
    
    def delete_slot(self, slot_id):
        """Delete parking slot"""
        try:
            # Check if slot is occupied
            self.cursor.execute('SELECT status FROM slots WHERE id = ?', (slot_id,))
            result = self.cursor.fetchone()
            if result and result[0] == 'occupied':
                raise Exception("Cannot delete occupied slot")
            
            self.cursor.execute('DELETE FROM slots WHERE id = ?', (slot_id,))
            self.conn.commit()
            app_logger.info(f"Slot deleted: {slot_id}")
        except Exception as e:
            app_logger.error(f"Error deleting slot {slot_id}: {e}")
            raise

    def get_free_slot_for_type(self, vtype):
        """Get a free parking slot for the specified vehicle type"""
        try:
            self.cursor.execute(
                "SELECT id, name, hourly_rate FROM slots WHERE status='free' AND (type_allowed=? OR type_allowed='Both') LIMIT 1", 
                (vtype,)
            )
            result = self.cursor.fetchone()
            app_logger.info(f"Free slot search for {vtype}: {'Found' if result else 'Not found'}")
            return result
        except Exception as e:
            app_logger.error(f"Error finding free slot for {vtype}: {e}")
            return None

    # --- Vehicle methods ---
    def park_vehicle(self, number, vtype, username, slot_id, entry_time):
        """Park a vehicle in the specified slot"""
        try:
            self.cursor.execute(
                'INSERT INTO vehicles(number, type, user, slot_id, entry_time, exit_time) VALUES(?, ?, ?, ?, ?, NULL)',
                (number, vtype, username, slot_id, entry_time)
            )
            self.cursor.execute('UPDATE slots SET status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?', ('occupied', slot_id))
            self.conn.commit()
            app_logger.info(f"Vehicle parked: {number} in slot {slot_id}")
        except Exception as e:
            app_logger.error(f"Error parking vehicle {number}: {e}")
            raise

    def exit_vehicle(self, number, exit_time):
        """Exit a vehicle and free up the slot"""
        try:
            self.cursor.execute(
                'UPDATE vehicles SET exit_time=? WHERE number=? AND exit_time IS NULL', 
                (exit_time, number)
            )
            # Free up the slot
            self.cursor.execute(
                'SELECT slot_id FROM vehicles WHERE number=? ORDER BY id DESC LIMIT 1', 
                (number,)
            )
            result = self.cursor.fetchone()
            if result and result[0]:
                self.cursor.execute(
                    'UPDATE slots SET status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?', 
                    ('free', result[0])
                )
            self.conn.commit()
            app_logger.info(f"Vehicle exited: {number}")
            return self.cursor.rowcount > 0
        except Exception as e:
            app_logger.error(f"Error exiting vehicle {number}: {e}")
            return False

    def list_parked(self):
        """List all parking records"""
        try:
            self.cursor.execute(
                'SELECT id, number, type, user, slot_id, entry_time, exit_time FROM vehicles ORDER BY id DESC'
            )
            return self.cursor.fetchall()
        except Exception as e:
            app_logger.error(f"Error listing parked vehicles: {e}")
            return []

    def get_last_vehicle_record(self, number):
        """Get the last parking record for a vehicle"""
        try:
            self.cursor.execute(
                'SELECT id, number, type, user, slot_id, entry_time, exit_time FROM vehicles WHERE number=? ORDER BY id DESC LIMIT 1', 
                (number,)
            )
            return self.cursor.fetchone()
        except Exception as e:
            app_logger.error(f"Error getting last record for vehicle {number}: {e}")
            return None

    def search_vehicles(self, search_term, status_filter=None):
        """Search vehicles by number, type, or user"""
        try:
            query = '''
                SELECT v.id, v.number, v.type, v.user, v.slot_id, v.entry_time, v.exit_time, s.name as slot_name
                FROM vehicles v 
                LEFT JOIN slots s ON v.slot_id = s.id
                WHERE (v.number LIKE ? OR v.type LIKE ? OR v.user LIKE ?)
            '''
            params = [f'%{search_term}%', f'%{search_term}%', f'%{search_term}%']
            
            if status_filter == 'parked':
                query += ' AND v.exit_time IS NULL'
            elif status_filter == 'exited':
                query += ' AND v.exit_time IS NOT NULL'
            
            query += ' ORDER BY v.id DESC'
            
            self.cursor.execute(query, params)
            return self.cursor.fetchall()
        except Exception as e:
            app_logger.error(f"Error searching vehicles: {e}")
            return []

    # --- Payment methods ---
    def record_payment(self, vehicle_number, amount, duration_hours, generated_by, receipt_path=None, payment_method='cash'):
        """Record a payment transaction"""
        try:
            paid_at = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.cursor.execute(
                'INSERT INTO payments(vehicle_number, amount, paid_at, duration_hours, generated_by, receipt_path, payment_method) VALUES(?, ?, ?, ?, ?, ?, ?)',
                (vehicle_number, amount, paid_at, duration_hours, generated_by, receipt_path, payment_method)
            )
            self.conn.commit()
            app_logger.info(f"Payment recorded: ${amount} for vehicle {vehicle_number}")
        except Exception as e:
            app_logger.error(f"Error recording payment for {vehicle_number}: {e}")
            raise

    def list_payments(self, limit=None):
        """List payment transactions"""
        try:
            query = 'SELECT id, vehicle_number, amount, paid_at, duration_hours, generated_by, receipt_path, payment_method FROM payments ORDER BY id DESC'
            if limit:
                query += f' LIMIT {limit}'
            self.cursor.execute(query)
            return self.cursor.fetchall()
        except Exception as e:
            app_logger.error(f"Error listing payments: {e}")
            return []

    def get_payment_stats(self, start_date=None, end_date=None):
        """Get payment statistics for a date range"""
        try:
            query = 'SELECT COUNT(*) as total_transactions, SUM(amount) as total_revenue, AVG(amount) as avg_amount FROM payments'
            params = []
            
            if start_date and end_date:
                query += ' WHERE paid_at BETWEEN ? AND ?'
                params = [start_date, end_date]
            
            self.cursor.execute(query, params)
            return self.cursor.fetchone()
        except Exception as e:
            app_logger.error(f"Error getting payment stats: {e}")
            return (0, 0, 0)

    # --- System settings methods ---
    def get_setting(self, key, default_value=None):
        """Get a system setting value"""
        try:
            self.cursor.execute('SELECT setting_value FROM system_settings WHERE setting_key = ?', (key,))
            result = self.cursor.fetchone()
            return result[0] if result else default_value
        except Exception as e:
            app_logger.error(f"Error getting setting {key}: {e}")
            return default_value

    def set_setting(self, key, value, updated_by):
        """Set a system setting value"""
        try:
            self.cursor.execute(
                '''INSERT OR REPLACE INTO system_settings (setting_key, setting_value, updated_by, updated_at) 
                   VALUES (?, ?, ?, CURRENT_TIMESTAMP)''',
                (key, value, updated_by)
            )
            self.conn.commit()
            app_logger.info(f"Setting updated: {key} by {updated_by}")
        except Exception as e:
            app_logger.error(f"Error setting {key}: {e}")
            raise

    def calculate_parking_fee(self, entry_time, exit_time, vehicle_type, slot_id):
        """Calculate parking fee based on duration and vehicle type"""
        try:
            # Get slot hourly rate
            self.cursor.execute('SELECT hourly_rate FROM slots WHERE id = ?', (slot_id,))
            result = self.cursor.fetchone()
            hourly_rate = result[0] if result else app_config.get(f'parking_fees.{vehicle_type.lower()}_hourly_rate', 5.0)
            
            # Calculate duration
            entry_dt = datetime.datetime.strptime(entry_time, '%Y-%m-%d %H:%M:%S')
            exit_dt = datetime.datetime.strptime(exit_time, '%Y-%m-%d %H:%M:%S')
            duration_hours = (exit_dt - entry_dt).total_seconds() / 3600
            
            # Apply minimum charge
            min_hours = app_config.get('parking_fees.minimum_charge_hours', 1)
            if duration_hours < min_hours:
                duration_hours = min_hours
            
            # Calculate fee
            fee = duration_hours * hourly_rate
            
            app_logger.info(f"Parking fee calculated: ${fee:.2f} for {duration_hours:.2f} hours")
            return fee, duration_hours
        except Exception as e:
            app_logger.error(f"Error calculating parking fee: {e}")
            return 0.0, 0.0

    def get_dashboard_stats(self):
        """Get dashboard statistics"""
        try:
            stats = {}
            
            # Total slots
            self.cursor.execute('SELECT COUNT(*) FROM slots')
            stats['total_slots'] = self.cursor.fetchone()[0]
            
            # Free slots
            self.cursor.execute("SELECT COUNT(*) FROM slots WHERE status='free'")
            stats['free_slots'] = self.cursor.fetchone()[0]
            
            # Occupied slots
            stats['occupied_slots'] = stats['total_slots'] - stats['free_slots']
            
            # Total parked (currently)
            self.cursor.execute('SELECT COUNT(*) FROM vehicles WHERE exit_time IS NULL')
            stats['currently_parked'] = self.cursor.fetchone()[0]
            
            # Today's revenue
            today = datetime.datetime.now().strftime('%Y-%m-%d')
            self.cursor.execute('SELECT COALESCE(SUM(amount), 0) FROM payments WHERE DATE(paid_at) = ?', (today,))
            stats['today_revenue'] = self.cursor.fetchone()[0]
            
            # Total users
            self.cursor.execute('SELECT COUNT(*) FROM users WHERE is_active = 1')
            stats['total_users'] = self.cursor.fetchone()[0]
            
            return stats
        except Exception as e:
            app_logger.error(f"Error getting dashboard stats: {e}")
            return {}

    def close(self):
        """Close database connection"""
        try:
            if self.conn:
                self.conn.close()
                app_logger.info("Database connection closed")
        except Exception as e:
            app_logger.error(f"Error closing database: {e}")