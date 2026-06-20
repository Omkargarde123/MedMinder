"""
InteractionCheckAgent

Responsibility: before any dosing calendar is committed, this agent calls
the `drug-interaction-checker` MCP server tool and blocks / flags any
schedule containing a moderate-or-higher severity interaction.

This is the agent that demonstrates MCP Server integration for the capstone.
"""

from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import MCPToolset, StdioServerParameters


# Connect to the local MCP server defined in mcp_server/interaction_server.py.
# In a deployed setting, this would point at a remote MCP endpoint instead
# of a local stdio subprocess.
interaction_toolset = MCPToolset(
    connection_params=StdioServerParameters(
        command="python",
        args=["-m", "mcp_server.interaction_server"],
    )
)

interaction_check_agent = LlmAgent(
    name="interaction_check_agent",
    model="gemini-2.5-flash",
    description="Validates a proposed medication schedule against known drug interactions via MCP.",
    instruction=(
        "You are the Interaction Check Agent. You receive a list of drug names from the "
        "Schedule Agent's proposed calendar. Call the `check_drug_interactions` MCP tool "
        "with that list. If the result has `safe: false`, clearly summarize every flagged "
        "pair and its severity, and state that the schedule must be reviewed by a clinician "
        "before activation. If `safe: true`, approve the schedule for the Reminder Agent."
    ),
    tools=[interaction_toolset],
)
