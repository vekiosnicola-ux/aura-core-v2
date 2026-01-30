"""Agent executor with self-healing and retry logic."""

import asyncio
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum


class ExecutionStatus(Enum):
    """Execution status states."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    RETRYING = "retrying"
    MAX_RETRIES_EXCEEDED = "max_retries_exceeded"


@dataclass
class ExecutionResult:
    """Result of agent execution."""

    status: ExecutionStatus
    output: Any
    error: Optional[str] = None
    retry_count: int = 0
    duration_seconds: float = 0.0
    cost: float = 0.0
    agent_id: str = ""


class AgentExecutor:
    """Self-healing agent executor with retry logic."""

    def __init__(
        self,
        max_retries: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential_base: float = 2.0,
    ):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.execution_history: List[ExecutionResult] = []

    async def execute(
        self,
        agent_id: str,
        task: str,
        execution_func: Callable,
        context: Optional[Dict[str, Any]] = None,
    ) -> ExecutionResult:
        """Execute with automatic retry and self-healing."""
        context = context or {}
        retry_count = 0
        last_error = None

        while retry_count <= self.max_retries:
            try:
                # Attempt execution
                start_time = asyncio.get_event_loop().time()

                result = await execution_func(task, context)

                duration = asyncio.get_event_loop().time() - start_time

                execution_result = ExecutionResult(
                    status=ExecutionStatus.SUCCESS,
                    output=result,
                    retry_count=retry_count,
                    duration_seconds=duration,
                    cost=self._estimate_cost(duration),
                    agent_id=agent_id,
                )

                self.execution_history.append(execution_result)
                return execution_result

            except Exception as e:
                last_error = str(e)
                retry_count += 1

                if retry_count > self.max_retries:
                    # Max retries exceeded
                    execution_result = ExecutionResult(
                        status=ExecutionStatus.MAX_RETRIES_EXCEEDED,
                        output=None,
                        error=last_error,
                        retry_count=retry_count - 1,
                        agent_id=agent_id,
                    )
                    self.execution_history.append(execution_result)
                    return execution_result

                # Calculate backoff delay
                delay = self._calculate_backoff(retry_count)

                # Log retry attempt
                print(
                    f"[Executor] Agent {agent_id} failed (attempt {retry_count}), retrying in {delay:.1f}s..."
                )
                print(f"[Executor] Error: {last_error}")

                # Wait before retry
                await asyncio.sleep(delay)

                # Apply self-healing adjustments
                context = self._apply_self_healing(context, last_error, retry_count)

        # Should never reach here
        return ExecutionResult(
            status=ExecutionStatus.FAILED,
            output=None,
            error="Unexpected execution path",
            retry_count=retry_count,
            agent_id=agent_id,
        )

    def _calculate_backoff(self, retry_count: int) -> float:
        """Calculate exponential backoff delay."""
        delay = self.base_delay * (self.exponential_base ** (retry_count - 1))
        return min(delay, self.max_delay)

    def _apply_self_healing(
        self,
        context: Dict[str, Any],
        error: str,
        retry_count: int,
    ) -> Dict[str, Any]:
        """Apply self-healing adjustments based on failure."""
        healed_context = context.copy()

        # Adjust timeout if timing out
        if "timeout" in error.lower():
            current_timeout = healed_context.get("timeout", 30.0)
            healed_context["timeout"] = current_timeout * 1.5
            print(
                f"[Self-Healing] Increased timeout to {healed_context['timeout']:.1f}s"
            )

        # Reduce complexity if resource issues
        if any(word in error.lower() for word in ["memory", "resource", "quota"]):
            current_complexity = healed_context.get("complexity", 1.0)
            healed_context["complexity"] = max(0.5, current_complexity * 0.8)
            print(
                f"[Self-Healing] Reduced complexity to {healed_context['complexity']:.2f}"
            )

        # Switch model if API errors
        if any(word in error.lower() for word in ["api", "rate limit", "unavailable"]):
            fallback_models = healed_context.get(
                "fallback_models", ["gpt-4o", "claude-sonnet"]
            )
            if retry_count <= len(fallback_models):
                healed_context["model"] = fallback_models[retry_count - 1]
                print(
                    f"[Self-Healing] Switched to fallback model: {healed_context['model']}"
                )

        # Add retry context
        healed_context["retry_count"] = retry_count
        healed_context["last_error"] = error

        return healed_context

    def _estimate_cost(self, duration: float) -> float:
        """Estimate execution cost based on duration."""
        # Rough estimate: $0.001 per second
        return duration * 0.001

    def get_execution_stats(self) -> Dict[str, Any]:
        """Get execution statistics."""
        if not self.execution_history:
            return {"total": 0, "success_rate": 0.0}

        total = len(self.execution_history)
        successful = sum(
            1 for r in self.execution_history if r.status == ExecutionStatus.SUCCESS
        )
        avg_retries = sum(r.retry_count for r in self.execution_history) / total

        return {
            "total": total,
            "successful": successful,
            "failed": total - successful,
            "success_rate": successful / total,
            "avg_retries": avg_retries,
            "total_cost": sum(r.cost for r in self.execution_history),
        }


async def agent_execution_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """Execute agents with self-healing."""
    executor = AgentExecutor(max_retries=3)

    execution_plan = state.get("execution_plan", {})
    primary_agent = execution_plan.get("primary_agent", "default_agent")

    # Execute primary agent
    result = await executor.execute(
        agent_id=primary_agent,
        task=state.get("user_request", ""),
        execution_func=mock_agent_execution,  # Replace with real execution
        context={"plan": execution_plan},
    )

    # Update state
    agent_results = state.get("agent_results", [])
    agent_results.append(
        {
            "agent_id": result.agent_id,
            "status": result.status.value,
            "output": result.output,
            "error": result.error,
            "retry_count": result.retry_count,
            "duration": result.duration_seconds,
            "cost": result.cost,
        }
    )

    return {
        **state,
        "agent_results": agent_results,
        "success": result.status == ExecutionStatus.SUCCESS,
        "cost_actual": result.cost,
        "duration_seconds": result.duration_seconds,
    }


async def mock_agent_execution(task: str, context: Dict[str, Any]) -> str:
    """Mock agent execution for testing."""
    await asyncio.sleep(0.1)  # Simulate work
    return f"Completed: {task[:50]}..."
