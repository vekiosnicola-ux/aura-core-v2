"""Hivemind integration for pattern storage and retrieval."""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import json
import os


@dataclass
class Pattern:
    """A learned pattern stored in Hivemind."""
    id: str
    pattern_type: str  # e.g., "council_decision", "execution_strategy"
    context: Dict[str, Any]
    outcome: Dict[str, Any]
    success_score: float  # 0.0-1.0
    created_at: datetime
    usage_count: int = 0
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class Hivemind:
    """Pattern storage and retrieval system."""
    
    def __init__(self, storage_dir: str = ".hive/patterns"):
        self.storage_dir = storage_dir
        self.cache: Dict[str, Pattern] = {}
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Ensure storage directories exist."""
        os.makedirs(self.storage_dir, exist_ok=True)
    
    def store(self, pattern: Pattern) -> str:
        """Store a pattern in Hivemind."""
        # Save to disk
        pattern_path = f"{self.storage_dir}/{pattern.id}.json"
        with open(pattern_path, "w") as f:
            json.dump(self._pattern_to_dict(pattern), f, indent=2)
        
        # Update cache
        self.cache[pattern.id] = pattern
        
        return pattern.id
    
    def retrieve(self, pattern_id: str) -> Optional[Pattern]:
        """Retrieve a pattern by ID."""
        # Check cache first
        if pattern_id in self.cache:
            return self.cache[pattern_id]
        
        # Load from disk
        pattern_path = f"{self.storage_dir}/{pattern_id}.json"
        if os.path.exists(pattern_path):
            with open(pattern_path, "r") as f:
                data = json.load(f)
                pattern = self._dict_to_pattern(data)
                self.cache[pattern_id] = pattern
                return pattern
        
        return None
    
    def find(
        self,
        pattern_type: Optional[str] = None,
        query: Optional[str] = None,
        min_success_score: float = 0.0,
        limit: int = 10,
    ) -> List[Pattern]:
        """Find patterns matching criteria."""
        patterns = []
        
        # Load all patterns
        for filename in os.listdir(self.storage_dir):
            if not filename.endswith(".json"):
                continue
            
            with open(f"{self.storage_dir}/{filename}", "r") as f:
                data = json.load(f)
                pattern = self._dict_to_pattern(data)
                
                # Apply filters
                if pattern_type and pattern.pattern_type != pattern_type:
                    continue
                if pattern.success_score < min_success_score:
                    continue
                if query and query.lower() not in str(pattern.context).lower():
                    continue
                
                patterns.append(pattern)
        
        # Sort by success score (descending) and usage count
        patterns.sort(key=lambda p: (p.success_score, p.usage_count), reverse=True)
        
        return patterns[:limit]
    
    def update_usage(self, pattern_id: str):
        """Increment usage count for a pattern."""
        pattern = self.retrieve(pattern_id)
        if pattern:
            pattern.usage_count += 1
            self.store(pattern)
    
    def _pattern_to_dict(self, pattern: Pattern) -> Dict[str, Any]:
        """Convert pattern to dictionary."""
        return {
            "id": pattern.id,
            "pattern_type": pattern.pattern_type,
            "context": pattern.context,
            "outcome": pattern.outcome,
            "success_score": pattern.success_score,
            "created_at": pattern.created_at.isoformat(),
            "usage_count": pattern.usage_count,
            "metadata": pattern.metadata,
        }
    
    def _dict_to_pattern(self, data: Dict[str, Any]) -> Pattern:
        """Convert dictionary to pattern."""
        return Pattern(
            id=data["id"],
            pattern_type=data["pattern_type"],
            context=data["context"],
            outcome=data["outcome"],
            success_score=data["success_score"],
            created_at=datetime.fromisoformat(data["created_at"]),
            usage_count=data.get("usage_count", 0),
            metadata=data.get("metadata", {}),
        )
    
    def get_stats(self) -> Dict[str, Any]:
        """Get Hivemind statistics."""
        patterns = []
        for filename in os.listdir(self.storage_dir):
            if filename.endswith(".json"):
                with open(f"{self.storage_dir}/{filename}", "r") as f:
                    patterns.append(json.load(f))
        
        if not patterns:
            return {"total_patterns": 0, "avg_success_score": 0}
        
        total = len(patterns)
        avg_score = sum(p["success_score"] for p in patterns) / total
        
        by_type = {}
        for p in patterns:
            pt = p["pattern_type"]
            by_type[pt] = by_type.get(pt, 0) + 1
        
        return {
            "total_patterns": total,
            "avg_success_score": avg_score,
            "by_type": by_type,
        }
