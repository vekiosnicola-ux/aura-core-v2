"""Council configuration for Aura Core v2."""

from typing import TypedDict, List, Literal


class CouncilMember(TypedDict):
    """Individual council member configuration."""
    id: str
    name: str
    model: str  # e.g., "claude-opus-4", "gemini-2.5-pro"
    role: Literal["KING", "SENATE", "GENERAL", "WORKER"]
    weight: float  # Voting weight (KING=3, SENATE=2, GENERAL=2, WORKER=1.5)
    system_prompt: str
    capabilities: List[str]  # e.g., ["strategic", "coding", "analysis"]


# Default Council Configuration
DEFAULT_COUNCIL: List[CouncilMember] = [
    {
        "id": "king_opus",
        "name": "KING",
        "model": "claude-opus-4",
        "role": "KING",
        "weight": 3.0,
        "system_prompt": "You are KING, the strategic visionary. Focus on long-term implications, architectural decisions, and alignment with core objectives. Your vote carries the highest weight.",
        "capabilities": ["strategic", "architecture", "vision"],
    },
    {
        "id": "senate_gemini",
        "name": "SENATE",
        "model": "gemini-2.5-pro",
        "role": "SENATE",
        "weight": 2.0,
        "system_prompt": "You are SENATE, the diverse perspective holder. Consider multiple viewpoints, edge cases, and stakeholder impacts. Provide balanced risk assessment.",
        "capabilities": ["analysis", "risk_assessment", "diverse_perspectives"],
    },
    {
        "id": "general_sonnet",
        "name": "GENERAL",
        "model": "claude-sonnet-4",
        "role": "GENERAL",
        "weight": 2.0,
        "system_prompt": "You are GENERAL, the execution expert. Focus on implementation feasibility, resource requirements, and tactical approaches. Ensure plans are actionable.",
        "capabilities": ["execution", "implementation", "tactics"],
    },
    {
        "id": "worker_groq",
        "name": "WORKER",
        "model": "llama-3.3-70b",
        "role": "WORKER",
        "weight": 1.5,
        "system_prompt": "You are WORKER, the pragmatic doer. Focus on immediate practicality, cost efficiency, and ground-level concerns. Flag unrealistic assumptions.",
        "capabilities": ["pragmatism", "cost_efficiency", "ground_truth"],
    },
]


class CouncilConfig(TypedDict):
    """Complete council configuration."""
    members: List[CouncilMember]
    consensus_threshold: float  # Minimum consensus score (0.0-1.0)
    max_deliberation_rounds: int
    tie_breaker: str  # Member ID to break ties


DEFAULT_COUNCIL_CONFIG: CouncilConfig = {
    "members": DEFAULT_COUNCIL,
    "consensus_threshold": 0.70,
    "max_deliberation_rounds": 3,
    "tie_breaker": "king_opus",
}
