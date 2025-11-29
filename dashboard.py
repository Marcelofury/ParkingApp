# dashboard.py
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import datetime
from utils.theme import *
from utils.toast import toast
from validators import Validators
from logger import app_logger


class DashboardView(tk.Frame):
    """Enhanced dashboard with search, filter, and management features"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG)
        self.controller = controller
        self.grid(row=0, column=0, sticky='nsew')
        self.search_var = tk.StringVar()
        self.filter_var = tk.StringVar()
        self.build()
        app_logger.info("Dashboard initialized")
    
    def build(self):
        """Build the dashboard interface"""
        # Configure grid weights
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Header frame
        self.create_header()
        
        # Main content frame
        self.create_main_content()
        
        # Status bar
        self.create_status_bar()
        
        # Setup auto-refresh
        self.last_refresh = None
    
    def create_header(self):
        """Create header with welcome message and actions"""
        header_frame = tk.Frame(self, bg=ACCENT, height=80)
        header_frame.grid(row=0, column=0, sticky='ew')
        header_frame.grid_propagate(False)
        header_frame.grid_columnconfigure(1, weight=1)
        
        # Welcome message
        self.welcome_label = tk.Label(
            header_frame, text='Welcome, User', font=('Segoe UI', 16, 'bold'),
            bg=ACCENT, fg='white', anchor='w'
        )
        self.welcome_label.grid(row=0, column=0, padx=20, pady=10, sticky='w')
        
        # Header buttons frame
        buttons_frame = tk.Frame(header_frame, bg=ACCENT)
        buttons_frame.grid(row=0, column=1, padx=20, pady=10, sticky='e')
        
        # Quick park button
        quick_park_btn = tk.Button(
            buttons_frame, text='🚗 Quick Park', bg=SUCCESS, fg='white',
            font=BODY_FONT, command=self.quick_park, cursor='hand2'
        )
        quick_park_btn.grid(row=0, column=0, padx=5)
        
        # Exit vehicle button
        exit_btn = tk.Button(
            buttons_frame, text='🚪 Exit Vehicle', bg='#ff6b6b', fg='white',
            font=BODY_FONT, command=self.exit_vehicle, cursor='hand2'
        )
        exit_btn.grid(row=0, column=1, padx=5)
        
        # Payments button
        payments_btn = tk.Button(
            buttons_frame, text='💳 Payments', bg='#4ecdc4', fg='white',
            font=BODY_FONT, command=lambda: self.controller.show_page('PaymentsPage'), cursor='hand2'
        )
        payments_btn.grid(row=0, column=2, padx=5)
        
        # Logout button
        logout_btn = tk.Button(
            buttons_frame, text='🔓 Logout', bg='#95a5a6', fg='white',
            font=BODY_FONT, command=self.do_logout, cursor='hand2'
        )
        logout_btn.grid(row=0, column=3, padx=5)
    
    def create_main_content(self):
        """Create main content area with stats and vehicle list"""
        main_frame = tk.Frame(self, bg=BG)
        main_frame.grid(row=1, column=0, sticky='nsew', padx=20, pady=10)
        main_frame.grid_rowconfigure(2, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Statistics cards
        self.create_stats_section(main_frame)
        
        # Search and filter section
        self.create_search_section(main_frame)
        
        # Vehicle records section
        self.create_records_section(main_frame)
    
    def create_stats_section(self, parent):
        """Create statistics cards section"""
        stats_frame = tk.Frame(parent, bg=BG)
        stats_frame.grid(row=0, column=0, sticky='ew', pady=(0, 20))
        
        # Configure grid for stats cards
        for i in range(5):
            stats_frame.grid_columnconfigure(i, weight=1)
        
        # Create stat cards
        self.stat_cards = {}
        
        # Total slots card
        self.stat_cards['total_slots'] = self.create_stat_card(
            stats_frame, '🏁 Total Slots', '0', ACCENT, 0, 0
        )
        
        # Free slots card
        self.stat_cards['free_slots'] = self.create_stat_card(
            stats_frame, '✅ Free Slots', '0', SUCCESS, 0, 1
        )
        
        # Occupied slots card
        self.stat_cards['occupied_slots'] = self.create_stat_card(
            stats_frame, '🔴 Occupied', '0', ERROR, 0, 2
        )
        
        # Current parked card
        self.stat_cards['parked_count'] = self.create_stat_card(
            stats_frame, '🚗 Parked Now', '0', '#ff9f43', 0, 3
        )
        
        # Today's revenue card
        self.stat_cards['today_revenue'] = self.create_stat_card(
            stats_frame, '💰 Today\'s Revenue', '$0.00', '#00b894', 0, 4
        )
    
    def create_stat_card(self, parent, title, value, color, row, col):
        """Create individual stat card"""
        card = tk.Frame(parent, bg=CARD, relief='raised', bd=1)
        card.grid(row=row, column=col, padx=10, pady=5, sticky='ew')
        
        # Title
        title_label = tk.Label(card, text=title, bg=CARD, font=('Segoe UI', 10), fg=TEXT)
        title_label.pack(pady=(10, 5))
        
        # Value
        value_label = tk.Label(card, text=value, bg=CARD, font=('Segoe UI', 18, 'bold'), fg=color)
        value_label.pack(pady=(0, 10))
        
        return {'title': title_label, 'value': value_label}
    
    def create_search_section(self, parent):
        """Create search and filter section"""
        search_frame = tk.Frame(parent, bg=BG)
        search_frame.grid(row=1, column=0, sticky='ew', pady=(0, 20))
        search_frame.grid_columnconfigure(1, weight=1)
        
        # Search label and entry
        tk.Label(search_frame, text='🔍 Search:', bg=BG, font=BODY_FONT).grid(row=0, column=0, padx=(0, 10))
        
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, font=BODY_FONT)
        search_entry.grid(row=0, column=1, sticky='ew', padx=(0, 20))
        search_entry.bind('<KeyRelease>', self.on_search_change)
        
        # Filter dropdown
        tk.Label(search_frame, text='📋 Filter:', bg=BG, font=BODY_FONT).grid(row=0, column=2, padx=(0, 10))
        
        filter_combo = ttk.Combobox(
            search_frame, textvariable=self.filter_var, font=BODY_FONT,
            values=['All Records', 'Currently Parked', 'Exited Vehicles', 'Cars Only', 'Motorcycles Only'],
            state='readonly'
        )
        filter_combo.set('All Records')
        filter_combo.grid(row=0, column=3, padx=(0, 20))
        filter_combo.bind('<<ComboboxSelected>>', self.on_filter_change)
        
        # Refresh button
        refresh_btn = tk.Button(
            search_frame, text='🔄 Refresh', bg=ACCENT, fg='white',
            font=BODY_FONT, command=self.refresh, cursor='hand2'
        )
        refresh_btn.grid(row=0, column=4)
    
    def create_records_section(self, parent):
        """Create vehicle records section with treeview"""
        records_frame = tk.Frame(parent, bg=BG)
        records_frame.grid(row=2, column=0, sticky='nsew')
        records_frame.grid_rowconfigure(1, weight=1)
        records_frame.grid_columnconfigure(0, weight=1)
        
        # Section title
        tk.Label(records_frame, text='🚗 Vehicle Records', bg=BG, font=('Segoe UI', 14, 'bold')).grid(
            row=0, column=0, sticky='w', pady=(0, 10)
        )
        
        # Treeview frame with scrollbars
        tree_frame = tk.Frame(records_frame, bg=BG)
        tree_frame.grid(row=1, column=0, sticky='nsew')
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Create treeview
        columns = ('ID', 'Vehicle Number', 'Type', 'User', 'Slot', 'Entry Time', 'Exit Time', 'Status')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # Configure columns
        column_widths = {'ID': 50, 'Vehicle Number': 120, 'Type': 100, 'User': 100, 
                        'Slot': 80, 'Entry Time': 150, 'Exit Time': 150, 'Status': 100}
        
        for col in columns:
            self.tree.heading(col, text=col, command=lambda c=col: self.sort_treeview(c))
            self.tree.column(col, width=column_widths.get(col, 100), anchor='center')
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid layout
        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        
        # Context menu
        self.create_context_menu()
        
        # Bind events
        self.tree.bind('<Double-1>', self.on_double_click)
        self.tree.bind('<Button-3>', self.show_context_menu)
        
        # Action buttons frame
        actions_frame = tk.Frame(records_frame, bg=BG)
        actions_frame.grid(row=2, column=0, sticky='ew', pady=(10, 0))
        
        # Action buttons
        tk.Button(
            actions_frame, text='📋 Generate Receipt', bg='#74b9ff', fg='white',
            font=BODY_FONT, command=self.generate_receipt_from_selection, cursor='hand2'
        ).pack(side='left', padx=(0, 10))
        
        tk.Button(
            actions_frame, text='📊 Export Report', bg='#a29bfe', fg='white',
            font=BODY_FONT, command=self.export_report, cursor='hand2'
        ).pack(side='left', padx=(0, 10))
        
        tk.Button(
            actions_frame, text='📧 Email Receipt', bg='#fd79a8', fg='white',
            font=BODY_FONT, command=self.email_receipt, cursor='hand2'
        ).pack(side='left')
    
    def create_context_menu(self):
        """Create right-click context menu"""
        self.context_menu = tk.Menu(self.tree, tearoff=0)
        self.context_menu.add_command(label="View Details", command=self.view_details)
        self.context_menu.add_command(label="Generate Receipt", command=self.generate_receipt_from_selection)
        self.context_menu.add_command(label="Email Receipt", command=self.email_receipt)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Exit Vehicle", command=self.exit_selected_vehicle)
    
    def create_status_bar(self):
        """Create status bar at bottom"""
        status_frame = tk.Frame(self, bg='#34495e', height=25)
        status_frame.grid(row=2, column=0, sticky='ew')
        status_frame.grid_propagate(False)
        status_frame.grid_columnconfigure(1, weight=1)
        
        # Status labels
        self.status_label = tk.Label(status_frame, text='Ready', bg='#34495e', fg='white', font=('Segoe UI', 9))
        self.status_label.grid(row=0, column=0, padx=10, sticky='w')
        
        self.time_label = tk.Label(status_frame, text='', bg='#34495e', fg='white', font=('Segoe UI', 9))
        self.time_label.grid(row=0, column=1, padx=10, sticky='e')
        
        # Update time
        self.update_time()
    
    def update_time(self):
        """Update status bar time"""
        current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.time_label.config(text=current_time)
        self.after(1000, self.update_time)
    
    def refresh(self):
        """Refresh dashboard data"""
        try:
            # Update welcome message
            user = self.controller.current_user or 'User'
            self.welcome_label.config(text=f'Welcome, {user}')
            
            # Update statistics
            stats = self.controller.db.get_dashboard_stats()
            
            self.stat_cards['total_slots']['value'].config(text=str(stats.get('total_slots', 0)))
            self.stat_cards['free_slots']['value'].config(text=str(stats.get('free_slots', 0)))
            self.stat_cards['occupied_slots']['value'].config(text=str(stats.get('occupied_slots', 0)))
            self.stat_cards['parked_count']['value'].config(text=str(stats.get('currently_parked', 0)))
            self.stat_cards['today_revenue']['value'].config(text=f"${stats.get('today_revenue', 0):.2f}")
            
            # Update vehicle records
            self.update_vehicle_records()
            
            # Update status
            self.status_label.config(text=f'Last updated: {datetime.datetime.now().strftime("%H:%M:%S")}')
            self.last_refresh = datetime.datetime.now()
            
            app_logger.info("Dashboard refreshed")
            
        except Exception as e:
            app_logger.error(f"Error refreshing dashboard: {e}")
            self.status_label.config(text=f'Refresh error: {e}')
    
    def update_vehicle_records(self):
        """Update vehicle records based on search and filter"""
        try:
            # Clear existing records
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Get search term and filter
            search_term = self.search_var.get().strip()
            filter_value = self.filter_var.get()
            
            # Get data based on filter and search
            if search_term:
                # Search mode
                if filter_value == 'Currently Parked':
                    status_filter = 'parked'
                elif filter_value == 'Exited Vehicles':
                    status_filter = 'exited'
                else:
                    status_filter = None
                
                records = self.controller.db.search_vehicles(search_term, status_filter)
            else:
                # Normal mode with filter
                records = self.controller.db.list_parked()
            
            # Apply additional filtering
            filtered_records = self.apply_filters(records, filter_value)
            
            # Insert records into treeview
            for record in filtered_records:
                # Determine status
                status = 'Parked' if record[6] is None else 'Exited'
                
                # Get slot name if available
                slot_display = record[7] if len(record) > 7 and record[7] else str(record[4])
                
                values = (
                    record[0],  # ID
                    record[1],  # Vehicle Number
                    record[2],  # Type
                    record[3],  # User
                    slot_display,  # Slot
                    record[5],  # Entry Time
                    record[6] if record[6] else 'Still Parked',  # Exit Time
                    status  # Status
                )
                
                # Insert with color coding
                item_id = self.tree.insert('', 'end', values=values)
                if status == 'Parked':
                    self.tree.item(item_id, tags=('parked',))
                
            # Configure tags for color coding
            self.tree.tag_configure('parked', background='#e8f5e8')
            
        except Exception as e:
            app_logger.error(f"Error updating vehicle records: {e}")
            toast(self.controller.root, f"Error updating records: {e}", bg=ERROR)
    
    def apply_filters(self, records, filter_value):
        """Apply additional filters to records"""
        if filter_value == 'Currently Parked':
            return [r for r in records if r[6] is None]  # No exit time
        elif filter_value == 'Exited Vehicles':
            return [r for r in records if r[6] is not None]  # Has exit time
        elif filter_value == 'Cars Only':
            return [r for r in records if r[2].lower() == 'car']
        elif filter_value == 'Motorcycles Only':
            return [r for r in records if r[2].lower() == 'motorcycle']
        else:
            return records
    
    def on_search_change(self, event=None):
        """Handle search input change"""
        self.update_vehicle_records()
    
    def on_filter_change(self, event=None):
        """Handle filter change"""
        self.update_vehicle_records()
    
    def sort_treeview(self, col):
        """Sort treeview by column"""
        try:
            data = [(self.tree.item(item)['values'], item) for item in self.tree.get_children()]
            
            # Get column index
            col_index = list(self.tree['columns']).index(col)
            
            # Sort data
            data.sort(key=lambda x: x[0][col_index])
            
            # Reorder items
            for index, (values, item) in enumerate(data):
                self.tree.move(item, '', index)
                
        except Exception as e:
            app_logger.error(f"Error sorting treeview: {e}")
    
    def quick_park(self):
        """Quick park vehicle with validation"""
        try:
            # Vehicle number dialog with validation
            while True:
                number = simpledialog.askstring('Vehicle Number', 'Enter vehicle number:')
                if not number:
                    return  # Cancelled
                
                valid, error = Validators.validate_vehicle_number(number)
                if valid:
                    break
                else:
                    messagebox.showerror("Invalid Input", error)
            
            # Vehicle type dialog with validation
            while True:
                vtype = simpledialog.askstring('Vehicle Type', 'Enter vehicle type (Car/Motorcycle):')
                if not vtype:
                    return  # Cancelled
                
                valid, error = Validators.validate_vehicle_type(vtype)
                if valid:
                    vtype = vtype.capitalize()  # Normalize case
                    break
                else:
                    messagebox.showerror("Invalid Input", error)
            
            # Check for available slot
            slot = self.controller.db.get_free_slot_for_type(vtype)
            if not slot:
                toast(self.controller.root, 'No free slots available for this vehicle type', bg=ERROR)
                return
            
            # Confirm parking
            if messagebox.askyesno("Confirm Parking", 
                                 f"Park {vtype} '{number}' in slot '{slot[1]}'?\nRate: ${slot[2]:.2f}/hour"):
                slot_id, slot_name, hourly_rate = slot
                entry_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                user = self.controller.current_user or 'unknown'
                
                self.controller.db.park_vehicle(number, vtype, user, slot_id, entry_time)
                toast(self.controller.root, f'Vehicle {number} parked in {slot_name}', bg=SUCCESS)
                self.refresh()
                
        except Exception as e:
            app_logger.error(f"Error in quick park: {e}")
            toast(self.controller.root, f"Parking failed: {e}", bg=ERROR)
    
    def exit_vehicle(self):
        """Exit vehicle with payment calculation"""
        try:
            # Get vehicle number
            number = simpledialog.askstring('Exit Vehicle', 'Enter vehicle number:')
            if not number:
                return
            
            # Validate vehicle number
            valid, error = Validators.validate_vehicle_number(number)
            if not valid:
                messagebox.showerror("Invalid Input", error)
                return
            
            # Get vehicle record
            record = self.controller.db.get_last_vehicle_record(number)
            if not record or record[6] is not None:  # Already exited
                toast(self.controller.root, 'Vehicle not found or already exited', bg=ERROR)
                return
            
            # Calculate parking fee
            entry_time = record[5]
            exit_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            vehicle_type = record[2]
            slot_id = record[4]
            
            fee, duration = self.controller.db.calculate_parking_fee(entry_time, exit_time, vehicle_type, slot_id)
            
            # Show payment confirmation
            message = f"""Vehicle: {number}
Entry: {entry_time}
Exit: {exit_time}
Duration: {duration:.2f} hours
Parking Fee: ${fee:.2f}

Confirm payment and exit?"""
            
            if messagebox.askyesno("Confirm Payment", message):
                # Process exit and payment
                self.controller.db.exit_vehicle(number, exit_time)
                self.controller.db.record_payment(
                    number, fee, duration, self.controller.current_user or 'system'
                )
                
                toast(self.controller.root, f'Vehicle {number} exited. Fee: ${fee:.2f}', bg=SUCCESS)
                self.refresh()
                
        except Exception as e:
            app_logger.error(f"Error exiting vehicle: {e}")
            toast(self.controller.root, f"Exit failed: {e}", bg=ERROR)
    
    def exit_selected_vehicle(self):
        """Exit vehicle selected in treeview"""
        try:
            selection = self.tree.selection()
            if not selection:
                toast(self.controller.root, 'Please select a vehicle record', bg=ERROR)
                return
            
            values = self.tree.item(selection[0])['values']
            vehicle_number = values[1]
            
            # Check if already exited
            if values[7] == 'Exited':
                toast(self.controller.root, 'Vehicle already exited', bg=ERROR)
                return
            
            # Simulate exit vehicle with the selected number
            # Set the vehicle number and call exit_vehicle logic
            record = self.controller.db.get_last_vehicle_record(vehicle_number)
            if not record:
                toast(self.controller.root, 'Vehicle record not found', bg=ERROR)
                return
            
            # Calculate and process exit
            entry_time = record[5]
            exit_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            vehicle_type = record[2]
            slot_id = record[4]
            
            fee, duration = self.controller.db.calculate_parking_fee(entry_time, exit_time, vehicle_type, slot_id)
            
            message = f"""Vehicle: {vehicle_number}
Entry: {entry_time}
Exit: {exit_time}
Duration: {duration:.2f} hours
Parking Fee: ${fee:.2f}

Confirm payment and exit?"""
            
            if messagebox.askyesno("Confirm Payment", message):
                self.controller.db.exit_vehicle(vehicle_number, exit_time)
                self.controller.db.record_payment(
                    vehicle_number, fee, duration, self.controller.current_user or 'system'
                )
                
                toast(self.controller.root, f'Vehicle {vehicle_number} exited. Fee: ${fee:.2f}', bg=SUCCESS)
                self.refresh()
                
        except Exception as e:
            app_logger.error(f"Error exiting selected vehicle: {e}")
            toast(self.controller.root, f"Exit failed: {e}", bg=ERROR)
    
    def generate_receipt_from_selection(self):
        """Generate receipt for selected vehicle"""
        try:
            selection = self.tree.selection()
            if not selection:
                toast(self.controller.root, 'Please select a vehicle record', bg=ERROR)
                return
            
            values = self.tree.item(selection[0])['values']
            vehicle_number = values[1]
            
            # Navigate to payments page to generate receipt
            self.controller.show_page('PaymentsPage')
            if hasattr(self.controller.pages['PaymentsPage'], 'generate_receipt_for'):
                self.controller.pages['PaymentsPage'].generate_receipt_for(vehicle_number)
            
        except Exception as e:
            app_logger.error(f"Error generating receipt: {e}")
            toast(self.controller.root, f"Receipt generation failed: {e}", bg=ERROR)
    
    def export_report(self):
        """Export parking report"""
        try:
            from report_generator import ReportGenerator
            
            generator = ReportGenerator(self.controller.db)
            
            # Ask user for format preference
            format_choice = messagebox.askyesnocancel("Export Format", 
                                                     "Choose export format:\nYes = PDF\nNo = Excel\nCancel = Cancel")
            
            if format_choice is None:  # Cancelled
                return
            elif format_choice:  # PDF
                success, result = generator.generate_parking_report_pdf()
            else:  # Excel
                success, result = generator.generate_payment_report_excel()
            
            if success:
                toast(self.controller.root, f'Report exported: {result}', bg=SUCCESS)
                # Ask to open file
                if messagebox.askyesno("Open Report", "Report generated successfully. Open file?"):
                    import subprocess
                    import sys
                    if sys.platform.startswith('linux'):
                        subprocess.call(['xdg-open', result])
                    elif sys.platform.startswith('win'):
                        subprocess.call(['start', result], shell=True)
                    elif sys.platform.startswith('darwin'):
                        subprocess.call(['open', result])
            else:
                toast(self.controller.root, f'Export failed: {result}', bg=ERROR)
                
        except Exception as e:
            app_logger.error(f"Error exporting report: {e}")
            toast(self.controller.root, f"Export failed: {e}", bg=ERROR)
    
    def email_receipt(self):
        """Email receipt for selected vehicle"""
        try:
            selection = self.tree.selection()
            if not selection:
                toast(self.controller.root, 'Please select a vehicle record', bg=ERROR)
                return
            
            values = self.tree.item(selection[0])['values']
            vehicle_number = values[1]
            
            # Get email address
            email = simpledialog.askstring("Email Receipt", "Enter email address:")
            if not email:
                return
            
            # Validate email
            valid, error = Validators.validate_email(email)
            if not valid:
                messagebox.showerror("Invalid Email", error)
                return
            
            # Get vehicle record for receipt details
            record = self.controller.db.get_last_vehicle_record(vehicle_number)
            if not record:
                toast(self.controller.root, 'Vehicle record not found', bg=ERROR)
                return
            
            # Calculate fee if not exited yet
            if record[6]:  # Has exit time
                # Get payment record
                payments = self.controller.db.list_payments()
                payment_record = next((p for p in payments if p[1] == vehicle_number), None)
                if payment_record:
                    amount = payment_record[2]
                    duration = payment_record[4]
                else:
                    amount = 0.0
                    duration = 0.0
            else:
                # Calculate current fee
                entry_time = record[5]
                current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                fee, duration = self.controller.db.calculate_parking_fee(
                    entry_time, current_time, record[2], record[4]
                )
                amount = fee
            
            # Send email
            from email_sender import EmailSender
            email_sender = EmailSender()
            success, message = email_sender.send_receipt(email, vehicle_number, amount, duration)
            
            if success:
                toast(self.controller.root, f'Receipt sent to {email}', bg=SUCCESS)
            else:
                toast(self.controller.root, f'Email failed: {message}', bg=ERROR)
                
        except Exception as e:
            app_logger.error(f"Error emailing receipt: {e}")
            toast(self.controller.root, f"Email failed: {e}", bg=ERROR)
    
    def view_details(self):
        """View detailed information for selected vehicle"""
        try:
            selection = self.tree.selection()
            if not selection:
                toast(self.controller.root, 'Please select a vehicle record', bg=ERROR)
                return
            
            values = self.tree.item(selection[0])['values']
            vehicle_number = values[1]
            
            # Get complete vehicle record
            record = self.controller.db.get_last_vehicle_record(vehicle_number)
            if not record:
                toast(self.controller.root, 'Vehicle record not found', bg=ERROR)
                return
            
            # Create details dialog
            details_window = tk.Toplevel(self.controller.root)
            details_window.title(f"Vehicle Details - {vehicle_number}")
            details_window.geometry("400x300")
            details_window.configure(bg=CARD)
            details_window.grab_set()
            
            # Details content
            details_text = f"""Vehicle Number: {record[1]}
Vehicle Type: {record[2]}
Parked By: {record[3]}
Slot ID: {record[4]}
Entry Time: {record[5]}
Exit Time: {record[6] if record[6] else 'Still Parked'}
Status: {'Exited' if record[6] else 'Currently Parked'}"""
            
            # If currently parked, show current duration and fee
            if not record[6]:
                entry_time = record[5]
                current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                fee, duration = self.controller.db.calculate_parking_fee(
                    entry_time, current_time, record[2], record[4]
                )
                details_text += f"\n\nCurrent Duration: {duration:.2f} hours"
                details_text += f"\nCurrent Fee: ${fee:.2f}"
            
            tk.Label(
                details_window, text=details_text, bg=CARD, font=BODY_FONT,
                justify='left', anchor='nw'
            ).pack(padx=20, pady=20, fill='both', expand=True)
            
            # Close button
            tk.Button(
                details_window, text='Close', bg=ACCENT, fg='white',
                font=BODY_FONT, command=details_window.destroy
            ).pack(pady=10)
            
        except Exception as e:
            app_logger.error(f"Error viewing details: {e}")
            toast(self.controller.root, f"View details failed: {e}", bg=ERROR)
    
    def show_context_menu(self, event):
        """Show context menu on right-click"""
        try:
            # Select item under cursor
            item = self.tree.identify_row(event.y)
            if item:
                self.tree.selection_set(item)
                self.context_menu.post(event.x_root, event.y_root)
        except Exception as e:
            app_logger.error(f"Error showing context menu: {e}")
    
    def on_double_click(self, event):
        """Handle double-click on treeview item"""
        self.view_details()
    
    def do_logout(self):
        """Logout with confirmation"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.controller.logout_user()
    
    def handle_escape(self):
        """Handle escape key press"""
        # Clear search and filters
        self.search_var.set('')
        self.filter_var.set('All Records')
        self.update_vehicle_records()