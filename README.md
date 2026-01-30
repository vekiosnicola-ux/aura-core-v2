# Aura Core v2

**A deliberative AI orchestration engine powered by LangGraph**

Aura Core v2 implements a three-stage pipeline for intelligent task routing and execution:
1. **Twins + Hermes Deliberation** - Dual perspectives (Optimist/Skeptic) synthesized into decision frames
2. **Council Decision-Making** - Multi-member voting system for consensus-based routing
3. **Agent Execution** - Distributed task execution with cost tracking and learning

## Architecture Overview

### Stage 1: Twins + Hermes Deliberation
- **Optimist Twin**: Identifies opportunities, best-case scenarios, and positive pathways
- **Skeptic Twin**: Identifies risks, failure modes, and constraints
- **Hermes**: Synthesizes dual perspectives into a structured deliberation frame containing:
  - Intent extraction
  - Constraint synthesis
  - Success criteria definition
  - Council decision prompt

### Stage 2: Council Decision-Making
- **KING**: Executive authority (highest weight)
- **SENATE**: Collective wisdom (medium weight)
- **GENERAL**: Strategic execution (medium weight)
- **WORKER**: Practical implementation (lower weight)

Council produces:
- Weighted consensus score (requires >0.70 for execution)
- Routing decision: `route_existing`, `spawn_new`, `fractal_decompose`, or `human_required`
- Execution plan with cost/duration estimates

### Stage 3: Agent Execution
- Route tasks to appropriate agents based on Council decision
- Track execution status, costs, and results
- Accumulate learnings for future improvement

## Installation

### Prerequisites
- Python 3.10+
- pip or uv

### Setup

```bash
# Clone the repository
git clone <repo-url>
cd aura-core-v2

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage Example

```python
from aura_core_v2.state.schema import AuraCoreState
from aura_core_v2.nodes.twins_hermes import call_twin_optimist, call_twin_skeptic

# Initialize state
state = AuraCoreState(
    user_request="Implement a distributed caching layer for our API",
    context={"budget": 5000, "timeline": "2 weeks"},
    optimist_perspective=None,
    skeptic_perspective=None,
    deliberation_frame=None,
    # ... other fields
)

# Run Twins deliberation
optimist_result = await call_twin_optimist(state)
skeptic_result = await call_twin_skeptic(state)

# Hermes synthesizes perspectives
hermes_result = await call_hermes(state)
```

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=aura_core_v2

# Run specific test file
pytest tests/unit/test_twins_hermes.py -v

# Run async tests
pytest -v --asyncio-mode=auto
```

## Project Status

### ✅ Sprint 1: Complete
- State schema definition (AuraCoreState TypedDict)
- Twins + Hermes node implementations
- Unit tests for core nodes (69 passing tests)

### ⏳ Sprint 2-6: Pending
- Council decision-making implementation
- Agent routing and execution
- Cost tracking and learning systems
- Integration tests
- Production deployment

## Key Files

- `state/schema.py` - Complete state definition for the orchestration pipeline
- `nodes/twins_hermes.py` - Twins and Hermes node implementations
- `tests/` - Unit and integration tests

## Configuration

### Model Configuration

**Twins (Optimist & Skeptic)**
- Model: `gemini-2.5-pro-exp`
- Temperature: 0.9 (creative, exploratory)
- Max tokens: 4096

**Hermes (Synthesizer)**
- Model: `claude-sonnet-4-5`
- Temperature: 0.3 (focused, analytical)
- Max tokens: 8192

## Development

### Running in Development Mode

```bash
# Install development dependencies
pip install -r requirements.txt

# Run tests with auto-reload
pytest --watch

# Check code quality
pytest --cov=aura_core_v2 --cov-report=html
```

## Contributing

1. Create a feature branch
2. Write tests first (TDD)
3. Implement functionality
4. Ensure all tests pass
5. Submit PR with test coverage >80%

## License

MIT
