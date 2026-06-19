"""
Generate dummy dataset for Portico Vendor Performance Recommender.
Produces CSV files for: communities, vendors, job_types, jobs (historical records).
"""

import csv
import random
import uuid
from datetime import datetime, timedelta

random.seed(42)

# ── Constants ──────────────────────────────────────────────────────────────────
MARKETS = ["Austin", "Dallas", "Phoenix", "Denver", "Atlanta"]

COMMUNITIES = [
    ("C01", "Maple Ridge", "Austin"),
    ("C02", "Sunset Pines", "Austin"),
    ("C03", "Lakewood Crossing", "Dallas"),
    ("C04", "Stone Creek", "Dallas"),
    ("C05", "Desert Bloom", "Phoenix"),
    ("C06", "Cactus Club", "Phoenix"),
    ("C07", "Summit View", "Denver"),
    ("C08", "Aspen Run", "Denver"),
    ("C09", "Peach Tree", "Atlanta"),
    ("C10", "Magnolia Park", "Atlanta"),
]

JOB_TYPES = [
    ("JT01", "HVAC", "Heating, ventilation, and cooling repairs"),
    ("JT02", "Plumbing", "Pipe, drain, and fixture repairs"),
    ("JT03", "Electrical", "Wiring, panel, and outlet work"),
    ("JT04", "Appliance", "Appliance installation and repair"),
    ("JT05", "Landscaping", "Grounds maintenance and improvement"),
    ("JT06", "General Maintenance", "Minor repairs and handyman tasks"),
]

VENDOR_NAMES = {
    "HVAC":              ["CoolBreeze HVAC", "AirPro Services", "PolarAir Tech", "ClimateKing"],
    "Plumbing":          ["FlowRight Plumbing", "AquaFix Pro", "PipeMasters", "DrainElite"],
    "Electrical":        ["BrightWire Electric", "VoltTech Services", "PowerEdge Electric", "CircuitPros"],
    "Appliance":         ["AppliancePro", "FixIt Appliance", "TechRepair Co", "ApplianceKing"],
    "Landscaping":       ["GreenScape Pro", "LawnMasters", "BloomCare Services", "TerraGreen"],
    "General Maintenance": ["HandyPro Services", "FixAll Maintenance", "ProCare Repair", "AllFix Solutions"],
}

# ── Helpers ────────────────────────────────────────────────────────────────────
def rand_date(start_days_ago=365, end_days_ago=0):
    start = datetime.now() - timedelta(days=start_days_ago)
    end = datetime.now() - timedelta(days=end_days_ago)
    delta = end - start
    return (start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))).strftime("%Y-%m-%d")

def weighted_score(base, variance=0.15):
    return round(max(0.0, min(1.0, base + random.uniform(-variance, variance))), 3)

# ── Generate vendors ───────────────────────────────────────────────────────────
vendors = []
vid = 1
for jt_id, jt_name, _ in JOB_TYPES:
    names = VENDOR_NAMES[jt_name]
    # Each vendor serves 1-3 markets
    for name in names:
        markets_served = random.sample(MARKETS, k=random.randint(2, 4))
        for market in markets_served:
            vendors.append({
                "vendor_id": f"V{vid:03d}",
                "vendor_name": name,
                "job_type_id": jt_id,
                "job_type_name": jt_name,
                "market": market,
                "contact_email": f"ops@{name.lower().replace(' ', '')}.com",
                "phone": f"({random.randint(200,999)}) {random.randint(200,999)}-{random.randint(1000,9999)}",
                "active": True,
            })
            vid += 1

# ── Generate historical jobs ───────────────────────────────────────────────────
jobs = []
jid = 1
for vendor in vendors:
    # 5–20 jobs per vendor
    num_jobs = random.randint(5, 20)
    # Find communities in same market
    matching_communities = [c for c in COMMUNITIES if c[2] == vendor["market"]]
    if not matching_communities:
        continue
    for _ in range(num_jobs):
        community = random.choice(matching_communities)
        resolution_days = round(random.uniform(0.5, 7.0), 1)
        cost = round(random.uniform(80, 1200), 2)
        satisfaction = round(random.uniform(2.5, 5.0), 1)
        callback = random.random() < 0.15  # 15% base callback rate

        # Slight quality bias per vendor (simulate good vs bad vendors)
        quality_bias = random.uniform(-0.5, 0.5)
        resolution_days = round(max(0.5, resolution_days + quality_bias * 2), 1)
        satisfaction = round(min(5.0, max(1.0, satisfaction + quality_bias * 0.8)), 1)

        jobs.append({
            "job_id": f"J{jid:05d}",
            "vendor_id": vendor["vendor_id"],
            "job_type_id": vendor["job_type_id"],
            "community_id": community[0],
            "community_name": community[1],
            "market": vendor["market"],
            "job_date": rand_date(365, 1),
            "resolution_days": resolution_days,
            "cost_usd": cost,
            "satisfaction_score": satisfaction,   # 1–5
            "callback_flag": int(callback),        # 1=issue recurred
            "status": "completed",
        })
        jid += 1

# ── Write CSVs ─────────────────────────────────────────────────────────────────
import os
out = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(out, exist_ok=True)

def write_csv(filename, rows, fieldnames):
    path = os.path.join(out, filename)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    print(f"  ✓ {filename}  ({len(rows)} rows)")

write_csv("communities.csv", [{"community_id": c[0], "community_name": c[1], "market": c[2]} for c in COMMUNITIES],
          ["community_id", "community_name", "market"])

write_csv("job_types.csv", [{"job_type_id": j[0], "job_type_name": j[1], "description": j[2]} for j in JOB_TYPES],
          ["job_type_id", "job_type_name", "description"])

write_csv("vendors.csv", vendors,
          ["vendor_id", "vendor_name", "job_type_id", "job_type_name", "market", "contact_email", "phone", "active"])

write_csv("jobs.csv", jobs,
          ["job_id", "vendor_id", "job_type_id", "community_id", "community_name", "market",
           "job_date", "resolution_days", "cost_usd", "satisfaction_score", "callback_flag", "status"])

print(f"\nDataset ready — {len(vendors)} vendor-market records, {len(jobs)} historical jobs.")
