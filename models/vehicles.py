# models/vehicles.py
from db import DB
from logger import app_logger


class VehicleModel:
    """Vehicle model for handling vehicle operations"""
    
    def __init__(self, db: DB):
        self.db = db
        app_logger.info("VehicleModel initialized")

    def park(self, number, vtype, user, slot_id, entry_time):
        """Park a vehicle"""
        return self.db.park_vehicle(number, vtype, user, slot_id, entry_time)

    def exit(self, number, exit_time):
        """Exit a vehicle"""
        return self.db.exit_vehicle(number, exit_time)

    def list_all(self):
        """List all vehicle records"""
        return self.db.list_parked()

    def last_record(self, number):
        """Get last record for a vehicle"""
        return self.db.get_last_vehicle_record(number)
    
    def search(self, search_term, status_filter=None):
        """Search vehicles"""
        return self.db.search_vehicles(search_term, status_filter)