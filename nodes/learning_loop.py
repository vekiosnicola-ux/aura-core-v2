"""Post-orchestration learning loop."""

from typing import Dict, Any
from aura_core_v2.nodes.hivemind import Hivemind, Pattern
from aura_core_v2.nodes.cro_integration import CROIntegration
from datetime import datetime
import uuid


class LearningLoop:
    """Continuous learning from orchestration outcomes."""
    
    def __init__(self):
        self.hivemind = Hivemind()
        self.cro = CROIntegration()
    
    async def learn_from_orchestration(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Extract learnings from completed orchestration."""
        learnings = []
        
        if state.get("council_votes"):
            pattern_id = self._store_council_pattern(state)
            learnings.append(f"Stored council pattern: {pattern_id}")
        
        if state.get("agent_results"):
            pattern_id = self._store_execution_pattern(state)
            learnings.append(f"Stored execution pattern: {pattern_id}")
        
        self._submit_to_cro(state)
        
        return {**state, "learnings": learnings}
    
    def _store_council_pattern(self, state: Dict[str, Any]) -> str:
        pattern = Pattern(
            id=str(uuid.uuid4()),
            pattern_type="council_decision",
            context={"deliberation_frame": state.get("deliberation_frame", {})},
            outcome={"decision": state.get("decision"), "consensus_score": state.get("consensus_score")},
            success_score=state.get("consensus_score", 0.0),
            created_at=datetime.now(),
        )
        return self.hivemind.store(pattern)
    
    def _store_execution_pattern(self, state: Dict[str, Any]) -> str:
        success = state.get("success", False)
        pattern = Pattern(
            id=str(uuid.uuid4()),
            pattern_type="execution_strategy",
            context={"execution_plan": state.get("execution_plan")},
            outcome={"success": success, "cost": state.get("cost_actual")},
            success_score=1.0 if success else 0.0,
            created_at=datetime.now(),
        )
        return self.hivemind.store(pattern)
    
    def _submit_to_cro(self, state: Dict[str, Any]):
        if state.get("council_votes"):
            self.cro.submit_pattern(
                pattern_type="council_decision",
                trigger=str(state.get("deliberation_frame", {}).get("intent", "")),
                action=state.get("decision", "unknown"),
                outcome="success" if state.get("success") else "failure",
                confidence=state.get("consensus_score", 0.0),
            )
