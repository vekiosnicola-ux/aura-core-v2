"""CRO (Constant Refinement Orchestrator) integration."""

from typing import Dict, Any, List
from dataclasses import dataclass
from datetime import datetime
import json
import os


@dataclass
class LearningPattern:
    """Pattern for CRO learning system."""

    timestamp: str
    pattern_type: str
    trigger: str
    action: str
    outcome: str
    confidence: float
    metadata: Dict[str, Any]


class CROIntegration:
    """Integration with CRO daemon for pattern learning."""

    def __init__(self, patterns_file: str = ".cro/learning_patterns.jsonl"):
        self.patterns_file = patterns_file
        self._ensure_directories()

    def _ensure_directories(self):
        """Ensure CRO directories exist."""
        os.makedirs(os.path.dirname(self.patterns_file), exist_ok=True)

    def submit_pattern(
        self,
        pattern_type: str,
        trigger: str,
        action: str,
        outcome: str,
        confidence: float,
        metadata: Dict[str, Any] = None,
    ) -> bool:
        """Submit a learning pattern to CRO."""
        pattern = {
            "timestamp": datetime.now().isoformat(),
            "pattern_type": pattern_type,
            "trigger": trigger,
            "action": action,
            "outcome": outcome,
            "confidence": confidence,
            "metadata": metadata or {},
        }

        with open(self.patterns_file, "a") as f:
            f.write(json.dumps(pattern) + "\n")

        return True

    def get_recent_patterns(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get recent learning patterns."""
        if not os.path.exists(self.patterns_file):
            return []

        patterns = []
        with open(self.patterns_file, "r") as f:
            for line in f:
                if line.strip():
                    patterns.append(json.loads(line))

        return patterns[-limit:]
