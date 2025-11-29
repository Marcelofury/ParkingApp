# models/slots.py
from db import DB
from logger import app_logger


class SlotModel:
    """Slot model for handling parking slot operations"""
    
    def __init__(self, db: DB):
        self.db = db
        app_logger.info("SlotModel initialized")

    def create(self, name, type_allowed, hourly_rate=None):
        """Create a new parking slot"""
        return self.db.create_slot(name, type_allowed, hourly_rate)

    def list(self):
        """List all slots"""
        return self.db.list_slots()

    def update(self, slot_id, **kwargs):
        """Update slot information"""
        return self.db.update_slot(slot_id, **kwargs)

    def delete(self, slot_id):
        """Delete a slot"""
        return self.db.delete_slot(slot_id)

    def find_free(self, vtype):
        """Find a free slot for vehicle type"""
        return self.db.get_free_slot_for_type(vtype)