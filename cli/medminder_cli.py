"""
MedMinder CLI

A lightweight "agent skill" surface: lets a developer or caregiver invoke
MedMinder agents from the command line without going through a chat UI.
This satisfies the "Agent skills (e.g. Agents CLI)" capstone concept.

Usage:
    python -m cli.medminder_cli onboard patient_001
    python -m cli.medminder_cli caregiver-summary patient_001 caregiver_001
"""

import argparse
import asyncio

from agents.schedule_agent import build_dosing_calendar
from agents.caregiver_agent import get_caregiver_adherence_view


def cmd_onboard(args):
    result = build_dosing_calendar(args.patient_id)
    print("Dosing calendar:")
    for event in result.get("calendar", []):
        print(f"  {event['time']}  {event['drug']} {event['dose_mg']}mg")
    print(
        "\nNote: full pipeline (interaction check + reminder dispatch) runs via "
        "`python -m agents.orchestrator` or the ADK web UI (`adk web`)."
    )


def cmd_caregiver_summary(args):
    result = get_caregiver_adherence_view(args.patient_id, args.caregiver_id, days=args.days)
    if "error" in result:
        print(f"Error: {result['error']}")
        return
    print(f"Adherence summary for {result['patient_first_name']} (last {args.days} day(s)):")
    print(f"  Doses logged: {result['doses_logged']}")
    print(f"  Doses missed: {result['doses_missed']}")
    for m in result["missed_details"]:
        print(f"    - Missed {m['drug']} scheduled at {m['scheduled_time']}")


def main():
    parser = argparse.ArgumentParser(prog="medminder", description="MedMinder agent CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_onboard = sub.add_parser("onboard", help="Build a dosing calendar for a patient")
    p_onboard.add_argument("patient_id")
    p_onboard.set_defaults(func=cmd_onboard)

    p_summary = sub.add_parser("caregiver-summary", help="Get a caregiver-facing adherence summary")
    p_summary.add_argument("patient_id")
    p_summary.add_argument("caregiver_id")
    p_summary.add_argument("--days", type=int, default=1)
    p_summary.set_defaults(func=cmd_caregiver_summary)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
