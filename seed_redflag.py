# seed_redflag.py
from db import redflagged

# List of red-flagged vehicles
red_list = [
    {"plate": "KA01AB1234", "reason": "Stolen vehicle"},
    {"plate": "MH12XY9876", "reason": "Wanted for investigation"},
    {"plate": "DL09CD4321", "reason": "Unpaid fines"},
    {"plate": "KL55EF6789", "reason": "Blacklisted vehicle"},
]

# Insert into DB if not already present
for car in red_list:
    if not redflagged.find_one({"plate": car["plate"]}):
        redflagged.insert_one(car)
        print(f"🚨 Inserted redflagged -> {car['plate']}")
    else:
        print(f"⚠️ Already exists -> {car['plate']}")

print("✅ Redflagged vehicles seeding complete")
