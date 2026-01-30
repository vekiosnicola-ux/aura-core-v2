"""Unit tests for Twins and Hermes nodes."""

import pytest
from aura_core_v2.nodes.twins_hermes import (
    call_twin_optimist,
    call_twin_skeptic,
    call_hermes,
    TWIN_OPTIMIST,
    TWIN_SKEPTIC,
    HERMES_CONFIG,
)


class TestTwinOptimist:
    """Test Optimist Twin."""
    
    @pytest.mark.asyncio
    async def test_returns_dict(self):
        """Test that function returns a dictionary."""
        result = await call_twin_optimist({})
        assert isinstance(result, dict)
    
    @pytest.mark.asyncio
    async def test_has_optimist_perspective(self):
        """Test that result contains optimist_perspective."""
        result = await call_twin_optimist({})
        assert "optimist_perspective" in result
    
    def test_config_has_model(self):
        """Test that config has model specified."""
        assert "model" in TWIN_OPTIMIST
        assert "gemini" in TWIN_OPTIMIST["model"]


class TestTwinSkeptic:
    """Test Skeptic Twin."""
    
    @pytest.mark.asyncio
    async def test_returns_dict(self):
        """Test that function returns a dictionary."""
        result = await call_twin_skeptic({})
        assert isinstance(result, dict)
    
    @pytest.mark.asyncio
    async def test_has_skeptic_perspective(self):
        """Test that result contains skeptic_perspective."""
        result = await call_twin_skeptic({})
        assert "skeptic_perspective" in result


class TestHermes:
    """Test Hermes synthesis."""
    
    @pytest.mark.asyncio
    async def test_returns_dict(self):
        """Test that function returns a dictionary."""
        result = await call_hermes({})
        assert isinstance(result, dict)
    
    @pytest.mark.asyncio
    async def test_has_deliberation_frame(self):
        """Test that result contains deliberation_frame."""
        result = await call_hermes({})
        assert "deliberation_frame" in result
    
    def test_hermes_has_lower_temperature(self):
        """Test that Hermes has lower temperature than Twins."""
        assert HERMES_CONFIG["temperature"] < TWIN_OPTIMIST["temperature"]
