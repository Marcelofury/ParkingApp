# logger.py
import logging
import os
from logging.handlers import RotatingFileHandler
from config import app_config

class Logger:
    """Centralized logging system for the parking app"""
    
    def __init__(self):
        self.logger = None
        self.setup_logger()
    
    def setup_logger(self):
        """Setup the logging configuration"""
        # Create logs directory if it doesn't exist
        os.makedirs('logs', exist_ok=True)
        
        # Get configuration
        log_level = app_config.get('logging.level', 'INFO')
        max_size = app_config.get('logging.max_file_size_mb', 10) * 1024 * 1024
        backup_count = app_config.get('logging.backup_count', 3)
        
        # Create logger
        self.logger = logging.getLogger('ParkingApp')
        self.logger.setLevel(getattr(logging, log_level.upper()))
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # File handler with rotation
        file_handler = RotatingFileHandler(
            'logs/parking_app.log',
            maxBytes=max_size,
            backupCount=backup_count
        )
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        self.logger.addHandler(file_handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        self.logger.info("Logger initialized")
    
    def get_logger(self):
        """Get the logger instance"""
        return self.logger

# Global logger instance
app_logger = Logger().get_logger()