"""Result synthesis for fractal decomposition."""

from typing import Dict, Any, List


class ResultSynthesizer:
    """Synthesize results from multiple subtasks."""
    
    def synthesize(self, subtask_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Combine subtask results into final output."""
        successful = [r for r in subtask_results if r.get("status") == "success"]
        failed = [r for r in subtask_results if r.get("status") != "success"]
        
        combined_output = "

".join([
            f"## {r.get('subtask_id', 'Unknown')}
{r.get('output', '')}"
            for r in successful
        ])
        
        return {
            "status": "success" if not failed else "partial_success",
            "output": combined_output,
            "successful_count": len(successful),
            "failed_count": len(failed),
            "total_count": len(subtask_results),
        }


async def synthesis_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """Synthesize subtask results."""
    synthesizer = ResultSynthesizer()
    subtask_results = state.get("subtask_results", [])
    synthesis = synthesizer.synthesize(subtask_results)
    return {**state, "synthesis": synthesis, "success": synthesis["status"] == "success"}
