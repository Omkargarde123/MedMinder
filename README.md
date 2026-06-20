# MedMinder

**Track:** Concierge Agents
**Capstone:** AI Agents: Intensive Vibe Coding Capstone Project (Kaggle x Google)

A multi-agent system that safely manages complex medication schedules for
elderly or chronically-ill patients, keeps a family caregiver informed, and
never lets a dangerous drug-interaction reach a patient unchecked.

---

## 1. Problem

Managing multiple medications is one of the most common — and most
dangerous — daily tasks for elderly patients and the family members who
support them. Missed doses, double doses, and drug interactions caused by
an ad-hoc, paper-based schedule are a leading cause of preventable
hospitalizations. Family caregivers often want to help but don't have
visibility into adherence without invasive check-ins, and patients want
reminders without giving up their privacy or independence.

## 2. Why agents

This isn't a single LLM call — it's a pipeline of distinct responsibilities,
each needing different tools, different data access, and different
trust levels:

- A **scheduling** task (structured, deterministic)
- A **safety-validation** task (must call an authoritative interaction
  source, must be able to **block** downstream action)
- A **dispatch/logging** task (real-time, recurring)
- A **caregiver-facing** task that must respect strict access boundaries

Agents let us decompose this into specialized, auditable steps instead of
one opaque prompt — and let us enforce ordering (schedule → safety check →
dispatch) so unsafe schedules are structurally prevented from reaching a
patient.

## 3. Architecture

```
                     ┌─────────────────────┐
   New prescription  │   Schedule Agent     │
   ───────────────►  │  (builds calendar)   │
                     └──────────┬───────────┘
                                │ proposed schedule
                                ▼
                     ┌─────────────────────┐      MCP
                     │ Interaction Check    │◄────────────┐
                     │ Agent                 │             │
                     └──────────┬───────────┘   drug-interaction-checker
                                │ approved        MCP Server (FastMCP)
                                ▼
                     ┌─────────────────────┐
                     │  Reminder Agent       │───► simulated SMS/push
                     │ (dispatch + logging)  │───► adherence log (encrypted)
                     └──────────┬───────────┘
                                │ adherence data
                                ▼
                     ┌─────────────────────┐
   Caregiver query   │ Caregiver Liaison    │
   ───────────────►  │ Agent (RBAC-scoped)  │
                     └─────────────────────┘
```

`agents/orchestrator.py` wires `schedule_agent → interaction_check_agent →
reminder_agent` as a `SequentialAgent`, guaranteeing a schedule can never
skip the safety check. `caregiver_agent` is invoked separately, on-demand,
by the caregiver's question.

## 4. Course concepts demonstrated

| Concept | Where |
|---|---|
| Multi-agent system (ADK) | `agents/orchestrator.py` — `SequentialAgent` of 4 `LlmAgent`s |
| MCP Server | `mcp_server/interaction_server.py` — FastMCP server, consumed by `interaction_check_agent.py` |
| Security features | `security/access_control.py` — field encryption + RBAC; PII redaction in logs |
| Agent skills / CLI | `cli/medminder_cli.py` — command-line invocation of agent tool logic |
| Deployability | See [Deployment](#6-deployment) below |

## 5. Setup

```bash
git clone <this-repo>
cd medminder
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Set your Gemini API key for ADK agents
export GOOGLE_API_KEY="your-key-here"   # never commit this

# Run the full onboarding pipeline (schedule -> interaction check -> reminders)
python -m agents.orchestrator

# Or use the CLI directly (no LLM calls needed for these deterministic paths)
python -m cli.medminder_cli onboard patient_001
python -m cli.medminder_cli caregiver-summary patient_001 caregiver_001 --days 1

# Run the standalone MCP server (for inspection/testing)
python -m mcp_server.interaction_server
```

## 6. Deployment

Each agent and the MCP server are stateless and containerizable. Recommended
path: package as a single container, deploy to **Google Cloud Run**, with
the MCP server run as a sidecar process or separate Cloud Run service.
Secrets (Gemini API key, encryption KMS key) are injected via Secret Manager
— never committed to source, per capstone rules.

## 7. Project structure

```
medminder/
├── agents/
│   ├── schedule_agent.py
│   ├── interaction_check_agent.py
│   ├── reminder_agent.py
│   ├── caregiver_agent.py
│   └── orchestrator.py
├── mcp_server/
│   └── interaction_server.py
├── security/
│   └── access_control.py
├── data/
│   └── store.py
├── cli/
│   └── medminder_cli.py
├── requirements.txt
└── README.md
```

## 8. Limitations & next steps

- Interaction data is a small curated demo table, not a licensed clinical
  feed (RxNorm/DrugBank integration is the natural next step).
- Reminder dispatch is simulated via console output; swapping in Twilio/FCM
  is a single function change (`agents/reminder_agent.py`).
- Single-patient demo data; multi-tenant storage would move to Firestore/
  Cloud SQL with per-row encryption keys.
