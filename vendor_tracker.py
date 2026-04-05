import json
import os
from datetime import datetime

DATA_FILE = "vendors.json"

def load_vendors():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_vendors(vendors):
    with open(DATA_FILE, "w") as f:
        json.dump(vendors, f, indent=2)

def add_vendor(vendor_name, contact_name, contact_email, contact_phone, work_order, site_name, work_type, start_date, end_date, engineer):
    vendors = load_vendors()
    vendor = {
        "id": len(vendors) + 1,
        "vendor_name": vendor_name,
        "contact_name": contact_name,
        "contact_email": contact_email,
        "contact_phone": contact_phone,
        "work_order": work_order,
        "site_name": site_name,
        "work_type": work_type,
        "start_date": start_date,
        "end_date": end_date,
        "engineer": engineer,
        "status": "Scheduled",
        "quality_score": 0,
        "quality_accepted": False,
        "created_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "notes": ""
    }
    vendors.append(vendor)
    save_vendors(vendors)
    return vendor

def update_vendor(work_order, status, quality_score, quality_accepted, notes=""):
    vendors = load_vendors()
    for v in vendors:
        if v["work_order"] == work_order:
            v["status"] = status
            v["quality_score"] = quality_score
            v["quality_accepted"] = quality_accepted
            v["notes"] = notes
            v["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    save_vendors(vendors)

def delete_vendor(work_order):
    vendors = load_vendors()
    vendors = [v for v in vendors if v["work_order"] != work_order]
    save_vendors(vendors)

def get_summary(vendors):
    total = len(vendors)
    scheduled = len([v for v in vendors if v["status"] == "Scheduled"])
    in_progress = len([v for v in vendors if v["status"] == "In Progress"])
    completed = len([v for v in vendors if v["status"] == "Completed"])
    accepted = len([v for v in vendors if v["quality_accepted"]])
    rejected = len([v for v in vendors if v["status"] == "Completed" and not v["quality_accepted"]])
    avg_quality = round(sum(v["quality_score"] for v in vendors if v["quality_score"] > 0) / max(len([v for v in vendors if v["quality_score"] > 0]), 1), 1)
    return {"total": total, "scheduled": scheduled, "in_progress": in_progress, "completed": completed, "accepted": accepted, "rejected": rejected, "avg_quality": avg_quality}
