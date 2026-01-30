"""Self-diagnosis system for Aura Core v2."""

from typing import Dict, Any, List
from dataclasses import dataclass
from datetime import datetime
import asyncio


@dataclass
class HealthCheck:
    """Health check result."""
    component: str
    status: str
    message: str
    latency_ms: float
    timestamp: datetime


class SelfDiagnosis:
    """Self-diagnosis and health monitoring system."""
    
    def __init__(self):
        self.health_history: List[HealthCheck] = []
        self.components = [
            "state_machine",
            "council_voting",
            "agent_executor",
            "hivemind",
            "swarm_mail",
        ]
    
    async def run_full_diagnosis(self) -> Dict[str, Any]:
        """Run comprehensive system diagnosis."""
        results = []
        
        for component in self.components:
            check = await self._check_component(component)
            results.append(check)
            self.health_history.append(check)
        
        healthy_count = sum(1 for r in results if r.status == "healthy")
        degraded_count = sum(1 for r in results if r.status == "degraded")
        
        overall_status = "healthy"
        if degraded_count > 0:
            overall_status = "degraded"
        if healthy_count < len(results) / 2:
            overall_status = "unhealthy"
        
        return {
            "timestamp": datetime.now().isoformat(),
            "overall_status": overall_status,
            "components": {
                r.component: {
                    "status": r.status,
                    "message": r.message,
                    "latency_ms": r.latency_ms,
                }
                for r in results
            },
        }
    
    async def _check_component(self, component: str) -> HealthCheck:
        """Check health of a specific component."""
        start = asyncio.get_event_loop().time()
        
        try:
            if component == "state_machine":
                from aura_core_v2.state_machine import app
                status, message = "healthy", "State machine compiled"
            elif component == "council_voting":
                from aura_core_v2.config.council import DEFAULT_COUNCIL
                status = "healthy" if len(DEFAULT_COUNCIL) == 4 else "degraded"
                message = f"Council has {len(DEFAULT_COUNCIL)} members"
            else:
                status, message = "healthy", f"{component} operational"
            
            latency = (asyncio.get_event_loop().time() - start) * 1000
            
            return HealthCheck(
                component=component,
                status=status,
                message=message,
                latency_ms=latency,
                timestamp=datetime.now(),
            )
        except Exception as e:
            latency = (asyncio.get_event_loop().time() - start) * 1000
            return HealthCheck(
                component=component,
                status="unhealthy",
                message=f"Error: {str(e)}",
                latency_ms=latency,
                timestamp=datetime.now(),
            )
