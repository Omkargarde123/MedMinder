"""
CaregiverLiaisonAgent

Responsibility: the only agent a family caregiver talks to directly. It
answers adherence questions ("did Mom take her meds today?") using ONLY the
fields the caregiver role is permitted to see (security.access_control RBAC),
and never exposes raw clinical detail like dosage or full prescription lists.
"""

from google.adk.agents import LlmAgent
from data.store import get_adherence_summary, get_patient, get_caregiver
from security.access_control import authorize, Role, AccessDeniedError, redact_for_logging


def get_caregiver_adherence_view(patient_id: str, caregiver_id: str, days: int = 1) -> dict:
    """
    Tool function: returns an adherence summary scoped to caregiver permissions.
    Raises/returns an error if the caregiver is not linked to this patient,
    or if the request would require fields outside the caregiver role's access.
    """
    patient = get_patient(patient_id)
    caregiver = get_caregiver(caregiver_id)

    if not patient or not caregiver:
        return {"error": "Unknown patient or caregiver id."}

    if patient.get("caregiver_id") != caregiver_id:
        return {"error": "This caregiver is not authorized for this patient record."}

    try:
        authorize(Role.CAREGIVER, {"adherence_summary"})
    except AccessDeniedError as e:
        return {"error": str(e)}

    events = get_adherence_summary(patient_id, days=days)
    missed = [e for e in events if not e["taken"]]

    # Audit-log the access with PII redacted, per security policy.
    print("[AUDIT]", redact_for_logging({"name": patient["name"], "action": "caregiver_view"}))

    return {
        "patient_first_name": patient["name"].split()[0],  # minimal info exposure
        "doses_logged": len(events),
        "doses_missed": len(missed),
        "missed_details": missed,
    }


caregiver_agent = LlmAgent(
    name="caregiver_liaison_agent",
    model="gemini-2.5-flash",
    description="Answers caregiver questions about a patient's medication adherence, respecting RBAC.",
    instruction=(
        "You are the Caregiver Liaison Agent. You ONLY ever speak to a family caregiver, never "
        "the patient directly. When asked about adherence, call `get_caregiver_adherence_view`. "
        "Never reveal full prescription details, exact dosages, or diagnoses -- only adherence "
        "status. If the tool returns an error about authorization, relay that politely and stop."
    ),
    tools=[get_caregiver_adherence_view],
)
