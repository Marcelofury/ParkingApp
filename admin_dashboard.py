# admin_dashboard.py
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import datetime
from utils.theme import *
from utils.toast import toast
from validators import Validators
from logger import app_logger
from config import app_config


class AdminDashboard(tk.Frame):
    """Enhanced admin dashboard for system management"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG)
        self.controller = controller
        self.grid(row=0, column=0, sticky='nsew')
        self.current_tab = None
        self.build()
        app_logger.info("Admin dashboard initialized")
    
    def build(self):
        """Build the admin dashboard interface"""
        # Configure grid weights
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Header
        self.create_header()
        
        # Main content with tabs
        self.create_main_content()
        
        # Status bar
        self.create_status_bar()
    
    def create_header(self):
        """Create admin header"""
        header_frame = tk.Frame(self, bg='#e74c3c', height=80)
        header_frame.grid(row=0, column=0, sticky='ew')
        header_frame.grid_propagate(False)
        header_frame.grid_columnconfigure(1, weight=1)
        
        # Title
        title_label = tk.Label(
            header_frame, text='🛠️ Admin Dashboard', font=('Segoe UI', 18, 'bold'),
            bg='#e74c3c', fg='white'
        )
        title_label.grid(row=0, column=0, padx=20, pady=20, sticky='w')
        
        # Header buttons
        buttons_frame = tk.Frame(header_frame, bg='#e74c3c')
        buttons_frame.grid(row=0, column=1, padx=20, pady=20, sticky='e')
        
        tk.Button(
            buttons_frame, text='📊 Dashboard', bg='#3498db', fg='white',
            font=BODY_FONT, command=lambda: self.controller.show_page('DashboardPage')
        ).grid(row=0, column=0, padx=5)
        
        tk.Button(
            buttons_frame, text='🔓 Logout', bg='#95a5a6', fg='white',
            font=BODY_FONT, command=self.do_logout
        ).grid(row=0, column=1, padx=5)
    
    def create_main_content(self):
        """Create main content with tabbed interface"""
        # Notebook for tabs
        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=1, column=0, sticky='nsew', padx=20, pady=10)
        
        # Create tabs
        self.create_overview_tab()
        self.create_users_tab()
        self.create_slots_tab()
        self.create_payments_tab()
        self.create_reports_tab()
        self.create_settings_tab()
    
    def create_overview_tab(self):
        """Create overview/statistics tab"""
        overview_frame = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(overview_frame, text='📈 Overview')
        
        overview_frame.grid_rowconfigure(1, weight=1)
        overview_frame.grid_columnconfigure(0, weight=1)
        
        # Statistics cards
        stats_frame = tk.Frame(overview_frame, bg=BG)
        stats_frame.grid(row=0, column=0, sticky='ew', pady=20)
        
        for i in range(4):
            stats_frame.grid_columnconfigure(i, weight=1)
        
        # Create stat cards
        self.overview_stats = {}
        self.overview_stats['users'] = self.create_admin_stat_card(
            stats_frame, '👥 Total Users', '0', '#3498db', 0, 0
        )
        self.overview_stats['slots'] = self.create_admin_stat_card(
            stats_frame, '🏁 Total Slots', '0', '#e74c3c', 0, 1
        )
        self.overview_stats['revenue'] = self.create_admin_stat_card(
            stats_frame, '💰 Total Revenue', '$0', '#27ae60', 0, 2
        )
        self.overview_stats['transactions'] = self.create_admin_stat_card(
            stats_frame, '💳 Transactions', '0', '#f39c12', 0, 3
        )
        
        # Charts frame
        charts_frame = tk.Frame(overview_frame, bg=BG)
        charts_frame.grid(row=1, column=0, sticky='nsew', padx=20)
        charts_frame.grid_rowconfigure(0, weight=1)
        charts_frame.grid_columnconfigure(0, weight=1)
        charts_frame.grid_columnconfigure(1, weight=1)
        
        # Recent activity
        activity_frame = tk.LabelFrame(charts_frame, text="Recent Activity", bg=CARD, font=('Segoe UI', 12, 'bold'))
        activity_frame.grid(row=0, column=0, sticky='nsew', padx=(0, 10))
        
        self.activity_text = tk.Text(activity_frame, height=15, width=40, bg=CARD)
        activity_scroll = ttk.Scrollbar(activity_frame, orient='vertical', command=self.activity_text.yview)
        self.activity_text.configure(yscrollcommand=activity_scroll.set)
        
        self.activity_text.grid(row=0, column=0, sticky='nsew', padx=10, pady=10)
        activity_scroll.grid(row=0, column=1, sticky='ns', pady=10)
        activity_frame.grid_rowconfigure(0, weight=1)
        activity_frame.grid_columnconfigure(0, weight=1)
        
        # System status
        status_frame = tk.LabelFrame(charts_frame, text="System Status", bg=CARD, font=('Segoe UI', 12, 'bold'))
        status_frame.grid(row=0, column=1, sticky='nsew', padx=(10, 0))
        
        self.status_text = tk.Text(status_frame, height=15, width=40, bg=CARD)
        status_scroll = ttk.Scrollbar(status_frame, orient='vertical', command=self.status_text.yview)
        self.status_text.configure(yscrollcommand=status_scroll.set)
        
        self.status_text.grid(row=0, column=0, sticky='nsew', padx=10, pady=10)
        status_scroll.grid(row=0, column=1, sticky='ns', pady=10)
        status_frame.grid_rowconfigure(0, weight=1)
        status_frame.grid_columnconfigure(0, weight=1)
    
    def create_admin_stat_card(self, parent, title, value, color, row, col):
        """Create admin stat card"""
        card = tk.Frame(parent, bg=CARD, relief='raised', bd=2)
        card.grid(row=row, column=col, padx=10, pady=10, sticky='ew')
        
        tk.Label(card, text=title, bg=CARD, font=('Segoe UI', 11), fg=TEXT).pack(pady=(15, 5))
        value_label = tk.Label(card, text=value, bg=CARD, font=('Segoe UI', 20, 'bold'), fg=color)
        value_label.pack(pady=(0, 15))
        
        return value_label
    
    def create_users_tab(self):
        """Create users management tab"""
        users_frame = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(users_frame, text='👥 Users')
        
        users_frame.grid_rowconfigure(1, weight=1)
        users_frame.grid_columnconfigure(0, weight=1)
        
        # Users controls
        controls_frame = tk.Frame(users_frame, bg=BG)
        controls_frame.grid(row=0, column=0, sticky='ew', padx=20, pady=10)
        
        tk.Button(
            controls_frame, text='➕ Add User', bg=SUCCESS, fg='white',
            font=BODY_FONT, command=self.add_user
        ).pack(side='left', padx=(0, 10))
        
        tk.Button(
            controls_frame, text='✏️ Edit User', bg=ACCENT, fg='white',
            font=BODY_FONT, command=self.edit_user
        ).pack(side='left', padx=(0, 10))
        
        tk.Button(
            controls_frame, text='🗑️ Delete User', bg=ERROR, fg='white',
            font=BODY_FONT, command=self.delete_user
        ).pack(side='left', padx=(0, 10))
        
        tk.Button(
            controls_frame, text='🔄 Refresh', bg='#6c5ce7', fg='white',
            font=BODY_FONT, command=self.refresh_users
        ).pack(side='right')
        
        # Users treeview
        tree_frame = tk.Frame(users_frame, bg=BG)
        tree_frame.grid(row=1, column=0, sticky='nsew', padx=20, pady=(0, 20))
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        columns = ('ID', 'Username', 'Full Name', 'Role', 'Email', 'Created', 'Last Login', 'Status')
        self.users_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        for col in columns:
            self.users_tree.heading(col, text=col)
            self.users_tree.column(col, width=100)
        
        users_scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.users_tree.yview)
        self.users_tree.configure(yscrollcommand=users_scroll.set)
        
        self.users_tree.grid(row=0, column=0, sticky='nsew')
        users_scroll.grid(row=0, column=1, sticky='ns')
    
    def create_slots_tab(self):
        """Create slots management tab"""
        slots_frame = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(slots_frame, text='🏁 Slots')
        
        slots_frame.grid_rowconfigure(1, weight=1)
        slots_frame.grid_columnconfigure(0, weight=1)
        
        # Slots controls
        controls_frame = tk.Frame(slots_frame, bg=BG)
        controls_frame.grid(row=0, column=0, sticky='ew', padx=20, pady=10)
        
        tk.Button(
            controls_frame, text='➕ Add Slot', bg=SUCCESS, fg='white',
            font=BODY_FONT, command=self.add_slot
        ).pack(side='left', padx=(0, 10))
        
        tk.Button(
            controls_frame, text='✏️ Edit Slot', bg=ACCENT, fg='white',
            font=BODY_FONT, command=self.edit_slot
        ).pack(side='left', padx=(0, 10))
        
        tk.Button(
            controls_frame, text='🗑️ Delete Slot', bg=ERROR, fg='white',
            font=BODY_FONT, command=self.delete_slot
        ).pack(side='left', padx=(0, 10))
        
        tk.Button(
            controls_frame, text='🔄 Refresh', bg='#6c5ce7', fg='white',
            font=BODY_FONT, command=self.refresh_slots
        ).pack(side='right')
        
        # Slots treeview
        tree_frame = tk.Frame(slots_frame, bg=BG)
        tree_frame.grid(row=1, column=0, sticky='nsew', padx=20, pady=(0, 20))
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        columns = ('ID', 'Name', 'Type Allowed', 'Status', 'Hourly Rate', 'Created', 'Updated')
        self.slots_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        for col in columns:
            self.slots_tree.heading(col, text=col)
            self.slots_tree.column(col, width=100)
        
        slots_scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.slots_tree.yview)
        self.slots_tree.configure(yscrollcommand=slots_scroll.set)
        
        self.slots_tree.grid(row=0, column=0, sticky='nsew')
        slots_scroll.grid(row=0, column=1, sticky='ns')
    
    def create_payments_tab(self):
        """Create payments management tab"""
        payments_frame = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(payments_frame, text='💳 Payments')
        
        payments_frame.grid_rowconfigure(1, weight=1)
        payments_frame.grid_columnconfigure(0, weight=1)
        
        # Payments controls
        controls_frame = tk.Frame(payments_frame, bg=BG)
        controls_frame.grid(row=0, column=0, sticky='ew', padx=20, pady=10)
        
        tk.Button(
            controls_frame, text='📊 Payment Stats', bg='#00b894', fg='white',
            font=BODY_FONT, command=self.show_payment_stats
        ).pack(side='left', padx=(0, 10))
        
        tk.Button(
            controls_frame, text='📋 Export Payments', bg='#fdcb6e', fg='white',
            font=BODY_FONT, command=self.export_payments
        ).pack(side='left', padx=(0, 10))
        
        tk.Button(
            controls_frame, text='🔄 Refresh', bg='#6c5ce7', fg='white',
            font=BODY_FONT, command=self.refresh_payments
        ).pack(side='right')
        
        # Payments treeview
        tree_frame = tk.Frame(payments_frame, bg=BG)
        tree_frame.grid(row=1, column=0, sticky='nsew', padx=20, pady=(0, 20))
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        columns = ('ID', 'Vehicle', 'Amount', 'Date', 'Duration', 'By', 'Method')
        self.payments_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        for col in columns:
            self.payments_tree.heading(col, text=col)
            self.payments_tree.column(col, width=100)
        
        payments_scroll = ttk.Scrollbar(tree_frame, orient='vertical', command=self.payments_tree.yview)
        self.payments_tree.configure(yscrollcommand=payments_scroll.set)
        
        self.payments_tree.grid(row=0, column=0, sticky='nsew')
        payments_scroll.grid(row=0, column=1, sticky='ns')
    
    def create_reports_tab(self):
        """Create reports tab"""
        reports_frame = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(reports_frame, text='📊 Reports')
        
        # Reports grid
        reports_frame.grid_rowconfigure(1, weight=1)
        reports_frame.grid_columnconfigure(0, weight=1)
        reports_frame.grid_columnconfigure(1, weight=1)
        
        # PDF Reports
        pdf_frame = tk.LabelFrame(reports_frame, text="PDF Reports", bg=CARD, font=('Segoe UI', 12, 'bold'))
        pdf_frame.grid(row=0, column=0, sticky='nsew', padx=(20, 10), pady=20)
        
        tk.Button(
            pdf_frame, text='📄 Parking Report', bg='#e17055', fg='white',
            font=BODY_FONT, command=self.generate_parking_report_pdf, width=20
        ).pack(pady=10)
        
        tk.Button(
            pdf_frame, text='📄 Daily Summary', bg='#e17055', fg='white',
            font=BODY_FONT, command=self.generate_daily_summary_pdf, width=20
        ).pack(pady=5)
        
        tk.Button(
            pdf_frame, text='📄 Monthly Report', bg='#e17055', fg='white',
            font=BODY_FONT, command=self.generate_monthly_report_pdf, width=20
        ).pack(pady=5)
        
        # Excel Reports
        excel_frame = tk.LabelFrame(reports_frame, text="Excel Reports", bg=CARD, font=('Segoe UI', 12, 'bold'))
        excel_frame.grid(row=0, column=1, sticky='nsew', padx=(10, 20), pady=20)
        
        tk.Button(
            excel_frame, text='📊 Payment Report', bg='#00b894', fg='white',
            font=BODY_FONT, command=self.generate_payment_report_excel, width=20
        ).pack(pady=10)
        
        tk.Button(
            excel_frame, text='📊 User Report', bg='#00b894', fg='white',
            font=BODY_FONT, command=self.generate_user_report_excel, width=20
        ).pack(pady=5)
        
        tk.Button(
            excel_frame, text='📊 Slot Utilization', bg='#00b894', fg='white',
            font=BODY_FONT, command=self.generate_slot_utilization_excel, width=20
        ).pack(pady=5)
        
        # Report settings
        settings_frame = tk.LabelFrame(reports_frame, text="Report Settings", bg=CARD, font=('Segoe UI', 12, 'bold'))
        settings_frame.grid(row=1, column=0, columnspan=2, sticky='ew', padx=20, pady=(0, 20))
        
        # Date range selection
        date_frame = tk.Frame(settings_frame, bg=CARD)
        date_frame.pack(pady=10)
        
        tk.Label(date_frame, text='From:', bg=CARD).grid(row=0, column=0, padx=5)
        self.start_date_var = tk.StringVar(value=datetime.datetime.now().strftime('%Y-%m-%d'))
        tk.Entry(date_frame, textvariable=self.start_date_var, width=12).grid(row=0, column=1, padx=5)
        
        tk.Label(date_frame, text='To:', bg=CARD).grid(row=0, column=2, padx=5)
        self.end_date_var = tk.StringVar(value=datetime.datetime.now().strftime('%Y-%m-%d'))
        tk.Entry(date_frame, textvariable=self.end_date_var, width=12).grid(row=0, column=3, padx=5)
    
    def create_settings_tab(self):
        """Create system settings tab"""
        settings_frame = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(settings_frame, text='⚙️ Settings')
        
        # Settings sections
        sections_frame = tk.Frame(settings_frame, bg=BG)
        sections_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Parking rates
        rates_frame = tk.LabelFrame(sections_frame, text="Parking Rates", bg=CARD, font=('Segoe UI', 12, 'bold'))
        rates_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(rates_frame, text='Car hourly rate ($):', bg=CARD).grid(row=0, column=0, padx=10, pady=5, sticky='w')
        self.car_rate_var = tk.StringVar(value=str(app_config.get('parking_fees.car_hourly_rate', 5.0)))
        tk.Entry(rates_frame, textvariable=self.car_rate_var, width=10).grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(rates_frame, text='Motorcycle hourly rate ($):', bg=CARD).grid(row=1, column=0, padx=10, pady=5, sticky='w')
        self.motorcycle_rate_var = tk.StringVar(value=str(app_config.get('parking_fees.motorcycle_hourly_rate', 3.0)))
        tk.Entry(rates_frame, textvariable=self.motorcycle_rate_var, width=10).grid(row=1, column=1, padx=10, pady=5)
        
        tk.Label(rates_frame, text='Minimum charge (hours):', bg=CARD).grid(row=2, column=0, padx=10, pady=5, sticky='w')
        self.min_hours_var = tk.StringVar(value=str(app_config.get('parking_fees.minimum_charge_hours', 1)))
        tk.Entry(rates_frame, textvariable=self.min_hours_var, width=10).grid(row=2, column=1, padx=10, pady=5)
        
        tk.Button(
            rates_frame, text='💾 Save Rates', bg=SUCCESS, fg='white',
            font=BODY_FONT, command=self.save_parking_rates
        ).grid(row=3, column=0, columnspan=2, pady=10)
        
        # Email settings
        email_frame = tk.LabelFrame(sections_frame, text="Email Settings", bg=CARD, font=('Segoe UI', 12, 'bold'))
        email_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(email_frame, text='SMTP Server:', bg=CARD).grid(row=0, column=0, padx=10, pady=5, sticky='w')
        self.smtp_server_var = tk.StringVar(value=app_config.get('email.smtp_server', 'smtp.gmail.com'))
        tk.Entry(email_frame, textvariable=self.smtp_server_var, width=30).grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(email_frame, text='SMTP Port:', bg=CARD).grid(row=1, column=0, padx=10, pady=5, sticky='w')
        self.smtp_port_var = tk.StringVar(value=str(app_config.get('email.smtp_port', 587)))
        tk.Entry(email_frame, textvariable=self.smtp_port_var, width=10).grid(row=1, column=1, padx=10, pady=5, sticky='w')
        
        tk.Label(email_frame, text='Sender Email:', bg=CARD).grid(row=2, column=0, padx=10, pady=5, sticky='w')
        self.sender_email_var = tk.StringVar(value=app_config.get('email.sender_email', ''))
        tk.Entry(email_frame, textvariable=self.sender_email_var, width=30).grid(row=2, column=1, padx=10, pady=5)
        
        tk.Label(email_frame, text='Sender Password:', bg=CARD).grid(row=3, column=0, padx=10, pady=5, sticky='w')
        self.sender_password_var = tk.StringVar(value=app_config.get('email.sender_password', ''))
        tk.Entry(email_frame, textvariable=self.sender_password_var, width=30, show='*').grid(row=3, column=1, padx=10, pady=5)
        
        email_buttons = tk.Frame(email_frame, bg=CARD)
        email_buttons.grid(row=4, column=0, columnspan=2, pady=10)
        
        tk.Button(
            email_buttons, text='💾 Save Email', bg=SUCCESS, fg='white',
            font=BODY_FONT, command=self.save_email_settings
        ).pack(side='left', padx=(0, 10))
        
        tk.Button(
            email_buttons, text='🧪 Test Email', bg=ACCENT, fg='white',
            font=BODY_FONT, command=self.test_email_connection
        ).pack(side='left')
        
        # System info
        info_frame = tk.LabelFrame(sections_frame, text="System Information", bg=CARD, font=('Segoe UI', 12, 'bold'))
        info_frame.pack(fill='x')
        
        self.system_info_text = tk.Text(info_frame, height=8, bg=CARD, font=('Courier', 9))
        self.system_info_text.pack(fill='x', padx=10, pady=10)
        
        tk.Button(
            info_frame, text='🔄 Refresh Info', bg=ACCENT, fg='white',
            font=BODY_FONT, command=self.refresh_system_info
        ).pack(pady=(0, 10))
    
    def create_status_bar(self):
        """Create admin status bar"""
        status_frame = tk.Frame(self, bg='#2c3e50', height=25)
        status_frame.grid(row=2, column=0, sticky='ew')
        status_frame.grid_propagate(False)
        status_frame.grid_columnconfigure(1, weight=1)
        
        self.admin_status_label = tk.Label(status_frame, text='Admin Ready', bg='#2c3e50', fg='white', font=('Segoe UI', 9))
        self.admin_status_label.grid(row=0, column=0, padx=10, sticky='w')
        
        self.admin_time_label = tk.Label(status_frame, text='', bg='#2c3e50', fg='white', font=('Segoe UI', 9))
        self.admin_time_label.grid(row=0, column=1, padx=10, sticky='e')
        
        self.update_admin_time()
    
    def update_admin_time(self):
        """Update admin status bar time"""
        current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.admin_time_label.config(text=f'Admin Session: {current_time}')
        self.after(1000, self.update_admin_time)
    
    # Tab refresh methods
    def refresh(self):
        """Refresh all admin data"""
        try:
            self.refresh_overview()
            self.refresh_users()
            self.refresh_slots()
            self.refresh_payments()
            self.refresh_system_info()
            
            self.admin_status_label.config(text='Data refreshed successfully')
            app_logger.info("Admin dashboard refreshed")
            
        except Exception as e:
            app_logger.error(f"Error refreshing admin dashboard: {e}")
            self.admin_status_label.config(text=f'Refresh error: {e}')
    
    def refresh_overview(self):
        """Refresh overview statistics"""
        try:
            stats = self.controller.db.get_dashboard_stats()
            payment_stats = self.controller.db.get_payment_stats()
            
            self.overview_stats['users'].config(text=str(stats.get('total_users', 0)))
            self.overview_stats['slots'].config(text=str(stats.get('total_slots', 0)))
            self.overview_stats['revenue'].config(text=f"${payment_stats[1] or 0:.2f}")
            self.overview_stats['transactions'].config(text=str(payment_stats[0] or 0))
            
            # Update activity log
            self.activity_text.delete('1.0', tk.END)
            recent_vehicles = self.controller.db.list_parked()[:10]  # Last 10 records
            
            self.activity_text.insert(tk.END, "Recent Vehicle Activities:\n\n")
            for record in recent_vehicles:
                status = "Parked" if record[6] is None else "Exited"
                self.activity_text.insert(tk.END, f"• {record[1]} ({record[2]}) - {status}\n")
                self.activity_text.insert(tk.END, f"  Entry: {record[5]}\n")
                if record[6]:
                    self.activity_text.insert(tk.END, f"  Exit: {record[6]}\n")
                self.activity_text.insert(tk.END, "\n")
            
            # Update system status
            self.status_text.delete('1.0', tk.END)
            self.status_text.insert(tk.END, "System Status:\n\n")
            self.status_text.insert(tk.END, f"✅ Database: Connected\n")
            self.status_text.insert(tk.END, f"✅ Logging: Active\n")
            self.status_text.insert(tk.END, f"✅ User Sessions: {stats.get('total_users', 0)} users\n")
            self.status_text.insert(tk.END, f"✅ Free Slots: {stats.get('free_slots', 0)}/{stats.get('total_slots', 0)}\n\n")
            
            # Email test
            try:
                from email_sender import EmailSender
                email_sender = EmailSender()
                success, _ = email_sender.test_connection()
                email_status = "✅ Connected" if success else "❌ Not configured"
            except:
                email_status = "❌ Not available"
            
            self.status_text.insert(tk.END, f"Email Service: {email_status}\n")
            
        except Exception as e:
            app_logger.error(f"Error refreshing overview: {e}")
    
    def refresh_users(self):
        """Refresh users list"""
        try:
            # Clear existing items
            for item in self.users_tree.get_children():
                self.users_tree.delete(item)
            
            # Get users data
            users = self.controller.db.list_users()
            
            for user in users:
                status = "Active" if user[7] else "Inactive"
                values = (
                    user[0],  # ID
                    user[1],  # Username
                    user[2],  # Full Name
                    user[3],  # Role
                    user[4] if user[4] else 'N/A',  # Email
                    user[5],  # Created
                    user[6] if user[6] else 'Never',  # Last Login
                    status  # Status
                )
                
                item_id = self.users_tree.insert('', 'end', values=values)
                if not user[7]:  # Inactive user
                    self.users_tree.item(item_id, tags=('inactive',))
            
            # Configure tags
            self.users_tree.tag_configure('inactive', background='#ffebee')
            
        except Exception as e:
            app_logger.error(f"Error refreshing users: {e}")
    
    def refresh_slots(self):
        """Refresh slots list"""
        try:
            # Clear existing items
            for item in self.slots_tree.get_children():
                self.slots_tree.delete(item)
            
            # Get slots data
            slots = self.controller.db.list_slots()
            
            for slot in slots:
                values = (
                    slot[0],  # ID
                    slot[1],  # Name
                    slot[2],  # Type Allowed
                    slot[3],  # Status
                    f"${slot[4]:.2f}",  # Hourly Rate
                    slot[5],  # Created
                    slot[6]   # Updated
                )
                
                item_id = self.slots_tree.insert('', 'end', values=values)
                if slot[3] == 'occupied':
                    self.slots_tree.item(item_id, tags=('occupied',))
            
            # Configure tags
            self.slots_tree.tag_configure('occupied', background='#ffebee')
            
        except Exception as e:
            app_logger.error(f"Error refreshing slots: {e}")
    
    def refresh_payments(self):
        """Refresh payments list"""
        try:
            # Clear existing items
            for item in self.payments_tree.get_children():
                self.payments_tree.delete(item)
            
            # Get payments data
            payments = self.controller.db.list_payments(limit=100)  # Last 100 payments
            
            for payment in payments:
                values = (
                    payment[0],  # ID
                    payment[1],  # Vehicle Number
                    f"${payment[2]:.2f}",  # Amount
                    payment[3],  # Paid At
                    f"{payment[4]:.2f}h",  # Duration
                    payment[5],  # Generated By
                    payment[7] if len(payment) > 7 else 'cash'  # Payment Method
                )
                
                self.payments_tree.insert('', 'end', values=values)
                
        except Exception as e:
            app_logger.error(f"Error refreshing payments: {e}")
    
    def refresh_system_info(self):
        """Refresh system information"""
        try:
            import platform
            import psutil
            import os
            
            info_text = f"""Application Version: 1.0.0
Python Version: {platform.python_version()}
Operating System: {platform.system()} {platform.release()}
CPU Usage: {psutil.cpu_percent()}%
Memory Usage: {psutil.virtual_memory().percent}%
Disk Usage: {psutil.disk_usage('/').percent}%

Database File: {self.controller.db.db_file}
Database Size: {os.path.getsize(self.controller.db.db_file) / 1024:.2f} KB
Configuration: {app_config.config_file}

Last System Restart: {datetime.datetime.fromtimestamp(psutil.boot_time()).strftime('%Y-%m-%d %H:%M:%S')}
Application Started: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
            
            self.system_info_text.delete('1.0', tk.END)
            self.system_info_text.insert('1.0', info_text)
            
        except Exception as e:
            app_logger.error(f"Error refreshing system info: {e}")
            self.system_info_text.delete('1.0', tk.END)
            self.system_info_text.insert('1.0', f"Error loading system info: {e}")
    
    # User management methods
    def add_user(self):
        """Add new user dialog"""
        try:
            dialog = UserDialog(self.controller.root, "Add User")
            if dialog.result:
                username, password, fullname, email, role = dialog.result
                self.controller.db.create_user(username, password, fullname, role, email)
                toast(self.controller.root, f'User {username} created successfully', bg=SUCCESS)
                self.refresh_users()
                app_logger.info(f"Admin added user: {username}")
                
        except Exception as e:
            app_logger.error(f"Error adding user: {e}")
            toast(self.controller.root, f'Error adding user: {e}', bg=ERROR)
    
    def edit_user(self):
        """Edit selected user"""
        selection = self.users_tree.selection()
        if not selection:
            toast(self.controller.root, 'Please select a user to edit', bg=ERROR)
            return
        
        try:
            values = self.users_tree.item(selection[0])['values']
            username = values[1]
            
            # For now, just allow password reset
            new_password = simpledialog.askstring("Reset Password", 
                                                 f"Enter new password for {username}:", show='*')
            if new_password:
                valid, error = Validators.validate_password(new_password)
                if valid:
                    self.controller.db.update_password(username, new_password)
                    toast(self.controller.root, f'Password updated for {username}', bg=SUCCESS)
                    app_logger.info(f"Admin reset password for user: {username}")
                else:
                    toast(self.controller.root, f'Invalid password: {error}', bg=ERROR)
                    
        except Exception as e:
            app_logger.error(f"Error editing user: {e}")
            toast(self.controller.root, f'Error editing user: {e}', bg=ERROR)
    
    def delete_user(self):
        """Delete selected user"""
        selection = self.users_tree.selection()
        if not selection:
            toast(self.controller.root, 'Please select a user to delete', bg=ERROR)
            return
        
        try:
            values = self.users_tree.item(selection[0])['values']
            username = values[1]
            
            if username == self.controller.current_user:
                toast(self.controller.root, 'Cannot delete your own account', bg=ERROR)
                return
            
            if messagebox.askyesno("Confirm Delete", f"Delete user '{username}'?\nThis will deactivate the account."):
                self.controller.db.delete_user(username)
                toast(self.controller.root, f'User {username} deleted', bg=SUCCESS)
                self.refresh_users()
                app_logger.info(f"Admin deleted user: {username}")
                
        except Exception as e:
            app_logger.error(f"Error deleting user: {e}")
            toast(self.controller.root, f'Error deleting user: {e}', bg=ERROR)
    
    # Slot management methods
    def add_slot(self):
        """Add new parking slot"""
        try:
            dialog = SlotDialog(self.controller.root, "Add Slot")
            if dialog.result:
                name, type_allowed, hourly_rate = dialog.result
                self.controller.db.create_slot(name, type_allowed, hourly_rate)
                toast(self.controller.root, f'Slot {name} created successfully', bg=SUCCESS)
                self.refresh_slots()
                app_logger.info(f"Admin added slot: {name}")
                
        except Exception as e:
            app_logger.error(f"Error adding slot: {e}")
            toast(self.controller.root, f'Error adding slot: {e}', bg=ERROR)
    
    def edit_slot(self):
        """Edit selected slot"""
        selection = self.slots_tree.selection()
        if not selection:
            toast(self.controller.root, 'Please select a slot to edit', bg=ERROR)
            return
        
        try:
            values = self.slots_tree.item(selection[0])['values']
            slot_id = values[0]
            current_name = values[1]
            current_type = values[2]
            current_rate = float(values[4].replace('$', ''))
            
            dialog = SlotDialog(self.controller.root, "Edit Slot", 
                              (current_name, current_type, current_rate))
            if dialog.result:
                name, type_allowed, hourly_rate = dialog.result
                self.controller.db.update_slot(slot_id, 
                                             name=name, 
                                             type_allowed=type_allowed, 
                                             hourly_rate=hourly_rate)
                toast(self.controller.root, f'Slot {name} updated successfully', bg=SUCCESS)
                self.refresh_slots()
                app_logger.info(f"Admin updated slot: {name}")
                
        except Exception as e:
            app_logger.error(f"Error editing slot: {e}")
            toast(self.controller.root, f'Error editing slot: {e}', bg=ERROR)
    
    def delete_slot(self):
        """Delete selected slot"""
        selection = self.slots_tree.selection()
        if not selection:
            toast(self.controller.root, 'Please select a slot to delete', bg=ERROR)
            return
        
        try:
            values = self.slots_tree.item(selection[0])['values']
            slot_id = values[0]
            slot_name = values[1]
            slot_status = values[3]
            
            if slot_status == 'occupied':
                toast(self.controller.root, 'Cannot delete occupied slot', bg=ERROR)
                return
            
            if messagebox.askyesno("Confirm Delete", f"Delete slot '{slot_name}'?"):
                self.controller.db.delete_slot(slot_id)
                toast(self.controller.root, f'Slot {slot_name} deleted', bg=SUCCESS)
                self.refresh_slots()
                app_logger.info(f"Admin deleted slot: {slot_name}")
                
        except Exception as e:
            app_logger.error(f"Error deleting slot: {e}")
            toast(self.controller.root, f'Error deleting slot: {e}', bg=ERROR)
    
    # Payment and report methods
    def show_payment_stats(self):
        """Show payment statistics window"""
        try:
            stats = self.controller.db.get_payment_stats()
            today_stats = self.controller.db.get_payment_stats(
                datetime.datetime.now().strftime('%Y-%m-%d'),
                datetime.datetime.now().strftime('%Y-%m-%d 23:59:59')
            )
            
            stats_text = f"""Payment Statistics
            
All Time:
• Total Transactions: {stats[0] or 0}
• Total Revenue: ${stats[1] or 0:.2f}
• Average Payment: ${stats[2] or 0:.2f}

Today:
• Transactions: {today_stats[0] or 0}
• Revenue: ${today_stats[1] or 0:.2f}
• Average: ${today_stats[2] or 0:.2f}"""
            
            messagebox.showinfo("Payment Statistics", stats_text)
            
        except Exception as e:
            app_logger.error(f"Error showing payment stats: {e}")
            toast(self.controller.root, f'Error loading stats: {e}', bg=ERROR)
    
    def export_payments(self):
        """Export payments to Excel"""
        try:
            from report_generator import ReportGenerator
            generator = ReportGenerator(self.controller.db)
            
            start_date = self.start_date_var.get()
            end_date = self.end_date_var.get()
            
            success, result = generator.generate_payment_report_excel(start_date, end_date)
            if success:
                toast(self.controller.root, f'Payments exported: {result}', bg=SUCCESS)
            else:
                toast(self.controller.root, f'Export failed: {result}', bg=ERROR)
                
        except Exception as e:
            app_logger.error(f"Error exporting payments: {e}")
            toast(self.controller.root, f'Export failed: {e}', bg=ERROR)
    
    # Report generation methods (simplified implementations)
    def generate_parking_report_pdf(self):
        """Generate parking report PDF"""
        self._generate_report('pdf', 'parking')
    
    def generate_daily_summary_pdf(self):
        """Generate daily summary PDF"""
        self._generate_report('pdf', 'daily')
    
    def generate_monthly_report_pdf(self):
        """Generate monthly report PDF"""
        self._generate_report('pdf', 'monthly')
    
    def generate_payment_report_excel(self):
        """Generate payment report Excel"""
        self._generate_report('excel', 'payment')
    
    def generate_user_report_excel(self):
        """Generate user report Excel"""
        self._generate_report('excel', 'user')
    
    def generate_slot_utilization_excel(self):
        """Generate slot utilization Excel"""
        self._generate_report('excel', 'slot')
    
    def _generate_report(self, format_type, report_type):
        """Helper method to generate reports"""
        try:
            from report_generator import ReportGenerator
            generator = ReportGenerator(self.controller.db)
            
            start_date = self.start_date_var.get()
            end_date = self.end_date_var.get()
            
            if format_type == 'pdf':
                success, result = generator.generate_parking_report_pdf(start_date, end_date)
            else:
                success, result = generator.generate_payment_report_excel(start_date, end_date)
            
            if success:
                toast(self.controller.root, f'{report_type.title()} report generated: {result}', bg=SUCCESS)
                app_logger.info(f"Admin generated {report_type} {format_type} report")
            else:
                toast(self.controller.root, f'Report generation failed: {result}', bg=ERROR)
                
        except Exception as e:
            app_logger.error(f"Error generating {report_type} {format_type} report: {e}")
            toast(self.controller.root, f'Report generation failed: {e}', bg=ERROR)
    
    # Settings methods
    def save_parking_rates(self):
        """Save parking rate settings"""
        try:
            car_rate = float(self.car_rate_var.get())
            motorcycle_rate = float(self.motorcycle_rate_var.get())
            min_hours = float(self.min_hours_var.get())
            
            # Validate rates
            valid, error = Validators.validate_parking_fee(car_rate)
            if not valid:
                toast(self.controller.root, f'Invalid car rate: {error}', bg=ERROR)
                return
            
            valid, error = Validators.validate_parking_fee(motorcycle_rate)
            if not valid:
                toast(self.controller.root, f'Invalid motorcycle rate: {error}', bg=ERROR)
                return
            
            # Update configuration
            app_config.set('parking_fees.car_hourly_rate', car_rate)
            app_config.set('parking_fees.motorcycle_hourly_rate', motorcycle_rate)
            app_config.set('parking_fees.minimum_charge_hours', min_hours)
            
            toast(self.controller.root, 'Parking rates saved successfully', bg=SUCCESS)
            app_logger.info("Admin updated parking rates")
            
        except ValueError:
            toast(self.controller.root, 'Please enter valid numeric values', bg=ERROR)
        except Exception as e:
            app_logger.error(f"Error saving parking rates: {e}")
            toast(self.controller.root, f'Error saving rates: {e}', bg=ERROR)
    
    def save_email_settings(self):
        """Save email settings"""
        try:
            # Validate email if provided
            email = self.sender_email_var.get().strip()
            if email:
                valid, error = Validators.validate_email(email)
                if not valid:
                    toast(self.controller.root, f'Invalid email: {error}', bg=ERROR)
                    return
            
            # Update configuration
            app_config.set('email.smtp_server', self.smtp_server_var.get())
            app_config.set('email.smtp_port', int(self.smtp_port_var.get()))
            app_config.set('email.sender_email', email)
            app_config.set('email.sender_password', self.sender_password_var.get())
            
            toast(self.controller.root, 'Email settings saved successfully', bg=SUCCESS)
            app_logger.info("Admin updated email settings")
            
        except ValueError:
            toast(self.controller.root, 'Please enter a valid port number', bg=ERROR)
        except Exception as e:
            app_logger.error(f"Error saving email settings: {e}")
            toast(self.controller.root, f'Error saving email settings: {e}', bg=ERROR)
    
    def test_email_connection(self):
        """Test email connection"""
        try:
            from email_sender import EmailSender
            email_sender = EmailSender()
            success, message = email_sender.test_connection()
            
            if success:
                toast(self.controller.root, 'Email connection successful', bg=SUCCESS)
            else:
                toast(self.controller.root, f'Email connection failed: {message}', bg=ERROR)
                
        except Exception as e:
            app_logger.error(f"Error testing email connection: {e}")
            toast(self.controller.root, f'Email test failed: {e}', bg=ERROR)
    
    def do_logout(self):
        """Admin logout"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout from admin panel?"):
            self.controller.logout_user()


# Dialog classes
class UserDialog:
    """Dialog for adding/editing users"""
    
    def __init__(self, parent, title, user_data=None):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x350")
        self.dialog.configure(bg=CARD)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.transient(parent)
        
        # Form fields
        tk.Label(self.dialog, text=title, font=('Segoe UI', 14, 'bold'), bg=CARD).pack(pady=20)
        
        form_frame = tk.Frame(self.dialog, bg=CARD)
        form_frame.pack(padx=40, pady=20, fill='both', expand=True)
        
        # Username
        tk.Label(form_frame, text='Username:', bg=CARD).grid(row=0, column=0, sticky='w', pady=5)
        self.username_var = tk.StringVar(value=user_data[0] if user_data else '')
        tk.Entry(form_frame, textvariable=self.username_var, width=30).grid(row=0, column=1, pady=5)
        
        # Password
        tk.Label(form_frame, text='Password:', bg=CARD).grid(row=1, column=0, sticky='w', pady=5)
        self.password_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.password_var, width=30, show='*').grid(row=1, column=1, pady=5)
        
        # Full Name
        tk.Label(form_frame, text='Full Name:', bg=CARD).grid(row=2, column=0, sticky='w', pady=5)
        self.fullname_var = tk.StringVar(value=user_data[2] if user_data and len(user_data) > 2 else '')
        tk.Entry(form_frame, textvariable=self.fullname_var, width=30).grid(row=2, column=1, pady=5)
        
        # Email
        tk.Label(form_frame, text='Email (Optional):', bg=CARD).grid(row=3, column=0, sticky='w', pady=5)
        self.email_var = tk.StringVar(value=user_data[4] if user_data and len(user_data) > 4 else '')
        tk.Entry(form_frame, textvariable=self.email_var, width=30).grid(row=3, column=1, pady=5)
        
        # Role
        tk.Label(form_frame, text='Role:', bg=CARD).grid(row=4, column=0, sticky='w', pady=5)
        self.role_var = tk.StringVar(value=user_data[3] if user_data and len(user_data) > 3 else 'user')
        role_combo = ttk.Combobox(form_frame, textvariable=self.role_var, values=['user', 'admin'], state='readonly')
        role_combo.grid(row=4, column=1, pady=5, sticky='w')
        
        # Buttons
        btn_frame = tk.Frame(self.dialog, bg=CARD)
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text='Save', bg=SUCCESS, fg='white', command=self.save).pack(side='left', padx=10)
        tk.Button(btn_frame, text='Cancel', bg=ERROR, fg='white', command=self.cancel).pack(side='left')
        
        # Wait for dialog
        self.dialog.wait_window()
    
    def save(self):
        username = self.username_var.get().strip()
        password = self.password_var.get()
        fullname = self.fullname_var.get().strip()
        email = self.email_var.get().strip() or None
        role = self.role_var.get()
        
        # Validation
        valid, error = Validators.validate_username(username)
        if not valid:
            messagebox.showerror("Invalid Input", error)
            return
        
        valid, error = Validators.validate_password(password)
        if not valid:
            messagebox.showerror("Invalid Input", error)
            return
        
        valid, error = Validators.validate_full_name(fullname)
        if not valid:
            messagebox.showerror("Invalid Input", error)
            return
        
        if email:
            valid, error = Validators.validate_email(email)
            if not valid:
                messagebox.showerror("Invalid Input", error)
                return
        
        self.result = (username, password, fullname, email, role)
        self.dialog.destroy()
    
    def cancel(self):
        self.dialog.destroy()


class SlotDialog:
    """Dialog for adding/editing slots"""
    
    def __init__(self, parent, title, slot_data=None):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("350x250")
        self.dialog.configure(bg=CARD)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.transient(parent)
        
        # Form fields
        tk.Label(self.dialog, text=title, font=('Segoe UI', 14, 'bold'), bg=CARD).pack(pady=20)
        
        form_frame = tk.Frame(self.dialog, bg=CARD)
        form_frame.pack(padx=40, pady=20, fill='both', expand=True)
        
        # Slot Name
        tk.Label(form_frame, text='Slot Name:', bg=CARD).grid(row=0, column=0, sticky='w', pady=5)
        self.name_var = tk.StringVar(value=slot_data[0] if slot_data else '')
        tk.Entry(form_frame, textvariable=self.name_var, width=20).grid(row=0, column=1, pady=5)
        
        # Type Allowed
        tk.Label(form_frame, text='Type Allowed:', bg=CARD).grid(row=1, column=0, sticky='w', pady=5)
        self.type_var = tk.StringVar(value=slot_data[1] if slot_data and len(slot_data) > 1 else 'Both')
        type_combo = ttk.Combobox(form_frame, textvariable=self.type_var, 
                                 values=['Car', 'Motorcycle', 'Both'], state='readonly')
        type_combo.grid(row=1, column=1, pady=5)
        
        # Hourly Rate
        tk.Label(form_frame, text='Hourly Rate ($):', bg=CARD).grid(row=2, column=0, sticky='w', pady=5)
        self.rate_var = tk.StringVar(value=str(slot_data[2]) if slot_data and len(slot_data) > 2 else '5.00')
        tk.Entry(form_frame, textvariable=self.rate_var, width=10).grid(row=2, column=1, pady=5, sticky='w')
        
        # Buttons
        btn_frame = tk.Frame(self.dialog, bg=CARD)
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text='Save', bg=SUCCESS, fg='white', command=self.save).pack(side='left', padx=10)
        tk.Button(btn_frame, text='Cancel', bg=ERROR, fg='white', command=self.cancel).pack(side='left')
        
        # Wait for dialog
        self.dialog.wait_window()
    
    def save(self):
        name = self.name_var.get().strip()
        type_allowed = self.type_var.get()
        
        try:
            hourly_rate = float(self.rate_var.get())
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid hourly rate")
            return
        
        # Validation
        valid, error = Validators.validate_slot_name(name)
        if not valid:
            messagebox.showerror("Invalid Input", error)
            return
        
        valid, error = Validators.validate_parking_fee(hourly_rate)
        if not valid:
            messagebox.showerror("Invalid Input", error)
            return
        
        self.result = (name, type_allowed, hourly_rate)
        self.dialog.destroy()
    
    def cancel(self):
        self.dialog.destroy()