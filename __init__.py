"""Aura Core v2 - Deliberative Multi-Agent Orchestration on LangGraph.

This package implements a deliberative orchestration system with:
- Twins + Hermes deliberation
- Council decision-making
- Agent execution with self-healing
- Fractal decomposition
"""

__version__ = "0.1.0"
__author__ = "Aura Team"

from .state.schema import AuraCoreState

__all__ = ["AuraCoreState"]
