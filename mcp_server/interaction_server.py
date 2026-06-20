"""
MCP Server: drug-interaction-checker

Exposes a single tool, `check_drug_interactions`, over the Model Context
Protocol so any ADK agent (or any other MCP-compatible client) can query it.

In production this would call a licensed interaction API (e.g. RxNorm /
DrugBank). For the capstone, a small curated interaction table demonstrates
the integration pattern without requiring paid API keys.

Run standalone:
    python -m mcp_server.interaction_server
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("drug-interaction-checker")

# Curated, simplified interaction table for demo purposes.
# Real deployment: replace with a call to a licensed clinical API.
_KNOWN_INTERACTIONS = {
    frozenset({"warfarin", "metformin"}): {
        "severity": "low",
        "note": "No significant interaction reported; monitor routinely.",
    },
    frozenset({"warfarin", "lisinopril"}): {
        "severity": "moderate",
        "note": "May slightly increase bleeding risk; monitor INR.",
    },
    frozenset({"warfarin", "aspirin"}): {
        "severity": "high",
        "note": "Significantly increased bleeding risk. Flag for physician review.",
    },
}


@mcp.tool()
def check_drug_interactions(drugs: list[str]) -> dict:
    """
    Check a list of drug names for known pairwise interactions.

    Args:
        drugs: list of drug names (case-insensitive), e.g. ["Warfarin", "Aspirin"]

    Returns:
        dict with keys:
            - flagged: list of {pair, severity, note} for any known interaction
            - safe: bool, True if no interactions of severity 'moderate' or higher found
    """
    normalized = [d.strip().lower() for d in drugs]
    flagged = []

    for i in range(len(normalized)):
        for j in range(i + 1, len(normalized)):
            pair = frozenset({normalized[i], normalized[j]})
            if pair in _KNOWN_INTERACTIONS:
                info = _KNOWN_INTERACTIONS[pair]
                flagged.append(
                    {
                        "pair": [normalized[i], normalized[j]],
                        "severity": info["severity"],
                        "note": info["note"],
                    }
                )

    safe = all(f["severity"] not in ("moderate", "high") for f in flagged)
    return {"flagged": flagged, "safe": safe}


if __name__ == "__main__":
    mcp.run()
