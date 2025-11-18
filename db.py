from pymongo import MongoClient
from datetime import datetime

# MongoDB connection
client = MongoClient("mongodb+srv://snehasnair1149:EbHrylGWLOYaNfyL@cluster0.xysjr.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
db = client["parkit"]
redflagged = db["redflagged"]
vehicles = db["vehicles"]

def is_red_flagged(plate_number: str) -> bool:
    """Check if a plate is red-flagged"""
    return redflagged.find_one({"plate": plate_number}) is not None

def log_vehicle(plate_number: str, status: str):
    """Insert a vehicle record with timestamp and status"""
    vehicles.insert_one({
        "plate": plate_number,
        "timestamp": datetime.now(),
        "status": status
    })
