"""Failure diagnosis and recovery system."""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum
import traceback


class FailureType(Enum):
    """Types of execution failures."""
    TIMEOUT = "timeout"
    API_ERROR = "api_error"
    RATE_LIMIT = "rate_limit"
    RESOURCE_EXHAUSTED = "resource_exhausted"
    INVALID_OUTPUT = "invalid_output"
    UNEXPECTED_ERROR = "unexpected_error"
    MAX_RETRIES_EXCEEDED = "max_retries_exceeded"


@dataclass
class FailureReport:
    """Detailed failure report."""
    failure_type: FailureType
    error_message: str
    stack_trace: Optional[str]
    context: Dict[str, Any]
    recommendations: List[str]
    recoverable: bool


class FailureDiagnoser:
    """Diagnose execution failures and recommend recovery."""
    
    def diagnose(
        self,
        error: Exception,
        context: Dict[str, Any],
    ) -> FailureReport:
        """Diagnose a failure and generate report."""
        error_str = str(error).lower()
        error_type = type(error).__name__
        
        # Determine failure type
        if "timeout" in error_str or "timed out" in error_str:
            failure_type = FailureType.TIMEOUT
        elif "rate limit" in error_str or "too many requests" in error_str:
            failure_type = FailureType.RATE_LIMIT
        elif "api" in error_str or "connection" in error_str:
            failure_type = FailureType.API_ERROR
        elif "memory" in error_str or "resource" in error_str or "quota" in error_str:
            failure_type = FailureType.RESOURCE_EXHAUSTED
        elif "json" in error_str or "parse" in error_str or "invalid" in error_str:
            failure_type = FailureType.INVALID_OUTPUT
        elif "max retries" in error_str:
            failure_type = FailureType.MAX_RETRIES_EXCEEDED
        else:
            failure_type = FailureType.UNEXPECTED_ERROR
        
        # Generate recommendations based on failure type
        recommendations = self._generate_recommendations(failure_type, context)
        
        # Determine if recoverable
        recoverable = failure_type in [
            FailureType.TIMEOUT,
            FailureType.RATE_LIMIT,
            FailureType.API_ERROR,
        ]
        
        return FailureReport(
            failure_type=failure_type,
            error_message=str(error),
            stack_trace=traceback.format_exc() if error else None,
            context=context,
            recommendations=recommendations,
            recoverable=recoverable,
        )
    
    def _generate_recommendations(
        self,
        failure_type: FailureType,
        context: Dict[str, Any],
    ) -> List[str]:
        """Generate recovery recommendations."""
        recommendations = []
        
        if failure_type == FailureType.TIMEOUT:
            current_timeout = context.get("timeout", 30.0)
            recommendations.append(f"Increase timeout from {current_timeout}s to {current_timeout * 1.5}s")
            recommendations.append("Consider breaking task into smaller subtasks")
            recommendations.append("Check if task is too complex for single execution")
        
        elif failure_type == FailureType.RATE_LIMIT:
            recommendations.append("Wait before retrying (exponential backoff)")
            recommendations.append("Consider using a different model/API")
            recommendations.append("Reduce request frequency")
        
        elif failure_type == FailureType.API_ERROR:
            recommendations.append("Check API key and credentials")
            recommendations.append("Verify service status")
            recommendations.append("Try fallback model")
        
        elif failure_type == FailureType.RESOURCE_EXHAUSTED:
            recommendations.append("Reduce task complexity")
            recommendations.append("Split into smaller chunks")
            recommendations.append("Use more efficient model")
        
        elif failure_type == FailureType.INVALID_OUTPUT:
            recommendations.append("Add output validation")
            recommendations.append("Request structured output (JSON)")
            recommendations.append("Add retry with different prompt")
        
        elif failure_type == FailureType.MAX_RETRIES_EXCEEDED:
            recommendations.append("Escalate to human operator")
            recommendations.append("Log for manual review")
            recommendations.append("Consider alternative approach")
        
        else:
            recommendations.append("Log error for analysis")
            recommendations.append("Consider manual intervention")
        
        return recommendations
    
    def suggest_recovery_strategy(
        self,
        report: FailureReport,
    ) -> Dict[str, Any]:
        """Suggest a recovery strategy based on diagnosis."""
        if not report.recoverable:
            return {
                "action": "escalate",
                "reason": "Failure not recoverable automatically",
                "human_intervention_required": True,
            }
        
        strategy = {
            "action": "retry",
            "adjustments": {},
        }
        
        if report.failure_type == FailureType.TIMEOUT:
            current_timeout = report.context.get("timeout", 30.0)
            strategy["adjustments"]["timeout"] = current_timeout * 1.5
        
        elif report.failure_type == FailureType.RATE_LIMIT:
            strategy["adjustments"]["delay"] = 5.0  # 5 second delay
        
        elif report.failure_type == FailureType.API_ERROR:
            fallback_models = report.context.get("fallback_models", ["gpt-4o", "claude-sonnet"])
            retry_count = report.context.get("retry_count", 0)
            if retry_count < len(fallback_models):
                strategy["adjustments"]["model"] = fallback_models[retry_count]
        
        elif report.failure_type == FailureType.RESOURCE_EXHAUSTED:
            current_complexity = report.context.get("complexity", 1.0)
            strategy["adjustments"]["complexity"] = max(0.5, current_complexity * 0.8)
        
        return strategy


async def diagnose_failure_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """Diagnose failures in the execution pipeline."""
    agent_results = state.get("agent_results", [])
    
    if not agent_results:
        return state
    
    # Check last result for failures
    last_result = agent_results[-1]
    if last_result.get("status") == "failed" or last_result.get("error"):
        diagnoser = FailureDiagnoser()
        
        # Create exception from error string
        error_msg = last_result.get("error", "Unknown error")
        error = Exception(error_msg)
        
        context = {
            "agent_id": last_result.get("agent_id"),
            "retry_count": last_result.get("retry_count", 0),
            "timeout": state.get("execution_plan", {}).get("estimated_duration_seconds", 30.0),
        }
        
        report = diagnoser.diagnose(error, context)
        strategy = diagnoser.suggest_recovery_strategy(report)
        
        # Add diagnosis to state
        state["failure_report"] = {
            "type": report.failure_type.value,
            "message": report.error_message,
            "recommendations": report.recommendations,
            "recoverable": report.recoverable,
            "recovery_strategy": strategy,
        }
    
    return state
