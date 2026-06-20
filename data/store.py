"""
Mock data layer for MedMinder.

In a real deployment this would be a database (e.g. Cloud SQL / Firestore).
For the capstone, we use an in-memory store seeded with realistic sample data
so the agent pipeline can be demoed end-to-end without external dependencies.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional


# --- Sample patient + prescription data -------------------------------------------

PATIENTS: Dict[str, dict] = {
    "patient_001": {
        "name": "Margaret Lewis",
        "age": 78,
        "caregiver_id": "caregiver_001",
        "prescriptions": [
            {"drug": "Metformin", "dose_mg": 500, "times": ["08:00", "20:00"]},
            {"drug": "Lisinopril", "dose_mg": 10, "times": ["08:00"]},
            {"drug": "Warfarin", "dose_mg": 5, "times": ["18:00"]},
        ],
    }
}

CAREGIVERS: Dict[str, dict] = {
    "caregiver_001": {"name": "David Lewis", "relation": "Son", "phone": "+1-555-0100"}
}

# Adherence log: patient_id -> list of {drug, scheduled_time, taken_time|None}
ADHERENCE_LOG: Dict[str, List[dict]] = {"patient_001": []}


def get_patient(patient_id: str) -> Optional[dict]:
    return PATIENTS.get(patient_id)


def get_caregiver(caregiver_id: str) -> Optional[dict]:
    return CAREGIVERS.get(caregiver_id)


def log_dose_event(patient_id: str, drug: str, scheduled_time: str, taken: bool) -> dict:
    entry = {
        "drug": drug,
        "scheduled_time": scheduled_time,
        "taken": taken,
        "logged_at": datetime.utcnow().isoformat(),
    }
    ADHERENCE_LOG.setdefault(patient_id, []).append(entry)
    return entry


def get_adherence_summary(patient_id: str, days: int = 1) -> List[dict]:
    cutoff = datetime.utcnow() - timedelta(days=days)
    return [
        e for e in ADHERENCE_LOG.get(patient_id, [])
        if datetime.fromisoformat(e["logged_at"]) >= cutoff
    ]
