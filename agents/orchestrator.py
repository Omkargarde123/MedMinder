"""
MedMinder Orchestrator

Root multi-agent system. Wires the four specialist agents into a single
SequentialAgent pipeline for the "new prescription onboarding" flow:

    schedule_agent -> interaction_check_agent -> reminder_agent

The caregiver_agent is kept as a separate, directly-invokable agent since
it serves a different user (the caregiver) on a different trigger (a
question), rather than being part of the linear onboarding pipeline.

Run:
    python -m agents.orchestrator
"""

from google.adk.agents import SequentialAgent
from agents.schedule_agent import schedule_agent
from agents.interaction_check_agent import interaction_check_agent
from agents.reminder_agent import reminder_agent
from agents.caregiver_agent import caregiver_agent

# Pipeline for onboarding a new prescription set safely:
# 1. Build the schedule
# 2. Verify no dangerous interactions exist
# 3. Begin dispatching reminders
onboarding_pipeline = SequentialAgent(
    name="medminder_onboarding_pipeline",
    description=(
        "Builds a medication schedule, validates it for drug interactions via MCP, "
        "and activates reminders -- in that strict order, so no schedule with a "
        "flagged interaction is ever sent to a patient."
    ),
    sub_agents=[schedule_agent, interaction_check_agent, reminder_agent],
)

# Exposed separately: the caregiver-facing agent, invoked on-demand
# rather than as part of the linear pipeline above.
root_agent = onboarding_pipeline


if __name__ == "__main__":
    # Minimal manual smoke test of the pipeline wiring.
    # In practice this is run via `adk web` or `adk run` per ADK conventions.
    print("MedMinder agents loaded:")
    for agent in [schedule_agent, interaction_check_agent, reminder_agent, caregiver_agent]:
        print(f"  - {agent.name}: {agent.description}")
