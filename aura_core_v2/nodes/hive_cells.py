"""Hive Cells integration for task tracking."""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
import os


class CellStatus(Enum):
    """Status of a hive cell."""
    PENDING = "pending"
    ACTIVE = "active"
    COMPLETED = "completed"
    FAILED = "failed"
    ARCHIVED = "archived"


@dataclass
class HiveCell:
    """A cell in the Hive tracking system."""
    id: str
    orchestration_id: str
    agent_id: str
    task: str
    status: CellStatus
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class HiveCells:
    """Hive Cells system for tracking agent tasks."""
    
    def __init__(self, cells_dir: str = ".hive/cells"):
        self.cells_dir = cells_dir
        self.active_cells: Dict[str, HiveCell] = {}
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Ensure cells directory exists."""
        os.makedirs(self.cells_dir, exist_ok=True)
    
    def create_cell(
        self,
        cell_id: str,
        orchestration_id: str,
        agent_id: str,
        task: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> HiveCell:
        """Create a new hive cell."""
        cell = HiveCell(
            id=cell_id,
            orchestration_id=orchestration_id,
            agent_id=agent_id,
            task=task,
            status=CellStatus.PENDING,
            metadata=metadata or {},
        )
        
        self.active_cells[cell_id] = cell
        self._persist_cell(cell)
        
        return cell
    
    def activate_cell(self, cell_id: str) -> Optional[HiveCell]:
        """Mark a cell as active (execution started)."""
        cell = self.active_cells.get(cell_id)
        if cell:
            cell.status = CellStatus.ACTIVE
            cell.updated_at = datetime.now()
            self._persist_cell(cell)
        return cell
    
    def complete_cell(
        self,
        cell_id: str,
        result: Dict[str, Any],
    ) -> Optional[HiveCell]:
        """Mark a cell as completed."""
        cell = self.active_cells.get(cell_id)
        if cell:
            cell.status = CellStatus.COMPLETED
            cell.result = result
            cell.completed_at = datetime.now()
            cell.updated_at = datetime.now()
            self._persist_cell(cell)
        return cell
    
    def fail_cell(
        self,
        cell_id: str,
        error: str,
    ) -> Optional[HiveCell]:
        """Mark a cell as failed."""
        cell = self.active_cells.get(cell_id)
        if cell:
            cell.status = CellStatus.FAILED
            cell.error = error
            cell.updated_at = datetime.now()
            self._persist_cell(cell)
        return cell
    
    def archive_cell(self, cell_id: str) -> Optional[HiveCell]:
        """Archive a completed or failed cell."""
        cell = self.active_cells.get(cell_id)
        if cell and cell.status in [CellStatus.COMPLETED, CellStatus.FAILED]:
            cell.status = CellStatus.ARCHIVED
            cell.updated_at = datetime.now()
            self._persist_cell(cell)
            # Remove from active cells
            del self.active_cells[cell_id]
        return cell
    
    def get_cell(self, cell_id: str) -> Optional[HiveCell]:
        """Get a cell by ID."""
        # Check active cells first
        if cell_id in self.active_cells:
            return self.active_cells[cell_id]
        
        # Try to load from disk
        cell_path = f"{self.cells_dir}/{cell_id}.json"
        if os.path.exists(cell_path):
            with open(cell_path, "r") as f:
                data = json.load(f)
                return self._dict_to_cell(data)
        
        return None
    
    def get_cells_by_orchestration(
        self,
        orchestration_id: str,
        status: Optional[CellStatus] = None,
    ) -> List[HiveCell]:
        """Get all cells for an orchestration."""
        cells = []
        
        for filename in os.listdir(self.cells_dir):
            if not filename.endswith(".json"):
                continue
            
            with open(f"{self.cells_dir}/{filename}", "r") as f:
                data = json.load(f)
                if data["orchestration_id"] == orchestration_id:
                    cell = self._dict_to_cell(data)
                    if status is None or cell.status == status:
                        cells.append(cell)
        
        return cells
    
    def get_active_cells(self) -> List[HiveCell]:
        """Get all currently active cells."""
        return list(self.active_cells.values())
    
    def _persist_cell(self, cell: HiveCell):
        """Save cell to disk."""
        cell_path = f"{self.cells_dir}/{cell.id}.json"
        with open(cell_path, "w") as f:
            json.dump(self._cell_to_dict(cell), f, indent=2)
    
    def _cell_to_dict(self, cell: HiveCell) -> Dict[str, Any]:
        """Convert cell to dictionary."""
        return {
            "id": cell.id,
            "orchestration_id": cell.orchestration_id,
            "agent_id": cell.agent_id,
            "task": cell.task,
            "status": cell.status.value,
            "created_at": cell.created_at.isoformat(),
            "updated_at": cell.updated_at.isoformat(),
            "completed_at": cell.completed_at.isoformat() if cell.completed_at else None,
            "result": cell.result,
            "error": cell.error,
            "metadata": cell.metadata,
        }
    
    def _dict_to_cell(self, data: Dict[str, Any]) -> HiveCell:
        """Convert dictionary to cell."""
        return HiveCell(
            id=data["id"],
            orchestration_id=data["orchestration_id"],
            agent_id=data["agent_id"],
            task=data["task"],
            status=CellStatus(data["status"]),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
            completed_at=datetime.fromisoformat(data["completed_at"]) if data.get("completed_at") else None,
            result=data.get("result"),
            error=data.get("error"),
            metadata=data.get("metadata", {}),
        )
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about cells."""
        all_cells = []
        for filename in os.listdir(self.cells_dir):
            if filename.endswith(".json"):
                with open(f"{self.cells_dir}/{filename}", "r") as f:
                    all_cells.append(json.load(f))
        
        total = len(all_cells)
        by_status = {}
        for cell in all_cells:
            status = cell["status"]
            by_status[status] = by_status.get(status, 0) + 1
        
        return {
            "total_cells": total,
            "active_cells": len(self.active_cells),
            "by_status": by_status,
        }
