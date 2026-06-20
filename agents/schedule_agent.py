"""
ScheduleAgent

Responsibility: take a patient's raw prescription list and produce a
structured daily dosing calendar. This is the entry point of the pipeline --
its output feeds the InteractionCheckAgent before anything is committed.
"""

from google.adk.agents import LlmAgent
from data.store import get_patient


def build_dosing_calendar(patient_id: str) -> dict:
    """
    Tool function: builds a flat list of {drug, dose_mg, time} dosing events
    for the given patient from their stored prescriptions.
    """
    patient = get_patient(patient_id)
    if not patient:
        return {"error": f"No patient record found for id={patient_id}"}

    calendar = []
    for rx in patient["prescriptions"]:
        for t in rx["times"]:
            calendar.append({"drug": rx["drug"], "dose_mg": rx["dose_mg"], "time": t})

    calendar.sort(key=lambda e: e["time"])
    return {"patient_id": patient_id, "calendar": calendar}


schedule_agent = LlmAgent(
    name="schedule_agent",
    model="gemini-2.5-flash",
    description="Builds a structured daily medication schedule from a patient's prescriptions.",
    instruction=(
        "You are the Schedule Agent in a medication-management multi-agent system. "
        "Given a patient_id, call `build_dosing_calendar` to retrieve their prescriptions "
        "and produce a clear daily dosing calendar. Do not invent drugs or doses that are "
        "not present in the tool output. Pass the resulting drug list onward so it can be "
        "checked for interactions before being finalized."
    ),
    tools=[build_dosing_calendar],
)
