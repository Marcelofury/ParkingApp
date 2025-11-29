# payments.py
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import datetime
import os
from utils.theme import *
from utils.toast import toast
from logger import app_logger
from validators import Validators


class PaymentsPage(tk.Frame):
    """Enhanced payments and receipts management page"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG)
        self.controller = controller
        self.grid(row=0, column=0, sticky='nsew')
        self.search_var = tk.StringVar()
        self.filter_var = tk.StringVar()
        self.build()
        app_logger.info("Payments page initialized")
    
    def build(self):
        """Build the payments interface"""
        # Configure grid weights
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Header
        self.create_header()
        
        # Controls section
        self.create_controls()
        
        # Main content
        self.create_main_content()
        
        # Status bar
        self.create_status_bar()
    
    def create_header(self):
        """Create payments header"""
        header_frame = tk.Frame(self, bg='#00b894', height=80)
        header_frame.grid(row=0, column=0, sticky='ew')
        header_frame.grid_propagate(False)
        header_frame.grid_columnconfigure(1, weight=1)
        
        # Title
        title_label = tk.Label(
            header_frame, text='💳 Payments & Receipts', font=('Segoe UI', 18, 'bold'),
            bg='#00b894', fg='white'
        )
        title_label.grid(row=0, column=0, padx=20, pady=20, sticky='w')
        
        # Navigation buttons
        nav_frame = tk.Frame(header_frame, bg='#00b894')
        nav_frame.grid(row=0, column=1, padx=20, pady=20, sticky='e')
        
        tk.Button(
            nav_frame, text='🏠 Dashboard', bg='#74b9ff', fg='white',
            font=BODY_FONT, command=lambda: self.controller.show_page('DashboardPage')
        ).pack(side='left', padx=5)
        
        if self.controller.current_user_role == 'admin':
            tk.Button(
                nav_frame, text='⚙️ Admin', bg='#e17055', fg='white',
                font=BODY_FONT, command=lambda: self.controller.show_page('AdminPage')
            ).pack(side='left', padx=5)
        
        tk.Button(
            nav_frame, text='🔓 Logout', bg='#95a5a6', fg='white',
            font=BODY_FONT, command=self.do_logout
        ).pack(side='left', padx=5)
    
    def create_controls(self):
        """Create payment controls section"""
        controls_frame = tk.Frame(self, bg=BG, height=60)
        controls_frame.grid(row=1, column=0, sticky='ew', padx=20, pady=10)
        controls_frame.grid_propagate(False)
        
        # Left side - Payment actions
        left_frame = tk.Frame(controls_frame, bg=BG)
        left_frame.pack(side='left')
        
        tk.Button(
            left_frame, text='💰 Process Payment', bg=SUCCESS, fg='white',
            font=BODY_FONT, command=self.process_payment_dialog
        ).pack(side='left', padx=(0, 10))
        
        tk.Button(
            left_frame, text='📋 Generate Receipt', bg='#74b9ff', fg='white',
            font=BODY_FONT, command=self.generate_receipt_dialog
        ).pack(side='left', padx=(0, 10))
        
        tk.Button(
            left_frame, text='📧 Email Receipt', bg='#fd79a8', fg='white',
            font=BODY_FONT, command=self.email_receipt_dialog
        ).pack(side='left', padx=(0, 10))
        
        # Search and filter
        middle_frame = tk.Frame(controls_frame, bg=BG)
        middle_frame.pack(side='left', padx=(50, 0))
        
        tk.Label(middle_frame, text='🔍 Search:', bg=BG, font=BODY_FONT).pack(side='left')
        search_entry = tk.Entry(middle_frame, textvariable=self.search_var, width=20, font=BODY_FONT)
        search_entry.pack(side='left', padx=5)
        search_entry.bind('<KeyRelease>', self.on_search_change)
        
        tk.Label(middle_frame, text='📊 Filter:', bg=BG, font=BODY_FONT).pack(side='left', padx=(20, 0))
        filter_combo = ttk.Combobox(
            middle_frame, textvariable=self.filter_var, width=15,
            values=['All Payments', 'Today', 'This Week', 'This Month', 'Cash Only', 'Card Only'],
            state='readonly'
        )
        filter_combo.set('All Payments')
        filter_combo.pack(side='left', padx=5)
        filter_combo.bind('<<ComboboxSelected>>', self.on_filter_change)
        
        # Right side - Refresh
        right_frame = tk.Frame(controls_frame, bg=BG)
        right_frame.pack(side='right')
        
        tk.Button(
            right_frame, text='🔄 Refresh', bg=ACCENT, fg='white',
            font=BODY_FONT, command=self.refresh
        ).pack(side='right')
    
    def create_main_content(self):
        """Create main content with payments list and summary"""
        main_frame = tk.Frame(self, bg=BG)
        main_frame.grid(row=2, column=0, sticky='nsew', padx=20, pady=(0, 10))
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_columnconfigure(0, weight=3)
        main_frame.grid_columnconfigure(1, weight=1)
        
        # Summary panel
        self.create_summary_panel(main_frame)
        
        # Payments list
        self.create_payments_list(main_frame)
    
    def create_summary_panel(self, parent):
        """Create payment summary panel"""
        summary_frame = tk.LabelFrame(parent, text="Payment Summary", bg=CARD, 
                                    font=('Segoe UI', 12, 'bold'))
        summary_frame.grid(row=0, column=1, rowspan=2, sticky='nsew', padx=(20, 0))
        
        # Summary stats
        stats_frame = tk.Frame(summary_frame, bg=CARD)
        stats_frame.pack(fill='x', padx=20, pady=20)
        
        # Today's stats
        today_frame = tk.LabelFrame(stats_frame, text="Today", bg=CARD, font=('Segoe UI', 10, 'bold'))
        today_frame.pack(fill='x', pady=(0, 20))
        
        self.today_transactions_label = tk.Label(today_frame, text='Transactions: 0', bg=CARD, font=BODY_FONT)
        self.today_transactions_label.pack(anchor='w', padx=10, pady=2)
        
        self.today_revenue_label = tk.Label(today_frame, text='Revenue: $0.00', bg=CARD, font=BODY_FONT, fg=SUCCESS)
        self.today_revenue_label.pack(anchor='w', padx=10, pady=2)
        
        self.today_avg_label = tk.Label(today_frame, text='Average: $0.00', bg=CARD, font=BODY_FONT)
        self.today_avg_label.pack(anchor='w', padx=10, pady=2)
        
        # All time stats
        total_frame = tk.LabelFrame(stats_frame, text="All Time", bg=CARD, font=('Segoe UI', 10, 'bold'))
        total_frame.pack(fill='x', pady=(0, 20))
        
        self.total_transactions_label = tk.Label(total_frame, text='Transactions: 0', bg=CARD, font=BODY_FONT)
        self.total_transactions_label.pack(anchor='w', padx=10, pady=2)
        
        self.total_revenue_label = tk.Label(total_frame, text='Revenue: $0.00', bg=CARD, font=BODY_FONT, fg=SUCCESS)
        self.total_revenue_label.pack(anchor='w', padx=10, pady=2)
        
        self.total_avg_label = tk.Label(total_frame, text='Average: $0.00', bg=CARD, font=BODY_FONT)
        self.total_avg_label.pack(anchor='w', padx=10, pady=2)
        
        # Quick actions
        actions_frame = tk.LabelFrame(stats_frame, text="Quick Actions", bg=CARD, font=('Segoe UI', 10, 'bold'))
        actions_frame.pack(fill='x')
        
        tk.Button(
            actions_frame, text='📊 Export Report', bg='#a29bfe', fg='white',
            font=('Segoe UI', 9), command=self.export_payments_report, width=18
        ).pack(pady=5)
        
        tk.Button(
            actions_frame, text='📈 Payment Stats', bg='#fdcb6e', fg='white',
            font=('Segoe UI', 9), command=self.show_payment_stats, width=18
        ).pack(pady=2)
        
        tk.Button(
            actions_frame, text='🔍 Search Vehicle', bg='#6c5ce7', fg='white',
            font=('Segoe UI', 9), command=self.search_vehicle_payments, width=18
        ).pack(pady=2)
        
        tk.Button(
            actions_frame, text='⚙️ Settings', bg='#636e72', fg='white',
            font=('Segoe UI', 9), command=self.show_payment_settings, width=18
        ).pack(pady=2)
    
    def create_payments_list(self, parent):
        """Create payments list with treeview"""
        list_frame = tk.Frame(parent, bg=BG)
        list_frame.grid(row=0, column=0, rowspan=2, sticky='nsew')
        list_frame.grid_rowconfigure(1, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)
        
        # List header
        tk.Label(list_frame, text='💳 Payment Transactions', bg=BG, 
                font=('Segoe UI', 14, 'bold')).grid(row=0, column=0, sticky='w', pady=(0, 10))
        
        # Treeview frame
        tree_frame = tk.Frame(list_frame, bg=BG)
        tree_frame.grid(row=1, column=0, sticky='nsew')
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Create treeview
        columns = ('ID', 'Vehicle Number', 'Amount', 'Date & Time', 'Duration', 'By', 'Method', 'Receipt')
        self.payments_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)
        
        # Configure columns
        column_widths = {
            'ID': 50, 'Vehicle Number': 120, 'Amount': 100, 'Date & Time': 150,
            'Duration': 80, 'By': 100, 'Method': 80, 'Receipt': 100
        }
        
        for col in columns:
            self.payments_tree.heading(col, text=col, command=lambda c=col: self.sort_payments(c))
            self.payments_tree.column(col, width=column_widths.get(col, 100), anchor='center')
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.payments_tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient='horizontal', command=self.payments_tree.xview)
        self.payments_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid layout
        self.payments_tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        
        # Context menu
        self.create_payments_context_menu()
        
        # Bind events
        self.payments_tree.bind('<Double-1>', self.on_payment_double_click)
        self.payments_tree.bind('<Button-3>', self.show_payments_context_menu)
    
    def create_payments_context_menu(self):
        """Create context menu for payments"""
        self.payments_context_menu = tk.Menu(self.payments_tree, tearoff=0)
        self.payments_context_menu.add_command(label="View Details", command=self.view_payment_details)
        self.payments_context_menu.add_command(label="Generate Receipt", command=self.generate_receipt_from_selection)
        self.payments_context_menu.add_command(label="Email Receipt", command=self.email_receipt_from_selection)
        self.payments_context_menu.add_separator()
        self.payments_context_menu.add_command(label="Refund Payment", command=self.refund_payment)
    
    def create_status_bar(self):
        """Create status bar"""
        status_frame = tk.Frame(self, bg='#2c3e50', height=25)
        status_frame.grid(row=3, column=0, sticky='ew')
        status_frame.grid_propagate(False)
        status_frame.grid_columnconfigure(1, weight=1)
        
        self.status_label = tk.Label(status_frame, text='Ready', bg='#2c3e50', fg='white', font=('Segoe UI', 9))
        self.status_label.grid(row=0, column=0, padx=10, sticky='w')
        
        self.count_label = tk.Label(status_frame, text='', bg='#2c3e50', fg='white', font=('Segoe UI', 9))
        self.count_label.grid(row=0, column=1, padx=10, sticky='e')
    
    def refresh(self):
        """Refresh payments data"""
        try:
            # Update summary statistics
            self.update_summary_stats()
            
            # Update payments list
            self.update_payments_list()
            
            # Update status
            self.status_label.config(text=f'Refreshed at {datetime.datetime.now().strftime("%H:%M:%S")}')
            app_logger.info("Payments page refreshed")
            
        except Exception as e:
            app_logger.error(f"Error refreshing payments: {e}")
            self.status_label.config(text=f'Refresh error: {e}')
    
    def update_summary_stats(self):
        """Update payment summary statistics"""
        try:
            # Today's stats
            today = datetime.datetime.now().strftime('%Y-%m-%d')
            today_stats = self.controller.db.get_payment_stats(today, today + ' 23:59:59')
            
            self.today_transactions_label.config(text=f'Transactions: {today_stats[0] or 0}')
            self.today_revenue_label.config(text=f'Revenue: ${today_stats[1] or 0:.2f}')
            self.today_avg_label.config(text=f'Average: ${today_stats[2] or 0:.2f}')
            
            # All time stats
            all_stats = self.controller.db.get_payment_stats()
            
            self.total_transactions_label.config(text=f'Transactions: {all_stats[0] or 0}')
            self.total_revenue_label.config(text=f'Revenue: ${all_stats[1] or 0:.2f}')
            self.total_avg_label.config(text=f'Average: ${all_stats[2] or 0:.2f}')
            
        except Exception as e:
            app_logger.error(f"Error updating summary stats: {e}")
    
    def update_payments_list(self):
        """Update payments list based on search and filter"""
        try:
            # Clear existing items
            for item in self.payments_tree.get_children():
                self.payments_tree.delete(item)
            
            # Get payments data
            payments = self.controller.db.list_payments()
            
            # Apply search filter
            search_term = self.search_var.get().strip().lower()
            if search_term:
                payments = [p for p in payments if 
                          search_term in str(p[1]).lower() or  # Vehicle number
                          search_term in str(p[5]).lower() or  # Generated by
                          search_term in str(p[7] if len(p) > 7 else 'cash').lower()]  # Payment method
            
            # Apply time filter
            filter_value = self.filter_var.get()
            payments = self.apply_time_filter(payments, filter_value)
            
            # Insert payments into treeview
            for payment in payments:
                # Format values
                payment_id = payment[0]
                vehicle_number = payment[1]
                amount = f"${payment[2]:.2f}"
                date_time = payment[3]
                duration = f"{payment[4]:.2f}h"
                generated_by = payment[5]
                payment_method = payment[7] if len(payment) > 7 else 'cash'
                receipt_status = "Yes" if payment[6] and os.path.exists(payment[6]) else "No"
                
                values = (payment_id, vehicle_number, amount, date_time, duration, 
                         generated_by, payment_method, receipt_status)
                
                item_id = self.payments_tree.insert('', 'end', values=values)
                
                # Color coding based on payment method
                if payment_method.lower() == 'cash':
                    self.payments_tree.item(item_id, tags=('cash',))
                elif payment_method.lower() == 'card':
                    self.payments_tree.item(item_id, tags=('card',))
            
            # Configure tags
            self.payments_tree.tag_configure('cash', background='#e8f5e8')
            self.payments_tree.tag_configure('card', background='#e3f2fd')
            
            # Update count
            self.count_label.config(text=f'Showing {len(payments)} payments')
            
        except Exception as e:
            app_logger.error(f"Error updating payments list: {e}")
            toast(self.controller.root, f"Error updating payments: {e}", bg=ERROR)
    
    def apply_time_filter(self, payments, filter_value):
        """Apply time-based filter to payments"""
        if filter_value == 'Today':
            today = datetime.datetime.now().strftime('%Y-%m-%d')
            return [p for p in payments if p[3].startswith(today)]
        elif filter_value == 'This Week':
            week_ago = (datetime.datetime.now() - datetime.timedelta(days=7)).strftime('%Y-%m-%d')
            return [p for p in payments if p[3] >= week_ago]
        elif filter_value == 'This Month':
            month_start = datetime.datetime.now().replace(day=1).strftime('%Y-%m-%d')
            return [p for p in payments if p[3] >= month_start]
        elif filter_value == 'Cash Only':
            return [p for p in payments if (len(p) > 7 and p[7].lower() == 'cash') or len(p) <= 7]
        elif filter_value == 'Card Only':
            return [p for p in payments if len(p) > 7 and p[7].lower() == 'card']
        else:
            return payments
    
    def on_search_change(self, event=None):
        """Handle search input change"""
        self.update_payments_list()
    
    def on_filter_change(self, event=None):
        """Handle filter change"""
        self.update_payments_list()
    
    def sort_payments(self, col):
        """Sort payments by column"""
        try:
            data = [(self.payments_tree.item(item)['values'], item) 
                   for item in self.payments_tree.get_children()]
            
            col_index = list(self.payments_tree['columns']).index(col)
            
            # Sort data (handle numeric columns)
            if col in ['ID', 'Amount']:
                data.sort(key=lambda x: float(str(x[0][col_index]).replace('$', '')))
            else:
                data.sort(key=lambda x: str(x[0][col_index]))
            
            # Reorder items
            for index, (values, item) in enumerate(data):
                self.payments_tree.move(item, '', index)
                
        except Exception as e:
            app_logger.error(f"Error sorting payments: {e}")
    
    def process_payment_dialog(self):
        """Show process payment dialog"""
        try:
            dialog = PaymentDialog(self.controller.root)
            if dialog.result:
                vehicle_number, amount, duration, payment_method = dialog.result
                
                # Record payment
                self.controller.db.record_payment(
                    vehicle_number, amount, duration, 
                    self.controller.current_user or 'system',
                    payment_method=payment_method
                )
                
                toast(self.controller.root, f'Payment of ${amount:.2f} recorded for {vehicle_number}', bg=SUCCESS)
                self.refresh()
                app_logger.info(f"Payment processed: {vehicle_number} - ${amount:.2f}")
                
        except Exception as e:
            app_logger.error(f"Error processing payment: {e}")
            toast(self.controller.root, f'Payment processing failed: {e}', bg=ERROR)
    
    def generate_receipt_dialog(self):
        """Show generate receipt dialog"""
        try:
            vehicle_number = simpledialog.askstring("Generate Receipt", "Enter vehicle number:")
            if not vehicle_number:
                return
            
            valid, error = Validators.validate_vehicle_number(vehicle_number)
            if not valid:
                toast(self.controller.root, f'Invalid vehicle number: {error}', bg=ERROR)
                return
            
            self.generate_receipt_for(vehicle_number)
            
        except Exception as e:
            app_logger.error(f"Error in receipt dialog: {e}")
            toast(self.controller.root, f'Receipt dialog failed: {e}', bg=ERROR)
    
    def generate_receipt_for(self, vehicle_number):
        """Generate receipt for specific vehicle"""
        try:
            # Get vehicle record
            vehicle_record = self.controller.db.get_last_vehicle_record(vehicle_number)
            if not vehicle_record:
                toast(self.controller.root, 'Vehicle record not found', bg=ERROR)
                return
            
            # Calculate or get payment amount
            if vehicle_record[6]:  # Has exit time
                # Get payment record
                payments = self.controller.db.list_payments()
                payment_record = next((p for p in payments if p[1] == vehicle_number), None)
                if payment_record:
                    amount = payment_record[2]
                    duration = payment_record[4]
                    entry_time = vehicle_record[5]
                    exit_time = vehicle_record[6]
                else:
                    toast(self.controller.root, 'Payment record not found', bg=ERROR)
                    return
            else:
                # Calculate current fee for parked vehicle
                entry_time = vehicle_record[5]
                current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                fee, duration = self.controller.db.calculate_parking_fee(
                    entry_time, current_time, vehicle_record[2], vehicle_record[4]
                )
                amount = fee
                exit_time = current_time
            
            # Get slot name
            slots = self.controller.db.list_slots()
            slot_record = next((s for s in slots if s[0] == vehicle_record[4]), None)
            slot_name = slot_record[1] if slot_record else f"Slot {vehicle_record[4]}"
            
            # Generate PDF receipt
            from report_generator import ReportGenerator
            generator = ReportGenerator(self.controller.db)
            
            success, receipt_path = generator.generate_receipt_pdf(
                vehicle_number, amount, duration, entry_time, exit_time, slot_name
            )
            
            if success:
                toast(self.controller.root, f'Receipt generated: {receipt_path}', bg=SUCCESS)
                
                # Ask to open receipt
                if messagebox.askyesno("Open Receipt", "Receipt generated successfully. Open file?"):
                    self.open_file(receipt_path)
                
                app_logger.info(f"Receipt generated for {vehicle_number}")
            else:
                toast(self.controller.root, f'Receipt generation failed: {receipt_path}', bg=ERROR)
                
        except Exception as e:
            app_logger.error(f"Error generating receipt: {e}")
            toast(self.controller.root, f'Receipt generation failed: {e}', bg=ERROR)
    
    def email_receipt_dialog(self):
        """Show email receipt dialog"""
        try:
            # Get vehicle number
            vehicle_number = simpledialog.askstring("Email Receipt", "Enter vehicle number:")
            if not vehicle_number:
                return
            
            valid, error = Validators.validate_vehicle_number(vehicle_number)
            if not valid:
                toast(self.controller.root, f'Invalid vehicle number: {error}', bg=ERROR)
                return
            
            # Get email address
            email = simpledialog.askstring("Email Receipt", "Enter email address:")
            if not email:
                return
            
            valid, error = Validators.validate_email(email)
            if not valid:
                toast(self.controller.root, f'Invalid email: {error}', bg=ERROR)
                return
            
            # Send email receipt
            self.email_receipt_to(vehicle_number, email)
            
        except Exception as e:
            app_logger.error(f"Error in email receipt dialog: {e}")
            toast(self.controller.root, f'Email dialog failed: {e}', bg=ERROR)
    
    def email_receipt_to(self, vehicle_number, email):
        """Email receipt to specified address"""
        try:
            # Get vehicle record
            vehicle_record = self.controller.db.get_last_vehicle_record(vehicle_number)
            if not vehicle_record:
                toast(self.controller.root, 'Vehicle record not found', bg=ERROR)
                return
            
            # Calculate fee and duration
            if vehicle_record[6]:  # Has exit time
                payments = self.controller.db.list_payments()
                payment_record = next((p for p in payments if p[1] == vehicle_number), None)
                if payment_record:
                    amount = payment_record[2]
                    duration = payment_record[4]
                else:
                    toast(self.controller.root, 'Payment record not found', bg=ERROR)
                    return
            else:
                # Current fee calculation
                entry_time = vehicle_record[5]
                current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                fee, duration = self.controller.db.calculate_parking_fee(
                    entry_time, current_time, vehicle_record[2], vehicle_record[4]
                )
                amount = fee
            
            # Send email
            from email_sender import EmailSender
            email_sender = EmailSender()
            success, message = email_sender.send_receipt(email, vehicle_number, amount, duration)
            
            if success:
                toast(self.controller.root, f'Receipt emailed to {email}', bg=SUCCESS)
                app_logger.info(f"Receipt emailed for {vehicle_number} to {email}")
            else:
                toast(self.controller.root, f'Email failed: {message}', bg=ERROR)
                
        except Exception as e:
            app_logger.error(f"Error emailing receipt: {e}")
            toast(self.controller.root, f'Email failed: {e}', bg=ERROR)
    
    # Context menu and double-click handlers
    def show_payments_context_menu(self, event):
        """Show context menu for payments"""
        try:
            item = self.payments_tree.identify_row(event.y)
            if item:
                self.payments_tree.selection_set(item)
                self.payments_context_menu.post(event.x_root, event.y_root)
        except Exception as e:
            app_logger.error(f"Error showing context menu: {e}")
    
    def on_payment_double_click(self, event):
        """Handle double-click on payment"""
        self.view_payment_details()
    
    def view_payment_details(self):
        """View payment details dialog"""
        try:
            selection = self.payments_tree.selection()
            if not selection:
                toast(self.controller.root, 'Please select a payment record', bg=ERROR)
                return
            
            values = self.payments_tree.item(selection[0])['values']
            payment_id = values[0]
            
            # Get full payment record
            payments = self.controller.db.list_payments()
            payment_record = next((p for p in payments if p[0] == payment_id), None)
            
            if not payment_record:
                toast(self.controller.root, 'Payment record not found', bg=ERROR)
                return
            
            # Create details dialog
            self.show_payment_details_dialog(payment_record)
            
        except Exception as e:
            app_logger.error(f"Error viewing payment details: {e}")
            toast(self.controller.root, f'Failed to view details: {e}', bg=ERROR)
    
    def show_payment_details_dialog(self, payment_record):
        """Show payment details in dialog"""
        details_window = tk.Toplevel(self.controller.root)
        details_window.title("Payment Details")
        details_window.geometry("400x350")
        details_window.configure(bg=CARD)
        details_window.grab_set()
        
        # Details content
        details_text = f"""Payment ID: {payment_record[0]}
Vehicle Number: {payment_record[1]}
Amount: ${payment_record[2]:.2f}
Date & Time: {payment_record[3]}
Duration: {payment_record[4]:.2f} hours
Generated By: {payment_record[5]}
Receipt Path: {payment_record[6] if payment_record[6] else 'None'}
Payment Method: {payment_record[7] if len(payment_record) > 7 else 'cash'}

Hourly Rate: ${payment_record[2] / payment_record[4]:.2f}
Created At: {payment_record[8] if len(payment_record) > 8 else 'N/A'}"""
        
        tk.Label(
            details_window, text=details_text, bg=CARD, font=BODY_FONT,
            justify='left', anchor='nw'
        ).pack(padx=20, pady=20, fill='both', expand=True)
        
        # Buttons frame
        buttons_frame = tk.Frame(details_window, bg=CARD)
        buttons_frame.pack(pady=10)
        
        if payment_record[6] and os.path.exists(payment_record[6]):
            tk.Button(
                buttons_frame, text='Open Receipt', bg=ACCENT, fg='white',
                font=BODY_FONT, command=lambda: self.open_file(payment_record[6])
            ).pack(side='left', padx=5)
        
        tk.Button(
            buttons_frame, text='Close', bg='#95a5a6', fg='white',
            font=BODY_FONT, command=details_window.destroy
        ).pack(side='left', padx=5)
    
    def generate_receipt_from_selection(self):
        """Generate receipt for selected payment"""
        try:
            selection = self.payments_tree.selection()
            if not selection:
                toast(self.controller.root, 'Please select a payment record', bg=ERROR)
                return
            
            values = self.payments_tree.item(selection[0])['values']
            vehicle_number = values[1]
            self.generate_receipt_for(vehicle_number)
            
        except Exception as e:
            app_logger.error(f"Error generating receipt from selection: {e}")
            toast(self.controller.root, f'Receipt generation failed: {e}', bg=ERROR)
    
    def email_receipt_from_selection(self):
        """Email receipt for selected payment"""
        try:
            selection = self.payments_tree.selection()
            if not selection:
                toast(self.controller.root, 'Please select a payment record', bg=ERROR)
                return
            
            values = self.payments_tree.item(selection[0])['values']
            vehicle_number = values[1]
            
            # Get email address
            email = simpledialog.askstring("Email Receipt", "Enter email address:")
            if email:
                valid, error = Validators.validate_email(email)
                if valid:
                    self.email_receipt_to(vehicle_number, email)
                else:
                    toast(self.controller.root, f'Invalid email: {error}', bg=ERROR)
                    
        except Exception as e:
            app_logger.error(f"Error emailing receipt from selection: {e}")
            toast(self.controller.root, f'Email failed: {e}', bg=ERROR)
    
    def refund_payment(self):
        """Process payment refund (placeholder)"""
        messagebox.showinfo("Refund", "Refund functionality would be implemented here.")
    
    # Quick action methods
    def export_payments_report(self):
        """Export payments report"""
        try:
            from report_generator import ReportGenerator
            generator = ReportGenerator(self.controller.db)
            
            success, result = generator.generate_payment_report_excel()
            if success:
                toast(self.controller.root, f'Report exported: {result}', bg=SUCCESS)
                if messagebox.askyesno("Open Report", "Report generated. Open file?"):
                    self.open_file(result)
            else:
                toast(self.controller.root, f'Export failed: {result}', bg=ERROR)
                
        except Exception as e:
            app_logger.error(f"Error exporting payments report: {e}")
            toast(self.controller.root, f'Export failed: {e}', bg=ERROR)
    
    def show_payment_stats(self):
        """Show detailed payment statistics"""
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
            toast(self.controller.root, f'Stats error: {e}', bg=ERROR)
    
    def search_vehicle_payments(self):
        """Search payments for specific vehicle"""
        try:
            vehicle_number = simpledialog.askstring("Search Vehicle", "Enter vehicle number:")
            if vehicle_number:
                self.search_var.set(vehicle_number)
                self.update_payments_list()
                
        except Exception as e:
            app_logger.error(f"Error searching vehicle payments: {e}")
            toast(self.controller.root, f'Search failed: {e}', bg=ERROR)
    
    def show_payment_settings(self):
        """Show payment settings dialog"""
        try:
            from config import app_config
            
            settings_window = tk.Toplevel(self.controller.root)
            settings_window.title("Payment Settings")
            settings_window.geometry("400x300")
            settings_window.configure(bg=CARD)
            settings_window.grab_set()
            
            # Settings form
            settings_frame = tk.Frame(settings_window, bg=CARD)
            settings_frame.pack(fill='both', expand=True, padx=20, pady=20)
            
            tk.Label(settings_frame, text='Payment Settings', font=('Segoe UI', 14, 'bold'), bg=CARD).pack(pady=(0, 20))
            
            # Car rate
            tk.Label(settings_frame, text='Car hourly rate ($):', bg=CARD).grid(row=0, column=0, sticky='w', pady=5)
            car_rate_var = tk.StringVar(value=str(app_config.get('parking_fees.car_hourly_rate', 5.0)))
            tk.Entry(settings_frame, textvariable=car_rate_var, width=10).grid(row=0, column=1, pady=5)
            
            # Motorcycle rate
            tk.Label(settings_frame, text='Motorcycle hourly rate ($):', bg=CARD).grid(row=1, column=0, sticky='w', pady=5)
            motorcycle_rate_var = tk.StringVar(value=str(app_config.get('parking_fees.motorcycle_hourly_rate', 3.0)))
            tk.Entry(settings_frame, textvariable=motorcycle_rate_var, width=10).grid(row=1, column=1, pady=5)
            
            # Minimum hours
            tk.Label(settings_frame, text='Minimum charge (hours):', bg=CARD).grid(row=2, column=0, sticky='w', pady=5)
            min_hours_var = tk.StringVar(value=str(app_config.get('parking_fees.minimum_charge_hours', 1)))
            tk.Entry(settings_frame, textvariable=min_hours_var, width=10).grid(row=2, column=1, pady=5)
            
            def save_settings():
                try:
                    app_config.set('parking_fees.car_hourly_rate', float(car_rate_var.get()))
                    app_config.set('parking_fees.motorcycle_hourly_rate', float(motorcycle_rate_var.get()))
                    app_config.set('parking_fees.minimum_charge_hours', float(min_hours_var.get()))
                    toast(self.controller.root, 'Settings saved', bg=SUCCESS)
                    settings_window.destroy()
                except Exception as e:
                    toast(self.controller.root, f'Error saving settings: {e}', bg=ERROR)
            
            tk.Button(
                settings_frame, text='Save', bg=SUCCESS, fg='white',
                font=BODY_FONT, command=save_settings
            ).grid(row=3, column=0, columnspan=2, pady=20)
            
        except Exception as e:
            app_logger.error(f"Error showing payment settings: {e}")
            toast(self.controller.root, f'Settings error: {e}', bg=ERROR)
    
    def open_file(self, file_path):
        """Open file with default application"""
        try:
            import subprocess
            import sys
            
            if sys.platform.startswith('linux'):
                subprocess.call(['xdg-open', file_path])
            elif sys.platform.startswith('win'):
                subprocess.call(['start', file_path], shell=True)
            elif sys.platform.startswith('darwin'):
                subprocess.call(['open', file_path])
                
        except Exception as e:
            app_logger.error(f"Error opening file {file_path}: {e}")
            toast(self.controller.root, f'Failed to open file: {e}', bg=ERROR)
    
    def do_logout(self):
        """Logout from payments page"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.controller.logout_user()


class PaymentDialog:
    """Dialog for processing new payments"""
    
    def __init__(self, parent):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Process Payment")
        self.dialog.geometry("400x300")
        self.dialog.configure(bg=CARD)
        self.dialog.grab_set()
        
        # Form fields
        form_frame = tk.Frame(self.dialog, bg=CARD)
        form_frame.pack(fill='both', expand=True, padx=40, pady=40)
        
        tk.Label(form_frame, text='Process Payment', font=('Segoe UI', 14, 'bold'), bg=CARD).pack(pady=(0, 20))
        
        # Vehicle number
        tk.Label(form_frame, text='Vehicle Number:', bg=CARD).grid(row=0, column=0, sticky='w', pady=5)
        self.vehicle_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.vehicle_var, width=20).grid(row=0, column=1, pady=5)
        
        # Amount
        tk.Label(form_frame, text='Amount ($):', bg=CARD).grid(row=1, column=0, sticky='w', pady=5)
        self.amount_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.amount_var, width=20).grid(row=1, column=1, pady=5)
        
        # Duration
        tk.Label(form_frame, text='Duration (hours):', bg=CARD).grid(row=2, column=0, sticky='w', pady=5)
        self.duration_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.duration_var, width=20).grid(row=2, column=1, pady=5)
        
        # Payment method
        tk.Label(form_frame, text='Payment Method:', bg=CARD).grid(row=3, column=0, sticky='w', pady=5)
        self.method_var = tk.StringVar(value='cash')
        method_combo = ttk.Combobox(form_frame, textvariable=self.method_var, 
                                   values=['cash', 'card', 'digital'], state='readonly')
        method_combo.grid(row=3, column=1, pady=5)
        
        # Buttons
        btn_frame = tk.Frame(self.dialog, bg=CARD)
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text='Process', bg=SUCCESS, fg='white', command=self.process).pack(side='left', padx=10)
        tk.Button(btn_frame, text='Cancel', bg=ERROR, fg='white', command=self.cancel).pack(side='left')
        
        self.dialog.wait_window()
    
    def process(self):
        try:
            vehicle_number = self.vehicle_var.get().strip()
            amount = float(self.amount_var.get())
            duration = float(self.duration_var.get())
            payment_method = self.method_var.get()
            
            # Validation
            valid, error = Validators.validate_vehicle_number(vehicle_number)
            if not valid:
                messagebox.showerror("Invalid Input", error)
                return
            
            if amount <= 0:
                messagebox.showerror("Invalid Input", "Amount must be positive")
                return
            
            if duration <= 0:
                messagebox.showerror("Invalid Input", "Duration must be positive")
                return
            
            self.result = (vehicle_number, amount, duration, payment_method)
            self.dialog.destroy()
            
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid numeric values")
    
    def cancel(self):
        self.dialog.destroy()