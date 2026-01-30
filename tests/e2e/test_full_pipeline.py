"""End-to-end tests for full Aura Core v2 pipeline."""

import pytest
import asyncio
from aura_core_v2.state.schema import AuraCoreState
from aura_core_v2.nodes.twins_hermes import call_twin_optimist, call_twin_skeptic, call_hermes
from aura_core_v2.nodes.council import council_vote
from aura_core_v2.nodes.executor import agent_execution_node


class TestFullPipeline:
    """Test complete orchestration pipeline."""
    
    @pytest.mark.asyncio
    async def test_simple_task_pipeline(self):
        """Test full pipeline with simple task."""
        # Initial state
        state = AuraCoreState(
            user_request="Create a simple Python function",
            context={},
        )
        
        # Stage 1: Twins deliberation
        optimist_result = await call_twin_optimist(state)
        state["optimist_perspective"] = optimist_result["optimist_perspective"]
        
        skeptic_result = await call_twin_skeptic(state)
        state["skeptic_perspective"] = skeptic_result["skeptic_perspective"]
        
        hermes_result = await call_hermes(state)
        state["deliberation_frame"] = hermes_result["deliberation_frame"]
        
        # Stage 2: Council voting
        state = await council_vote(state)
        
        assert "council_votes" in state
        assert "consensus_score" in state
        assert "decision" in state
        assert "execution_plan" in state
        
        # Stage 3: Execution
        state = await agent_execution_node(state)
        
        assert "agent_results" in state
        assert len(state["agent_results"]) > 0
        assert "success" in state
    
    @pytest.mark.asyncio
    async def test_pipeline_with_complex_task(self):
        """Test pipeline with complex task requiring fractal decomposition."""
        state = AuraCoreState(
            user_request="Build a complete e-commerce platform with payment integration",
            context={},
        )
        
        # Twins deliberation
        optimist_result = await call_twin_optimist(state)
        state["optimist_perspective"] = optimist_result["optimist_perspective"]
        
        skeptic_result = await call_twin_skeptic(state)
        state["skeptic_perspective"] = skeptic_result["skeptic_perspective"]
        
        hermes_result = await call_hermes(state)
        state["deliberation_frame"] = hermes_result["deliberation_frame"]
        
        # Council should recognize complexity
        state = await council_vote(state)
        
        # Verify execution plan exists
        assert state["execution_plan"] is not None
        assert "primary_agent" in state["execution_plan"]
    
    @pytest.mark.asyncio
    async def test_pipeline_state_transitions(self):
        """Test that state transitions properly through all stages."""
        state = AuraCoreState(
            user_request="Refactor a React component",
            context={},
        )
        
        # Track state keys at each stage
        initial_keys = set(state.keys())
        
        # After Twins
        optimist_result = await call_twin_optimist(state)
        state["optimist_perspective"] = optimist_result["optimist_perspective"]
        skeptic_result = await call_twin_skeptic(state)
        state["skeptic_perspective"] = skeptic_result["skeptic_perspective"]
        
        twins_keys = set(state.keys())
        assert "optimist_perspective" in twins_keys
        assert "skeptic_perspective" in twins_keys
        
        # After Hermes
        hermes_result = await call_hermes(state)
        state["deliberation_frame"] = hermes_result["deliberation_frame"]
        
        hermes_keys = set(state.keys())
        assert "deliberation_frame" in hermes_keys
        
        # After Council
        state = await council_vote(state)
        
        council_keys = set(state.keys())
        assert "council_votes" in council_keys
        assert "decision" in council_keys
        
        # After Execution
        state = await agent_execution_node(state)
        
        execution_keys = set(state.keys())
        assert "agent_results" in execution_keys
        assert "success" in execution_keys


class TestErrorHandling:
    """Test error handling in pipeline."""
    
    @pytest.mark.asyncio
    async def test_pipeline_handles_empty_request(self):
        """Test pipeline handles empty user request gracefully."""
        state = AuraCoreState(
            user_request="",
            context={},
        )
        
        # Should not crash
        optimist_result = await call_twin_optimist(state)
        assert "optimist_perspective" in optimist_result
    
    @pytest.mark.asyncio
    async def test_pipeline_with_missing_context(self):
        """Test pipeline works with minimal context."""
        state = AuraCoreState(
            user_request="Simple task",
            context={},
        )
        
        # Run through pipeline
        state["optimist_perspective"] = (await call_twin_optimist(state))["optimist_perspective"]
        state["skeptic_perspective"] = (await call_twin_skeptic(state))["skeptic_perspective"]
        state["deliberation_frame"] = (await call_hermes(state))["deliberation_frame"]
        state = await council_vote(state)
        state = await agent_execution_node(state)
        
        # Should complete without errors
        assert "agent_results" in state


class TestIntegration:
    """Integration tests for component interactions."""
    
    @pytest.mark.asyncio
    async def test_twins_produce_different_perspectives(self):
        """Test that optimist and skeptic produce different outputs."""
        state = AuraCoreState(
            user_request="Implement a new feature",
            context={},
        )
        
        optimist_result = await call_twin_optimist(state)
        skeptic_result = await call_twin_skeptic(state)
        
        # Both should return perspectives
        assert "optimist_perspective" in optimist_result
        assert "skeptic_perspective" in skeptic_result
        
        # Perspectives should be different (placeholder check)
        assert optimist_result["optimist_perspective"] != skeptic_result["skeptic_perspective"]
    
    @pytest.mark.asyncio
    async def test_hermes_synthesizes_both_perspectives(self):
        """Test that Hermes uses both twin perspectives."""
        state = AuraCoreState(
            user_request="Design a database schema",
            context={},
        )
        
        # Get twin perspectives
        state["optimist_perspective"] = (await call_twin_optimist(state))["optimist_perspective"]
        state["skeptic_perspective"] = (await call_twin_skeptic(state))["skeptic_perspective"]
        
        # Hermes should synthesize
        hermes_result = await call_hermes(state)
        
        assert "deliberation_frame" in hermes_result
        frame = hermes_result["deliberation_frame"]
        assert "intent" in frame
        assert "constraints" in frame
        assert "success_criteria" in frame
