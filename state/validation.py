"""Decision schema validation for Aura Core v2."""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field, validator


class VoteSchema(BaseModel):
    """Schema for individual council votes."""
    member_id: str = Field(..., description="Unique identifier for council member")
    decision: str = Field(..., pattern="^(route_existing|spawn_new|fractal_decompose|human_required)$")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score 0.0-1.0")
    reasoning: str = Field(..., min_length=10, description="Reasoning for vote")


class ExecutionPlanSchema(BaseModel):
    """Schema for execution plans."""
    primary_agent: str = Field(..., min_length=1)
    supporting_agents: List[str] = Field(default_factory=list)
    estimated_cost: float = Field(..., ge=0.0)
    estimated_duration_seconds: float = Field(..., ge=0.0)
    fallback_strategy: str = Field(..., min_length=1)


class CouncilDecisionSchema(BaseModel):
    """Schema for council decision output."""
    council_votes: List[VoteSchema]
    consensus_score: float = Field(..., ge=0.0, le=1.0)
    decision: str = Field(..., pattern="^(route_existing|spawn_new|fractal_decompose|human_required)$")
    execution_plan: ExecutionPlanSchema
    
    @validator("consensus_score")
    def validate_consensus_threshold(cls, v):
        """Warn if consensus is below threshold."""
        if v < 0.70:
            raise ValueError(f"Consensus score {v} below threshold 0.70")
        return v


class DeliberationFrameSchema(BaseModel):
    """Schema for Hermes deliberation frame."""
    intent: str = Field(..., min_length=10)
    constraints: List[str] = Field(..., min_items=1)
    success_criteria: List[str] = Field(..., min_items=1)
    council_prompt: str = Field(..., min_length=20)
    context: Dict[str, Any] = Field(default_factory=dict)


class AuraCoreStateSchema(BaseModel):
    """Complete state validation schema."""
    user_request: str = Field(..., min_length=1)
    context: Dict[str, Any] = Field(default_factory=dict)
    
    # Twins + Hermes stage
    optimist_perspective: Optional[str] = None
    skeptic_perspective: Optional[str] = None
    deliberation_frame: Optional[DeliberationFrameSchema] = None
    complexity_score: Optional[int] = Field(None, ge=1, le=10)
    
    # Council stage
    council_votes: Optional[List[VoteSchema]] = None
    consensus_score: Optional[float] = Field(None, ge=0.0, le=1.0)
    execution_plan: Optional[ExecutionPlanSchema] = None
    decision: Optional[str] = None
    
    # Execution stage
    assigned_agents: Optional[List[str]] = None
    agent_results: Optional[List[Dict[str, Any]]] = None
    task_status: Optional[Dict[str, Any]] = None
    
    # Meta
    cost_estimated: Optional[float] = Field(None, ge=0.0)
    cost_actual: Optional[float] = Field(None, ge=0.0)
    duration_seconds: Optional[float] = Field(None, ge=0.0)
    success: Optional[bool] = None
    learnings: Optional[List[str]] = None
    orchestration_id: Optional[str] = None


def validate_council_decision(decision_data: Dict[str, Any]) -> bool:
    """Validate council decision output."""
    try:
        CouncilDecisionSchema(**decision_data)
        return True
    except Exception as e:
        print(f"Validation error: {e}")
        return False


def validate_deliberation_frame(frame_data: Dict[str, Any]) -> bool:
    """Validate Hermes deliberation frame."""
    try:
        DeliberationFrameSchema(**frame_data)
        return True
    except Exception as e:
        print(f"Validation error: {e}")
        return False
