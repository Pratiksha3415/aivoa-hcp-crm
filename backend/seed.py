"""Run with: python seed.py — adds a few demo HCPs so the app has data to demo against."""
from app.database import SessionLocal, Base, engine
from app.models import HCP

Base.metadata.create_all(bind=engine)

DEMO_HCPS = [
    {"name": "Dr. Anjali Rao", "specialty": "Cardiology", "hospital": "Ruby Hall Clinic, Pune",
     "phone": "9800000001", "email": "anjali.rao@example.com"},
    {"name": "Dr. Vivek Mehta", "specialty": "Oncology", "hospital": "Tata Memorial, Mumbai",
     "phone": "9800000002", "email": "vivek.mehta@example.com"},
    {"name": "Dr. Priya Nair", "specialty": "Endocrinology", "hospital": "AIIMS, Delhi",
     "phone": "9800000003", "email": "priya.nair@example.com"},
]

db = SessionLocal()
try:
    for row in DEMO_HCPS:
        exists = db.query(HCP).filter(HCP.name == row["name"]).first()
        if not exists:
            db.add(HCP(**row))
    db.commit()
    print(f"Seeded {len(DEMO_HCPS)} demo HCPs (skipping any that already exist).")
finally:
    db.close()
