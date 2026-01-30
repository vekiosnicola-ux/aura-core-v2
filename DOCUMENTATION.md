# Aura Core v2 - Complete Documentation

## Overview

Aura Core v2 is a deliberative multi-agent orchestration system built on LangGraph. It implements a three-stage pipeline for intelligent task routing and execution.

## Architecture

### Stage 1: Twins + Hermes Deliberation
- **Optimist Twin** (Gemini 2.5): Identifies opportunities and best-case scenarios
- **Skeptic Twin** (Gemini 2.5): Identifies risks and failure modes
- **Hermes** (Claude Sonnet): Synthesizes perspectives into decision frames

### Stage 2: Council Decision-Making
- **KING** (Claude Opus): Strategic vision, weight 3.0
- **SENATE** (Gemini 2.5): Diverse perspectives, weight 2.0
- **GENERAL** (Claude Sonnet): Execution expertise, weight 2.0
- **WORKER** (Groq/Llama): Pragmatic ground truth, weight 1.5

### Stage 3: Agent Execution
- Self-healing executor with retry logic
- Swarm Mail for inter-agent communication
- Hive Cells for task tracking
- Failure diagnosis and recovery

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```python
from aura_core_v2 import app
from aura_core_v2.state.schema import AuraCoreState

# Create initial state
state = AuraCoreState(
    user_request="Build a REST API",
    context={},
)

# Run orchestration
result = await app.ainvoke(state)
```

## Project Structure

```
aura-core-v2/
├── config/           # Configuration files
├── dashboard/        # Web dashboard
├── nodes/            # LangGraph nodes
│   ├── twins_hermes.py
│   ├── council.py
│   ├── executor.py
│   ├── fractal.py
│   ├── hivemind.py
│   └── ...
├── state/            # State schemas
├── tests/            # Test suites
└── utils/            # Utilities
```

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov

# Run specific test file
pytest tests/integration/test_council.py -v
```

## Success Metrics

| Metric | Target | Current |
|--------|--------|---------|
| Success Rate | >80% | TBD |
| Cost Efficiency | <$0.05 | TBD |
| Council Consensus | >70% | TBD |
| Self-Healing | >60% | TBD |
| Test Coverage | >80% | TBD |

## License

MIT License - See LICENSE file
