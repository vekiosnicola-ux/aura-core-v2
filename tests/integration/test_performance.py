"""Performance regression tests."""

import pytest
import time
from aura_core_v2.nodes.executor import AgentExecutor
from aura_core_v2.nodes.council import council_vote
from aura_core_v2.state.schema import AuraCoreState


class TestPerformanceRegression:
    """Test for performance regressions."""
    
    @pytest.mark.asyncio
    async def test_council_vote_performance(self):
        """Council voting should complete within 1 second."""
        state = AuraCoreState(
            user_request="Test task",
            deliberation_frame={
                "intent": "Test",
                "constraints": [],
                "success_criteria": [],
                "council_prompt": "Test?",
            },
        )
        
        start = time.time()
        result = await council_vote(state)
        duration = time.time() - start
        
        assert duration < 1.0, f"Council vote took {duration:.2f}s, expected < 1s"
    
    @pytest.mark.asyncio
    async def test_executor_retry_performance(self):
        """Executor retries should not exceed max delay."""
        executor = AgentExecutor(max_retries=2, base_delay=0.1)
        
        async def failing_func(task, context):
            raise Exception("Test failure")
        
        start = time.time()
        result = await executor.execute("test", "task", failing_func)
        duration = time.time() - start
        
        # 2 retries with 0.1s and 0.2s delays = ~0.3s + overhead
        assert duration < 2.0, f"Retries took {duration:.2f}s, expected < 2s"
        assert result.retry_count == 2


class TestResourceEfficiency:
    """Test resource efficiency metrics."""
    
    def test_cost_tracking(self):
        """Verify cost tracking is accurate."""
        executor = AgentExecutor()
        cost = executor._estimate_cost(10.0)  # 10 seconds
        
        assert cost == 0.01  # /bin/zsh.001 per second
    
    def test_execution_stats(self):
        """Verify execution stats calculation."""
        executor = AgentExecutor()
        stats = executor.get_execution_stats()
        
        assert stats["total"] == 0
        assert stats["success_rate"] == 0.0
