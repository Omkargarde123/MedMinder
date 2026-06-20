"""
ReminderAgent

Responsibility: dispatch dose reminders at scheduled times, record whether
the patient confirmed taking the dose, and escalate to the Caregiver
Liaison Agent if a dose is missed beyond a grace window.

For the capstone demo, "sending" a reminder is simulated via console/log
output rather than a real SMS provider -- the integration point for a real
provider (e.g. Twilio) is marked clearly below.
"""

from google.adk.agents import LlmAgent
from data.store import log_dose_event, get_patient


def dispatch_reminder(patient_id: str, drug: str, scheduled_time: str) -> dict:
    """
    Tool function: simulates sending a reminder notification to the patient.
    Replace the print() below with a real SMS/push provider call in production.
    """
    patient = get_patient(patient_id)
    if not patient:
        return {"error": f"No patient record found for id={patient_id}"}

    # --- Real-provider integration point ---
    # e.g. twilio_client.messages.create(to=patient["phone"], body=f"Time for {drug}")
    print(f"[REMINDER] {patient['name']}: time to take {drug} ({scheduled_time})")

    return {"status": "sent", "drug": drug, "scheduled_time": scheduled_time}


def confirm_dose(patient_id: str, drug: str, scheduled_time: str, taken: bool) -> dict:
    """Tool function: logs whether the patient confirmed taking a dose."""
    entry = log_dose_event(patient_id, drug, scheduled_time, taken)
    return entry


reminder_agent = LlmAgent(
    name="reminder_agent",
    model="gemini-2.5-flash",
    description="Dispatches medication reminders and records adherence confirmations.",
    instruction=(
        "You are the Reminder Agent. For each approved dosing event, call `dispatch_reminder` "
        "to notify the patient. When the patient responds confirming or denying they took the "
        "dose, call `confirm_dose` to log it. If a dose is marked NOT taken, clearly state that "
        "this must be escalated to the Caregiver Liaison Agent."
    ),
    tools=[dispatch_reminder, confirm_dose],
)
