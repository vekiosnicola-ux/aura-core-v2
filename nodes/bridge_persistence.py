"""Bridge state persistence for cross-session continuity."""

from typing import Dict, Any, Optional
import json
import os


class BridgePersistence:
    """Persist state to .bridge/ for cross-session recovery."""

    def __init__(self, bridge_dir: str = ".bridge/aura-core-v2"):
        self.bridge_dir = bridge_dir
        self._ensure_directories()

    def _ensure_directories(self):
        """Ensure bridge directories exist."""
        os.makedirs(f"{self.bridge_dir}/state", exist_ok=True)
        os.makedirs(f"{self.bridge_dir}/checkpoints", exist_ok=True)

    def save_state(
        self,
        orchestration_id: str,
        state: Dict[str, Any],
        checkpoint_name: str = "latest",
    ) -> str:
        """Save state to bridge."""
        filepath = f"{self.bridge_dir}/state/{orchestration_id}_{checkpoint_name}.json"

        with open(filepath, "w") as f:
            json.dump(state, f, indent=2, default=str)

        return filepath

    def load_state(
        self,
        orchestration_id: str,
        checkpoint_name: str = "latest",
    ) -> Optional[Dict[str, Any]]:
        """Load state from bridge."""
        filepath = f"{self.bridge_dir}/state/{orchestration_id}_{checkpoint_name}.json"

        if os.path.exists(filepath):
            with open(filepath, "r") as f:
                return json.load(f)

        return None

    def list_checkpoints(self, orchestration_id: str) -> list:
        """List available checkpoints for an orchestration."""
        checkpoints = []
        state_dir = f"{self.bridge_dir}/state"

        if os.path.exists(state_dir):
            for filename in os.listdir(state_dir):
                if filename.startswith(f"{orchestration_id}_"):
                    checkpoints.append(
                        filename.replace(f"{orchestration_id}_", "").replace(
                            ".json", ""
                        )
                    )

        return checkpoints
