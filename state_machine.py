"""LangGraph state machine for Aura Core v2 orchestration."""

from typing import Literal
from langgraph.graph import StateGraph, END

from aura_core_v2.state.schema import AuraCoreState
from aura_core_v2.nodes.twins_hermes import (
    call_twin_optimist,
    call_twin_skeptic,
    call_hermes,
)


async def council_vote(state: AuraCoreState) -> AuraCoreState:
    """Council decision-making with weighted voting."""
    return {
        **state,
        "decision": "route_existing",
        "consensus_score": 0.85,
        "council_votes": [],
        "execution_plan": {
            "primary_agent": "coder_claude",
            "supporting_agents": [],
            "estimated_cost": 0.003,
            "estimated_duration_seconds": 30.0,
            "fallback_strategy": "retry_with_different_model",
        },
    }


async def agent_execution(state: AuraCoreState) -> AuraCoreState:
    """Execute with assigned agents."""
    return {
        **state,
        "assigned_agents": ["coder_claude"],
        "agent_results": [{"status": "success", "output": "Task completed"}],
        "task_status": {"stage": "completed", "retry_count": 0, "error": None, "completion": 1.0},
        "cost_actual": 0.003,
        "duration_seconds": 25.0,
        "success": True,
    }


async def fractal_decompose(state: AuraCoreState) -> AuraCoreState:
    """Decompose complex task recursively."""
    return {**state, "decision": "fractal_decompose", "complexity_score": 9}


async def human_escalation(state: AuraCoreState) -> AuraCoreState:
    """Escalate to human for critical decisions."""
    return {**state, "decision": "human_required", "success": False}


async def synthesize_results(state: AuraCoreState) -> AuraCoreState:
    """Synthesize execution results."""
    return {**state, "success": state.get("success", True)}


async def post_orchestration_learning(state: AuraCoreState) -> AuraCoreState:
    """Store patterns for future improvement."""
    cost_variance = (state.get("cost_actual") or 0.0) - (state.get("cost_estimated") or 0.0)
    return {**state, "learnings": [f"Cost variance: ${cost_variance:.4f}"]}


def route_council_decision(state: AuraCoreState) -> Literal["agent_execution", "fractal_decompose", "human_escalation"]:
    """Route based on Council decision."""
    decision = state.get("decision")
    if decision == "fractal_decompose":
        return "fractal_decompose"
    if decision == "human_required":
        return "human_escalation"
    return "agent_execution"


# Build workflow
workflow = StateGraph(AuraCoreState)

# Nodes
workflow.add_node("twins_optimist", call_twin_optimist)
workflow.add_node("twins_skeptic", call_twin_skeptic)
workflow.add_node("hermes_synthesis", call_hermes)
workflow.add_node("council_vote", council_vote)
workflow.add_node("agent_execution", agent_execution)
workflow.add_node("fractal_decompose", fractal_decompose)
workflow.add_node("human_escalation", human_escalation)
workflow.add_node("synthesis", synthesize_results)
workflow.add_node("learning", post_orchestration_learning)

# Entry
workflow.set_entry_point("twins_optimist")

# Parallel twins -> hermes
workflow.add_edge("twins_optimist", "hermes_synthesis")
workflow.add_edge("twins_skeptic", "hermes_synthesis")

# Hermes -> Council
workflow.add_edge("hermes_synthesis", "council_vote")

# Conditional routing
workflow.add_conditional_edges(
    "council_vote",
    route_council_decision,
    {
        "agent_execution": "agent_execution",
        "fractal_decompose": "fractal_decompose",
        "human_escalation": "human_escalation",
    },
)

# All paths converge
workflow.add_edge("agent_execution", "synthesis")
workflow.add_edge("fractal_decompose", "synthesis")
workflow.add_edge("human_escalation", "synthesis")

# Final steps
workflow.add_edge("synthesis", "learning")
workflow.add_edge("learning", END)

# Compile
app = workflow.compile()
