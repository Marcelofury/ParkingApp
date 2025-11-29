# config.py
import json
import os
from typing import Dict, Any

class Config:
    """Configuration management for the parking app"""
    
    def __init__(self, config_file: str = 'config.json'):
        self.config_file = config_file
        self.default_config = {
            'database': {
                'filename': 'parking.db'
            },
            'parking_fees': {
                'car_hourly_rate': 5.0,
                'motorcycle_hourly_rate': 3.0,
                'minimum_charge_hours': 1,
                'grace_period_minutes': 15
            },
            'email': {
                'smtp_server': 'smtp.gmail.com',
                'smtp_port': 587,
                'sender_email': '',
                'sender_password': '',
                'use_tls': True
            },
            'ui': {
                'window_width': 1000,
                'window_height': 700,
                'theme': 'light',
                'auto_refresh_seconds': 30
            },
            'logging': {
                'level': 'INFO',
                'max_file_size_mb': 10,
                'backup_count': 3
            },
            'admin': {
                'default_admin_username': 'admin',
                'default_admin_password': 'admin123'
            }
        }
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                # Merge with defaults to ensure all keys exist
                return self._merge_configs(self.default_config, config)
            except Exception:
                return self.default_config.copy()
        else:
            self.save_config(self.default_config)
            return self.default_config.copy()
    
    def save_config(self, config: Dict[str, Any] = None):
        """Save configuration to file"""
        config_to_save = config or self.config
        with open(self.config_file, 'w') as f:
            json.dump(config_to_save, f, indent=4)
    
    def get(self, key_path: str, default=None):
        """Get configuration value using dot notation (e.g., 'parking_fees.car_hourly_rate')"""
        keys = key_path.split('.')
        value = self.config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value
    
    def set(self, key_path: str, value):
        """Set configuration value using dot notation"""
        keys = key_path.split('.')
        config = self.config
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        config[keys[-1]] = value
        self.save_config()
    
    def _merge_configs(self, default: dict, user: dict) -> dict:
        """Recursively merge user config with default config"""
        result = default.copy()
        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        return result

# Global config instance
app_config = Config()