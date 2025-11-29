# auth.py
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import os
from utils.theme import *
from utils.toast import toast
from dashboard import DashboardView
from admin_dashboard import AdminDashboard
from payments import PaymentsPage
from db import DB
from models.users import UserModel
from models.vehicles import VehicleModel
from models.slots import SlotModel
from validators import Validators, ValidationError
from logger import app_logger
from config import app_config


class AppController:
    """Main application controller"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🚗 Parking Management System - Login")
        self.root.geometry(f"{app_config.get('ui.window_width', 1000)}x{app_config.get('ui.window_height', 700)}")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)
        
        # Bring window to front and focus
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.after_idle(lambda: self.root.attributes('-topmost', False))
        self.root.focus_force()
        
        # Initialize database and models
        try:
            self.db = DB()
            self.user_model = UserModel(self.db)
            self.vehicle_model = VehicleModel(self.db)
            self.slot_model = SlotModel(self.db)
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to initialize database: {e}")
            self.root.quit()
            return
        
        self.current_user = None
        self.current_user_role = None
        self.pages = {}
        self.current_page = None
        
        # Setup keyboard shortcuts
        self.setup_keyboard_shortcuts()
        
        # Auto-refresh timer
        self.auto_refresh_enabled = False
        
        # Create pages
        self.create_pages()
        
        # Ensure we start with no user logged in
        self.current_user = None
        self.current_user_role = None
        
        # Force show login page
        app_logger.info(f"Starting app - current_user: {self.current_user}")
        self.show_page('LoginPage')
        
        app_logger.info("Application initialized")
    
    def setup_keyboard_shortcuts(self):
        """Setup keyboard shortcuts"""
        self.root.bind('<Control-l>', lambda e: self.show_page('LoginPage'))
        self.root.bind('<Control-q>', lambda e: self.quit_app())
        self.root.bind('<Control-r>', lambda e: self.refresh_current_page())
        self.root.bind('<F5>', lambda e: self.refresh_current_page())
        self.root.bind('<Escape>', lambda e: self.handle_escape())
    
    def handle_escape(self):
        """Handle escape key press"""
        if hasattr(self.current_page, 'handle_escape'):
            self.current_page.handle_escape()
    
    def refresh_current_page(self):
        """Refresh current page"""
        if hasattr(self.current_page, 'refresh'):
            self.current_page.refresh()
    
    def create_pages(self):
        """Create all application pages"""
        # Main container for pages
        self.container = tk.Frame(self.root, bg=BG)
        self.container.pack(fill='both', expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        
        # Create pages (all initially hidden)
        app_logger.info("Creating LoginPage...")
        self.pages['LoginPage'] = LoginView(self.container, self)
        
        app_logger.info("Creating RegisterPage...")
        self.pages['RegisterPage'] = RegisterView(self.container, self)
        
        app_logger.info("Creating DashboardPage...")
        self.pages['DashboardPage'] = DashboardView(self.container, self)
        
        app_logger.info("Creating AdminPage...")
        self.pages['AdminPage'] = AdminDashboard(self.container, self)
        
        app_logger.info("Creating PaymentsPage...")
        self.pages['PaymentsPage'] = PaymentsPage(self.container, self)
        
        # Initially hide all pages
        for page_name, page in self.pages.items():
            page.grid_forget()
            app_logger.info(f"Page {page_name} hidden")
    
    def show_page(self, page_name):
        """Show specified page"""
        try:
            # Check authentication for protected pages
            protected_pages = ['DashboardPage', 'AdminPage', 'PaymentsPage']
            if page_name in protected_pages and not self.current_user:
                app_logger.warning(f"Attempted to access {page_name} without authentication")
                self.show_page('LoginPage')
                return
                
            # Check admin role for admin pages
            if page_name == 'AdminPage' and self.current_user_role != 'admin':
                app_logger.warning(f"Non-admin user {self.current_user} attempted to access admin page")
                toast(self.root, 'Access denied - Admin privileges required', bg=ERROR)
                return
            
            if page_name in self.pages:
                # Hide current page
                if self.current_page:
                    self.current_page.grid_forget()
                
                # Show new page
                page = self.pages[page_name]
                page.grid(row=0, column=0, sticky='nsew')
                self.current_page = page
                
                # Refresh page if it has refresh method
                if hasattr(page, 'refresh'):
                    page.refresh()
                
                app_logger.info(f"Switched to page: {page_name}")
            else:
                app_logger.error(f"Page not found: {page_name}")
        except Exception as e:
            app_logger.error(f"Error showing page {page_name}: {e}")
            messagebox.showerror("Error", f"Failed to show page: {e}")
    
    def login_user(self, username, role):
        """Login user and redirect to appropriate dashboard"""
        self.current_user = username
        self.current_user_role = role
        
        if role == 'admin':
            self.show_page('AdminPage')
        else:
            self.show_page('DashboardPage')
        
        # Start auto-refresh if enabled
        self.start_auto_refresh()
    
    def logout_user(self):
        """Logout current user"""
        self.current_user = None
        self.current_user_role = None
        self.stop_auto_refresh()
        toast(self.root, 'Logged out successfully', bg=SUCCESS)
        self.show_page('LoginPage')
        app_logger.info("User logged out")
    
    def start_auto_refresh(self):
        """Start auto-refresh timer"""
        if not self.auto_refresh_enabled:
            self.auto_refresh_enabled = True
            self.auto_refresh()
    
    def stop_auto_refresh(self):
        """Stop auto-refresh timer"""
        self.auto_refresh_enabled = False
    
    def auto_refresh(self):
        """Auto-refresh current page"""
        if self.auto_refresh_enabled:
            self.refresh_current_page()
            refresh_interval = app_config.get('ui.auto_refresh_seconds', 30) * 1000
            self.root.after(refresh_interval, self.auto_refresh)
    
    def quit_app(self):
        """Quit application with confirmation"""
        if messagebox.askokcancel("Quit", "Are you sure you want to quit?"):
            try:
                self.db.close()
                app_logger.info("Application closed")
                self.root.quit()
            except Exception as e:
                app_logger.error(f"Error during shutdown: {e}")
                self.root.quit()
    
    def run(self):
        """Run the application"""
        try:
            # Handle window close event
            self.root.protocol("WM_DELETE_WINDOW", self.quit_app)
            self.root.mainloop()
        except Exception as e:
            app_logger.error(f"Application error: {e}")
            messagebox.showerror("Application Error", str(e))


# ---------------- Login View ----------------
class LoginView(tk.Frame):
    def __init__(self, parent, controller: AppController):
        super().__init__(parent, bg=BG)
        self.controller = controller
        self.grid(row=0, column=0, sticky='nsew')
        self.build()
    
    def build(self):
        """Build the login interface"""
        # Clear the entire frame first
        for widget in self.winfo_children():
            widget.destroy()
            
        # Large title at the top
        main_title = tk.Label(self, text='🚗 PARKING MANAGEMENT SYSTEM 🚗', 
                             font=('Segoe UI', 24, 'bold'), bg=BG, fg=ACCENT)
        main_title.pack(pady=(50, 20))
        
        subtitle = tk.Label(self, text='Please Login to Continue', 
                           font=('Segoe UI', 16), bg=BG, fg='gray')
        subtitle.pack(pady=(0, 40))
        
        # Background image (optional)
        try:
            self.bg = tk.PhotoImage(file=os.path.join('assets', '1.jpg'))
            bg_label = tk.Label(self, image=self.bg, bg=BG)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except Exception:
            app_logger.warning("Login background image not found")
        
        # Login card - much more prominent
        card = tk.Frame(self, bg='white', padx=40, pady=40, relief='ridge', bd=3)
        card.place(relx=0.5, rely=0.5, anchor='center')
        
        # Title
        title_label = tk.Label(card, text='🔐 LOGIN', font=('Segoe UI', 20, 'bold'), bg='white', fg=ACCENT)
        title_label.pack(pady=(0, 30))
        
        # Username field
        tk.Label(card, text='Username:', bg='white', font=('Segoe UI', 12, 'bold')).pack(anchor='w', pady=(10, 5))
        self.username_entry = tk.Entry(card, width=25, font=('Segoe UI', 12), relief='groove', bd=2)
        self.username_entry.pack(pady=5)
        self.username_entry.bind('<Return>', lambda e: self.password_entry.focus())
        
        # Password field
        tk.Label(card, text='Password:', bg='white', font=('Segoe UI', 12, 'bold')).pack(anchor='w', pady=(10, 5))
        self.password_entry = tk.Entry(card, show='*', width=25, font=('Segoe UI', 12), relief='groove', bd=2)
        self.password_entry.pack(pady=5)
        self.password_entry.bind('<Return>', lambda e: self.do_login())
        
        # Default credentials info
        info_label = tk.Label(card, text='Default: admin / admin', bg='white', fg='blue', font=('Segoe UI', 10, 'italic'))
        info_label.pack(pady=10)
        
        # Validation feedback
        self.feedback_label = tk.Label(card, text='', bg='white', fg='red', font=('Segoe UI', 10, 'bold'))
        self.feedback_label.pack(pady=5)
        
        # Login button - much larger
        login_btn = tk.Button(
            card, text='🔐 LOGIN', bg='#2ecc71', fg='white', width=20, height=2,
            font=('Segoe UI', 14, 'bold'), command=self.do_login, cursor='hand2',
            relief='raised', bd=3
        )
        login_btn.pack(pady=15)
        
        # Register button
        register_btn = tk.Button(
            card, text='📝 Create Account', bg='#3498db', fg='white', width=20,
            font=('Segoe UI', 12), command=lambda: self.controller.show_page('RegisterPage'), cursor='hand2',
            relief='raised', bd=2
        )
        register_btn.pack(pady=10)
        
        # Focus on username field
        self.username_entry.focus()
    
    def validate_inputs(self):
        """Validate login inputs"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username:
            return False, "Username is required"
        if not password:
            return False, "Password is required"
        
        return True, ""
    
    def do_login(self):
        """Handle login attempt"""
        # Clear previous feedback
        self.feedback_label.config(text='')
        
        # Validate inputs
        valid, error_msg = self.validate_inputs()
        if not valid:
            self.feedback_label.config(text=error_msg)
            return
        
        username = Validators.sanitize_input(self.username_entry.get())
        password = self.password_entry.get()
        
        try:
            if self.controller.user_model.validate(username, password):
                user_info = self.controller.user_model.get(username)
                if user_info and user_info[7]:  # Check if user is active
                    role = user_info[3]  # Role is at index 3
                    self.controller.login_user(username, role)
                    self.clear_fields()
                else:
                    self.feedback_label.config(text="Account is disabled")
            else:
                self.feedback_label.config(text="Invalid username or password")
        except Exception as e:
            app_logger.error(f"Login error: {e}")
            self.feedback_label.config(text="Login failed. Please try again.")
    
    def clear_fields(self):
        """Clear input fields"""
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.feedback_label.config(text='')
    
    def refresh(self):
        """Refresh the login page"""
        self.clear_fields()
    
    def handle_escape(self):
        """Handle escape key"""
        self.clear_fields()


# ---------------- Register View ----------------
class RegisterView(tk.Frame):
    def __init__(self, parent, controller: AppController):
        super().__init__(parent, bg=BG)
        self.controller = controller
        self.grid(row=0, column=0, sticky='nsew')
        self.build()
    
    def build(self):
        """Build the registration interface"""
        # Background image
        try:
            self.bg = tk.PhotoImage(file=os.path.join('assets', '2.jpg'))
            bg_label = tk.Label(self, image=self.bg, bg=BG)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except Exception:
            app_logger.warning("Register background image not found")
        
        # Register card
        card = tk.Frame(self, bg=CARD, padx=30, pady=30)
        card.place(relx=0.5, rely=0.45, anchor='center')
        
        # Title
        title_label = tk.Label(card, text='Create Account', font=HEADING_FONT, bg=CARD, fg=ACCENT)
        title_label.pack(pady=(0, 20))
        
        # Full name field
        tk.Label(card, text='Full Name', bg=CARD, font=BODY_FONT).pack(anchor='w')
        self.fullname_entry = tk.Entry(card, width=30, font=BODY_FONT)
        self.fullname_entry.pack(pady=5)
        
        # Username field
        tk.Label(card, text='Username', bg=CARD, font=BODY_FONT).pack(anchor='w')
        self.username_entry = tk.Entry(card, width=30, font=BODY_FONT)
        self.username_entry.pack(pady=5)
        
        # Email field (optional)
        tk.Label(card, text='Email (Optional)', bg=CARD, font=BODY_FONT).pack(anchor='w')
        self.email_entry = tk.Entry(card, width=30, font=BODY_FONT)
        self.email_entry.pack(pady=5)
        
        # Password field
        tk.Label(card, text='Password', bg=CARD, font=BODY_FONT).pack(anchor='w')
        self.password_entry = tk.Entry(card, show='*', width=30, font=BODY_FONT)
        self.password_entry.pack(pady=5)
        
        # Confirm password field
        tk.Label(card, text='Confirm Password', bg=CARD, font=BODY_FONT).pack(anchor='w')
        self.confirm_password_entry = tk.Entry(card, show='*', width=30, font=BODY_FONT)
        self.confirm_password_entry.pack(pady=5)
        self.confirm_password_entry.bind('<Return>', lambda e: self.do_register())
        
        # Validation feedback
        self.feedback_label = tk.Label(card, text='', bg=CARD, fg=ERROR, font=('Segoe UI', 9), wraplength=300)
        self.feedback_label.pack(pady=5)
        
        # Register button
        register_btn = tk.Button(
            card, text='Create Account', bg=SUCCESS, fg='white', width=25,
            font=BODY_FONT, command=self.do_register, cursor='hand2'
        )
        register_btn.pack(pady=(10, 5))
        
        # Back to login button
        back_btn = tk.Button(
            card, text='Back to Login', bg=ACCENT, fg='white', width=25,
            font=BODY_FONT, command=lambda: self.controller.show_page('LoginPage'), cursor='hand2'
        )
        back_btn.pack(pady=5)
        
        # Focus on full name field
        self.fullname_entry.focus()
    
    def validate_inputs(self):
        """Validate registration inputs"""
        fullname = self.fullname_entry.get().strip()
        username = self.username_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        
        # Validate full name
        valid, error = Validators.validate_full_name(fullname)
        if not valid:
            return False, error
        
        # Validate username
        valid, error = Validators.validate_username(username)
        if not valid:
            return False, error
        
        # Validate email if provided
        if email:
            valid, error = Validators.validate_email(email)
            if not valid:
                return False, error
        
        # Validate password
        valid, error = Validators.validate_password(password)
        if not valid:
            return False, error
        
        # Check password confirmation
        if password != confirm_password:
            return False, "Passwords do not match"
        
        return True, ""
    
    def do_register(self):
        """Handle registration attempt"""
        # Clear previous feedback
        self.feedback_label.config(text='')
        
        # Validate inputs
        valid, error_msg = self.validate_inputs()
        if not valid:
            self.feedback_label.config(text=error_msg)
            return
        
        # Sanitize inputs
        fullname = Validators.sanitize_input(self.fullname_entry.get())
        username = Validators.sanitize_input(self.username_entry.get())
        email = Validators.sanitize_input(self.email_entry.get()) or None
        password = self.password_entry.get()
        
        try:
            self.controller.user_model.create(username, password, fullname, email=email)
            toast(self.controller.root, 'Account created successfully! Please login.', bg=SUCCESS)
            self.controller.show_page('LoginPage')
            app_logger.info(f"New user registered: {username}")
        except Exception as e:
            app_logger.error(f"Registration error: {e}")
            self.feedback_label.config(text=str(e))
    
    def clear_fields(self):
        """Clear input fields"""
        self.fullname_entry.delete(0, tk.END)
        self.username_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.confirm_password_entry.delete(0, tk.END)
        self.feedback_label.config(text='')
    
    def refresh(self):
        """Refresh the registration page"""
        self.clear_fields()
    
    def handle_escape(self):
        """Handle escape key"""
        self.controller.show_page('LoginPage')


if __name__ == "__main__":
    app = AppController()
    app.run()