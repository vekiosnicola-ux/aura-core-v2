"""Aura Core v2 - Deliberative Multi-Agent Orchestration on LangGraph."""

__version__ = "0.1.0"
__author__ = "Aura Team"

from .state.schema import AuraCoreState
from .state_machine import app

__all__ = ["AuraCoreState", "app"]
