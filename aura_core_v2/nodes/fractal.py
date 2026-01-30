
"""Fractal decomposition for complex tasks."""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum


class DecompositionStrategy(Enum):
    """Strategies for task decomposition."""
    BY_COMPONENT = "by_component"
    BY_PHASE = "by_phase"
    BY_PARALLEL = "by_parallel"
    BY_COMPLEXITY = "by_complexity"


@dataclass
class SubTask:
    """A subtask created from fractal decomposition."""
    id: str
    parent_id: Optional[str]
    description: str
    complexity: int
    dependencies: List[str]
    estimated_duration: float
    strategy: DecompositionStrategy


class FractalDecomposer:
    """Decomposes complex tasks into manageable subtasks."""
    
    def __init__(self, max_depth: int = 3, complexity_threshold: int = 7):
        self.max_depth = max_depth
        self.complexity_threshold = complexity_threshold
        self.subtask_counter = 0
    
    async def decompose(self, task: str, complexity: int, context: Dict[str, Any], depth: int = 0) -> List[SubTask]:
        """Recursively decompose a task into subtasks."""
        if complexity <= self.complexity_threshold or depth >= self.max_depth:
            self.subtask_counter += 1
            return [SubTask(
                id=f"subtask_{self.subtask_counter}",
                parent_id=None,
                description=task,
                complexity=complexity,
                dependencies=[],
                estimated_duration=complexity * 5.0,
                strategy=DecompositionStrategy.BY_COMPLEXITY,
            )]
        
        # Simple decomposition: split into 2 parts
        subtasks = []
        for i in range(2):
            self.subtask_counter += 1
            subtasks.append(SubTask(
                id=f"subtask_{self.subtask_counter}",
                parent_id=None,
                description=f"Part {i+1} of: {task[:50]}",
                complexity=max(3, complexity // 2),
                dependencies=[],
                estimated_duration=complexity * 5.0,
                strategy=DecompositionStrategy.BY_COMPLEXITY,
            ))
        return subtasks


async def fractal_decompose_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """Fractal decomposition node for state machine."""
    decomposer = FractalDecomposer()
    
    task = state.get("user_request", "")
    complexity = state.get("complexity_score", 5)
    
    subtasks = await decomposer.decompose(task=task, complexity=complexity, context={})
    
    return {
        **state,
        "subtasks": [{"id": st.id, "description": st.description, "complexity": st.complexity} for st in subtasks],
        "decomposition_strategy": "by_complexity",
    }
