# models/users.py
from db import DB
from logger import app_logger


class UserModel:
    """User model for handling user operations"""
    
    def __init__(self, db: DB):
        self.db = db
        app_logger.info("UserModel initialized")

    def create(self, username, password, full_name, role='user', email=None):
        """Create a new user"""
        return self.db.create_user(username, password, full_name, role, email)

    def validate(self, username, password) -> bool:
        """Validate user credentials"""
        return self.db.validate_user(username, password)

    def get(self, username):
        """Get user information"""
        return self.db.get_user(username)

    def list(self):
        """List all users"""
        return self.db.list_users()

    def update_password(self, username, new_password):
        """Update user password"""
        return self.db.update_password(username, new_password)

    def delete(self, username):
        """Delete (deactivate) user"""
        return self.db.delete_user(username)