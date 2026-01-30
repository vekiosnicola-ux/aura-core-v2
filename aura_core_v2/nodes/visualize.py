"""Visualization tool for fractal execution."""

from typing import Dict, Any, List


def visualize_fractal_tree(subtasks: List[Dict[str, Any]], indent: int = 0) -> str:
    """Create ASCII tree visualization of fractal decomposition."""
    lines = []
    for i, subtask in enumerate(subtasks):
        prefix = "  " * indent
        connector = "└── " if i == len(subtasks) - 1 else "├── "
        lines.append(f"{prefix}{connector}{subtask['id']}: {subtask['description'][:40]}...")
    return "
".join(lines)


def generate_execution_report(state: Dict[str, Any]) -> str:
    """Generate human-readable execution report."""
    report = []
    report.append("# Fractal Execution Report")
    report.append("")
    report.append(f"**Original Task:** {state.get('user_request', 'N/A')}")
    report.append("")
    
    subtasks = state.get('subtasks', [])
    if subtasks:
        report.append(f"**Decomposed into {len(subtasks)} subtasks:**")
        report.append("")
    
    synthesis = state.get('synthesis', {})
    if synthesis:
        report.append("")
        report.append(f"**Result:** {synthesis.get('status', 'unknown')}")
        report.append(f"- Successful: {synthesis.get('successful_count', 0)}")
        report.append(f"- Failed: {synthesis.get('failed_count', 0)}")
    
    return "
".join(report)
