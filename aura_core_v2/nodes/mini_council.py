"""Mini-council for sub-decisions in fractal decomposition."""

from typing import Dict, Any, List
from aura_core_v2.config.council import CouncilMember, DEFAULT_COUNCIL
from aura_core_v2.nodes.council import Vote


class MiniCouncil:
    """Lightweight council for subtask decisions."""
    
    def __init__(self, members: List[CouncilMember] = None):
        self.members = members or DEFAULT_COUNCIL[:2]
    
    async def decide(self, subtask_description: str, parent_context: Dict[str, Any]) -> Dict[str, Any]:
        """Make decision for a subtask."""
        votes = [
            Vote(member_id=m["id"], decision="execute", confidence=0.8, reasoning="Subtask approved")
            for m in self.members
        ]
        return {"decision": "execute", "confidence": 0.8, "votes": votes}
