# validators.py
import re
from typing import Tuple, Optional

class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass

class Validators:
    """Input validation utilities"""
    
    @staticmethod
    def validate_username(username: str) -> Tuple[bool, Optional[str]]:
        """Validate username format"""
        if not username or len(username.strip()) < 3:
            return False, "Username must be at least 3 characters long"
        if len(username) > 50:
            return False, "Username must be less than 50 characters"
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            return False, "Username can only contain letters, numbers, and underscores"
        return True, None
    
    @staticmethod
    def validate_password(password: str) -> Tuple[bool, Optional[str]]:
        """Validate password strength"""
        if not password or len(password) < 6:
            return False, "Password must be at least 6 characters long"
        if len(password) > 128:
            return False, "Password must be less than 128 characters"
        # Check for at least one letter and one number
        if not re.search(r'[A-Za-z]', password):
            return False, "Password must contain at least one letter"
        if not re.search(r'\d', password):
            return False, "Password must contain at least one number"
        return True, None
    
    @staticmethod
    def validate_full_name(name: str) -> Tuple[bool, Optional[str]]:
        """Validate full name format"""
        if not name or len(name.strip()) < 2:
            return False, "Full name must be at least 2 characters long"
        if len(name) > 100:
            return False, "Full name must be less than 100 characters"
        if not re.match(r'^[a-zA-Z\s\-\.]+$', name):
            return False, "Full name can only contain letters, spaces, hyphens, and periods"
        return True, None
    
    @staticmethod
    def validate_vehicle_number(number: str) -> Tuple[bool, Optional[str]]:
        """Validate vehicle number format"""
        if not number or len(number.strip()) < 3:
            return False, "Vehicle number must be at least 3 characters long"
        if len(number) > 20:
            return False, "Vehicle number must be less than 20 characters"
        # Allow alphanumeric characters, spaces, and hyphens
        if not re.match(r'^[A-Za-z0-9\s\-]+$', number):
            return False, "Vehicle number can only contain letters, numbers, spaces, and hyphens"
        return True, None
    
    @staticmethod
    def validate_vehicle_type(vtype: str) -> Tuple[bool, Optional[str]]:
        """Validate vehicle type"""
        valid_types = ['Car', 'Motorcycle', 'car', 'motorcycle', 'CAR', 'MOTORCYCLE']
        if vtype not in valid_types:
            return False, "Vehicle type must be either 'Car' or 'Motorcycle'"
        return True, None
    
    @staticmethod
    def validate_slot_name(name: str) -> Tuple[bool, Optional[str]]:
        """Validate parking slot name"""
        if not name or len(name.strip()) < 1:
            return False, "Slot name cannot be empty"
        if len(name) > 20:
            return False, "Slot name must be less than 20 characters"
        if not re.match(r'^[A-Za-z0-9\-_]+$', name):
            return False, "Slot name can only contain letters, numbers, hyphens, and underscores"
        return True, None
    
    @staticmethod
    def validate_email(email: str) -> Tuple[bool, Optional[str]]:
        """Validate email format"""
        if not email:
            return False, "Email cannot be empty"
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, "Invalid email format"
        return True, None
    
    @staticmethod
    def validate_parking_fee(fee: float) -> Tuple[bool, Optional[str]]:
        """Validate parking fee amount"""
        if fee < 0:
            return False, "Parking fee cannot be negative"
        if fee > 1000:
            return False, "Parking fee cannot exceed $1000"
        return True, None
    
    @staticmethod
    def sanitize_input(input_str: str) -> str:
        """Sanitize input string"""
        if not input_str:
            return ""
        # Remove potentially dangerous characters
        sanitized = re.sub(r'[<>"\';\\]', '', input_str)
        return sanitized.strip()