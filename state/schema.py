"""State schema for Aura Core v2 LangGraph state machine.

Defines the TypedDict state that flows through the LangGraph workflow:
- Stage 1: Twins + Hermes deliberation
- Stage 2: Council decision-making
- Stage 3: Agent execution
- Meta: Tracking and learning
"""

from typing import TypedDict, Annotated, Literal, List, Dict, Any, Optional
import operator


class AuraCoreState(TypedDict):
    """Complete state for Aura Core v2 deliberative orchestration.

    This state flows through the LangGraph workflow, accumulating
    information at each stage until completion.
    """

    # ==========================================================================
    # Input Stage
    # ==========================================================================
    user_request: str
    """The original user request/prompt."""

    context: Dict[str, Any]
    """Additional context (files, history, preferences)."""

    # ==========================================================================
    # Stage 1: Twins + Hermes Deliberation
    # ==========================================================================
    optimist_perspective: Optional[str]
    """Optimist Twin's analysis (opportunities, best-case scenarios)."""

    skeptic_perspective: Optional[str]
    """Skeptic Twin's analysis (risks, failure modes, constraints)."""

    deliberation_frame: Optional[Dict[str, Any]]
    """Hermes synthesis containing:
    - intent: What the user really wants
    - constraints: Time, cost, quality, risk tolerance
    - success_criteria: Measurable outcomes
    - council_prompt: Clear question for Council
    - context: complexity_score, estimated_cost_range, time_sensitivity
    """

    complexity_score: Optional[int]
    """Complexity rating 1-10 (from Hermes analysis)."""

    # ==========================================================================
    # Stage 2: Council Decision-Making
    # ==========================================================================
    council_votes: Optional[List[Dict[str, Any]]]
    """Individual votes from Council members (KING, SENATE, GENERAL, WORKER)."""

    consensus_score: Optional[float]
    """Weighted consensus score 0.0-1.0 (requires >0.70 for execution)."""

    execution_plan: Optional[Dict[str, Any]]
    """Plan containing:
    - primary_agent: Main agent to execute
    - supporting_agents: Additional agents needed
    - estimated_cost: Predicted cost in $
    - estimated_duration_seconds: Predicted time
    - fallback_strategy: What to do if primary fails
    """

    decision: Optional[
        Literal["route_existing", "spawn_new", "fractal_decompose", "human_required"]
    ]
    """Council decision on how to proceed."""

    # ==========================================================================
    # Stage 3: Agent Execution
    # ==========================================================================
    assigned_agents: Optional[List[str]]
    """List of agent IDs assigned to execute the plan."""

    agent_results: Annotated[List[Dict[str, Any]], operator.add]
    """Append-only list of results from each agent (uses operator.add for accumulation)."""

    task_status: Optional[Dict[str, Any]]
    """Current execution status:
    - stage: current execution stage
    - retry_count: number of retries attempted
    - error: any error message
    - completion: 0.0-1.0 progress
    """

    # ==========================================================================
    # Meta: Tracking and Learning
    # ==========================================================================
    cost_estimated: Optional[float]
    """Estimated cost from Council planning ($)."""

    cost_actual: Optional[float]
    """Actual cost after execution ($)."""

    duration_seconds: Optional[float]
    """Total execution time."""

    success: Optional[bool]
    """Whether the orchestration succeeded."""

    learnings: Optional[List[str]]
    """Patterns and insights for future improvement."""

    orchestration_id: Optional[str]
    """Unique identifier for this orchestration run."""


# ==========================================================================
# Helper Types
# ==========================================================================


class Vote(TypedDict):
    """Individual Council member vote."""

    member: Literal["KING", "SENATE", "GENERAL", "WORKER"]
    decision: str
    confidence: float  # 0.0-1.0
    reasoning: str


class DeliberationFrame(TypedDict):
    """Structured output from Hermes synthesis."""

    intent: str
    constraints: List[str]
    success_criteria: List[str]
    council_prompt: str
    context: Dict[str, Any]


class ExecutionPlan(TypedDict):
    """Structured execution plan from Council."""

    primary_agent: str
    supporting_agents: List[str]
    estimated_cost: float
    estimated_duration_seconds: float
    fallback_strategy: str


class TaskStatus(TypedDict):
    """Current execution status."""

    stage: str
    retry_count: int
    error: Optional[str]
    completion: float  # 0.0-1.0
