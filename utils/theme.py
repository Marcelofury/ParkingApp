# utils/theme.py
# Centralized theme and constants used across the app
APP_TITLE = 'Smart Parking Management System'
WINDOW_SIZE = '1000x700'
BG = '#f8f9fa'
CARD = '#ffffff'
ACCENT = '#3498db'
SUCCESS = '#27ae60'
ERROR = '#e74c3c'
WARNING = '#f39c12'
INFO = '#17a2b8'
TEXT = '#2c3e50'
LIGHT_TEXT = '#7f8c8d'
DARK_BG = '#2c3e50'
LIGHT_BG = '#ecf0f1'

# Font configurations
HEADING_FONT = ('Segoe UI', 18, 'bold')
SUBHEADING_FONT = ('Segoe UI', 14, 'bold')
BODY_FONT = ('Segoe UI', 11)
SMALL_FONT = ('Segoe UI', 9)
MONO_FONT = ('Courier New', 10)

# UI dimensions
BUTTON_HEIGHT = 35
ENTRY_HEIGHT = 25
CARD_PADDING = 20
SECTION_SPACING = 15

# Icons (Text symbols for clean interface)
ICONS = {
    'parking': '[P]',
    'user': '[U]',
    'admin': '[A]',
    'money': '[$]',
    'receipt': '[R]',
    'email': '[E]',
    'settings': '[S]',
    'search': '[?]',
    'filter': '[F]',
    'refresh': '[R]',
    'export': '[X]',
    'edit': '[E]',
    'delete': '[D]',
    'add': '[+]',
    'save': '[S]',
    'logout': '[L]',
    'dashboard': '[DB]',
    'slots': '[SL]',
    'vehicles': '[V]',
    'payments': '[P]',
    'reports': '[RP]',
    'success': '[OK]',
    'error': '[X]',
    'warning': '[!]',
    'info': '[i]'
}

# Animation and timing
TOAST_DURATION = 2000
AUTO_REFRESH_INTERVAL = 30000  # 30 seconds
FADE_DURATION = 300

# File paths
ASSETS_DIR = 'assets'
REPORTS_DIR = 'reports'
LOGS_DIR = 'logs'
CONFIG_FILE = 'config.json'
DATABASE_FILE = 'parking.db'

# Color schemes for different themes
THEMES = {
    'light': {
        'bg': '#f8f9fa',
        'card': '#ffffff',
        'text': '#2c3e50',
        'accent': '#3498db'
    },
    'dark': {
        'bg': '#2c3e50',
        'card': '#34495e',
        'text': '#ecf0f1',
        'accent': '#3498db'
    },
    'blue': {
        'bg': '#e3f2fd',
        'card': '#ffffff',
        'text': '#1565c0',
        'accent': '#2196f3'
    }
}