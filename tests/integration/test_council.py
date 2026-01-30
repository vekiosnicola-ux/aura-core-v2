"""Integration tests for Council voting mechanism."""

import pytest
from aura_core_v2.nodes.council import (
    council_vote,
    calculate_weighted_consensus,
    build_execution_plan,
    Vote,
)
from aura_core_v2.config.council import DEFAULT_COUNCIL


class TestWeightedConsensus:
    """Test weighted consensus calculation."""
    
    def test_unanimous_consensus(self):
        """Test when all members agree."""
        votes = [
            Vote(member_id="king_opus", decision="route_existing", confidence=0.9, reasoning="Test"),
            Vote(member_id="senate_gemini", decision="route_existing", confidence=0.85, reasoning="Test"),
            Vote(member_id="general_sonnet", decision="route_existing", confidence=0.8, reasoning="Test"),
            Vote(member_id="worker_groq", decision="route_existing", confidence=0.75, reasoning="Test"),
        ]
        
        scores = calculate_weighted_consensus(votes, DEFAULT_COUNCIL)
        
        assert scores["route_existing"] > 0.8  # High consensus
        assert len(scores) == 1  # Only one decision
    
    def test_split_consensus(self):
        """Test when members disagree."""
        votes = [
            Vote(member_id="king_opus", decision="route_existing", confidence=0.9, reasoning="Test"),
            Vote(member_id="senate_gemini", decision="spawn_new", confidence=0.85, reasoning="Test"),
            Vote(member_id="general_sonnet", decision="spawn_new", confidence=0.8, reasoning="Test"),
            Vote(member_id="worker_groq", decision="route_existing", confidence=0.75, reasoning="Test"),
        ]
        
        scores = calculate_weighted_consensus(votes, DEFAULT_COUNCIL)
        
        assert "route_existing" in scores
        assert "spawn_new" in scores
        # KING (weight 3) + WORKER (weight 1.5) vs SENATE (2) + GENERAL (2)
        assert scores["route_existing"] > scores["spawn_new"]
    
    def test_low_confidence_consensus(self):
        """Test when confidence is low."""
        votes = [
            Vote(member_id="king_opus", decision="route_existing", confidence=0.5, reasoning="Test"),
            Vote(member_id="senate_gemini", decision="route_existing", confidence=0.4, reasoning="Test"),
        ]
        
        scores = calculate_weighted_consensus(votes, DEFAULT_COUNCIL)
        
        assert scores["route_existing"] < 0.5  # Low due to confidence


class TestExecutionPlan:
    """Test execution plan building."""
    
    def test_route_existing_plan(self):
        """Test plan for route_existing decision."""
        votes = []
        plan = build_execution_plan("route_existing", votes)
        
        assert plan["primary_agent"] == "coder_claude"
        assert "reviewer_gemini" in plan["supporting_agents"]
        assert plan["estimated_cost"] > 0
    
    def test_spawn_new_plan(self):
        """Test plan for spawn_new decision."""
        votes = []
        plan = build_execution_plan("spawn_new", votes)
        
        assert plan["primary_agent"] == "new_agent_custom"
        assert plan["estimated_cost"] > 0
    
    def test_fractal_decompose_plan(self):
        """Test plan for fractal_decompose decision."""
        votes = []
        plan = build_execution_plan("fractal_decompose", votes)
        
        assert plan["primary_agent"] == "planner_opus"
        assert len(plan["supporting_agents"]) == 2
    
    def test_human_required_plan(self):
        """Test plan for human_required decision."""
        votes = []
        plan = build_execution_plan("human_required", votes)
        
        assert plan["primary_agent"] == "human_operator"
        assert plan["estimated_cost"] == 0.0


class TestCouncilVote:
    """Test full council vote node."""
    
    @pytest.mark.asyncio
    async def test_council_vote_returns_state(self):
        """Test that council_vote returns updated state."""
        from aura_core_v2.state.schema import AuraCoreState
        
        state = AuraCoreState(
            user_request="Build a REST API",
            deliberation_frame={
                "intent": "Create REST API",
                "constraints": ["Use Python"],
                "success_criteria": ["Working endpoints"],
                "council_prompt": "How to build this API?",
                "context": {},
            },
        )
        
        result = await council_vote(state)
        
        assert "council_votes" in result
        assert "consensus_score" in result
        assert "decision" in result
        assert "execution_plan" in result
        assert len(result["council_votes"]) == 4  # All 4 members voted
    
    @pytest.mark.asyncio
    async def test_consensus_score_range(self):
        """Test that consensus score is in valid range."""
        from aura_core_v2.state.schema import AuraCoreState
        
        state = AuraCoreState(
            user_request="Test",
            deliberation_frame={
                "intent": "Test",
                "constraints": ["Test"],
                "success_criteria": ["Test"],
                "council_prompt": "Test?",
                "context": {},
            },
        )
        
        result = await council_vote(state)
        
        assert 0.0 <= result["consensus_score"] <= 1.0
    
    @pytest.mark.asyncio
    async def test_decision_is_valid(self):
        """Test that decision is one of allowed values."""
        from aura_core_v2.state.schema import AuraCoreState
        
        state = AuraCoreState(
            user_request="Test",
            deliberation_frame={
                "intent": "Test",
                "constraints": ["Test"],
                "success_criteria": ["Test"],
                "council_prompt": "Test?",
                "context": {},
            },
        )
        
        result = await council_vote(state)
        
        valid_decisions = ["route_existing", "spawn_new", "fractal_decompose", "human_required"]
        assert result["decision"] in valid_decisions
