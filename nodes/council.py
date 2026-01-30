"""Council voting and decision-making nodes."""

from typing import List, Dict, Any, Literal
from aura_core_v2.state.schema import AuraCoreState
from aura_core_v2.config.council import (
    CouncilMember,
    CouncilConfig,
    DEFAULT_COUNCIL_CONFIG,
)


class Vote(TypedDict):
    """Individual council member vote."""
    member_id: str
    decision: Literal["route_existing", "spawn_new", "fractal_decompose", "human_required"]
    confidence: float  # 0.0-1.0
    reasoning: str


async def call_council_member(
    member: CouncilMember,
    deliberation_frame: Dict[str, Any],
) -> Vote:
    """Call a single council member for their vote."""
    # TODO: Implement actual model call
    # For now, return placeholder based on role
    
    decisions = {
        "KING": "route_existing",
        "SENATE": "route_existing", 
        "GENERAL": "spawn_new",
        "WORKER": "route_existing",
    }
    
    return {
        "member_id": member["id"],
        "decision": decisions[member["role"]],
        "confidence": 0.85,
        "reasoning": f"{member['name']} voted based on their expertise",
    }


async def council_vote(state: AuraCoreState) -> AuraCoreState:
    """Execute weighted council voting."""
    config = DEFAULT_COUNCIL_CONFIG
    deliberation_frame = state.get("deliberation_frame", {})
    
    # Collect votes from all members
    votes: List[Vote] = []
    for member in config["members"]:
        vote = await call_council_member(member, deliberation_frame)
        votes.append(vote)
    
    # Calculate weighted consensus
    decision_scores = calculate_weighted_consensus(votes, config["members"])
    
    # Select winning decision
    winning_decision = max(decision_scores, key=decision_scores.get)
    consensus_score = decision_scores[winning_decision]
    
    # Check if consensus meets threshold
    if consensus_score < config["consensus_threshold"]:
        winning_decision = "human_required"  # Escalate if no consensus
    
    # Build execution plan
    execution_plan = build_execution_plan(winning_decision, votes)
    
    return {
        **state,
        "council_votes": votes,
        "consensus_score": consensus_score,
        "decision": winning_decision,
        "execution_plan": execution_plan,
    }


def calculate_weighted_consensus(
    votes: List[Vote],
    members: List[CouncilMember],
) -> Dict[str, float]:
    """Calculate weighted consensus scores for each decision."""
    member_weights = {m["id"]: m["weight"] for m in members}
    
    scores: Dict[str, float] = {}
    total_weight = 0.0
    
    for vote in votes:
        weight = member_weights.get(vote["member_id"], 1.0)
        confidence = vote["confidence"]
        decision = vote["decision"]
        
        # Weighted score = weight * confidence
        weighted_score = weight * confidence
        scores[decision] = scores.get(decision, 0.0) + weighted_score
        total_weight += weight
    
    # Normalize to 0.0-1.0
    if total_weight > 0:
        for decision in scores:
            scores[decision] /= total_weight
    
    return scores


def build_execution_plan(
    decision: str,
    votes: List[Vote],
) -> Dict[str, Any]:
    """Build execution plan based on council decision."""
    
    plans = {
        "route_existing": {
            "primary_agent": "coder_claude",
            "supporting_agents": ["reviewer_gemini"],
            "estimated_cost": 0.003,
            "estimated_duration_seconds": 30.0,
            "fallback_strategy": "retry_with_different_model",
        },
        "spawn_new": {
            "primary_agent": "new_agent_custom",
            "supporting_agents": [],
            "estimated_cost": 0.005,
            "estimated_duration_seconds": 60.0,
            "fallback_strategy": "fallback_to_existing_agent",
        },
        "fractal_decompose": {
            "primary_agent": "planner_opus",
            "supporting_agents": ["decomposer_gemini", "synthesizer_sonnet"],
            "estimated_cost": 0.010,
            "estimated_duration_seconds": 120.0,
            "fallback_strategy": "direct_execution",
        },
        "human_required": {
            "primary_agent": "human_operator",
            "supporting_agents": [],
            "estimated_cost": 0.0,
            "estimated_duration_seconds": 0.0,
            "fallback_strategy": "escalate_to_admin",
        },
    }
    
    return plans.get(decision, plans["route_existing"])
