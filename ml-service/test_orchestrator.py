"""Tests for IntelligenceOrchestrator in pipeline/orchestrator.py"""

import pytest
import pandas as pd
import numpy as np
from unittest.mock import MagicMock, patch
from pathlib import Path


@pytest.fixture
def session_telemetry():
    """Create a sample SessionTelemetry instance."""
    from pipeline.orchestrator import SessionTelemetry
    
    return SessionTelemetry(
        user_id="user-1",
        challenge_id="ch-1",
        challenge_name="Sum A+B",
        difficulty=2,
        cf_rating=1400,
        minutes_stuck=5.0,
        attempts_count=2,
        last_hint_level=0,
        challenge_tags=["implementation", "math"],
        code_lines=40,
    )


@pytest.fixture
def orchestrator_with_mocks():
    """Create an IntelligenceOrchestrator with mocked models."""
    from pipeline.orchestrator import IntelligenceOrchestrator
    
    with patch("joblib.load") as mock_load:
        # Mock each model
        m1 = MagicMock()
        m2 = MagicMock()
        m3 = MagicMock()
        m4 = MagicMock()
        
        mock_load.side_effect = [m1, m2, m3, m4]
        
        model_dir = Path(__file__).parent / "models" / "intelligence_engine"
        orch = IntelligenceOrchestrator(model_dir)
        
        # Set return values for predictions
        orch.m1.predict.return_value = np.array([[2]])  # Difficulty level 2
        orch.m2.predict.return_value = np.array([[1]])  # Hint level 1
        orch.m3.predict.return_value = np.array([[0.7, 0.8, 0.5, 0.6, 0.9, 0.75, 0.6]])  # 7 skills
        orch.m4.predict.return_value = np.array([["ch-2", "ch-5"]])  # Recommended challenges
        
        return orch


def test_session_telemetry_creation(session_telemetry):
    """Test SessionTelemetry dataclass creation."""
    assert session_telemetry.user_id == "user-1"
    assert session_telemetry.challenge_id == "ch-1"
    assert session_telemetry.difficulty == 2
    assert session_telemetry.cf_rating == 1400
    assert session_telemetry.code_lines == 40
    assert len(session_telemetry.challenge_tags) == 2


def test_session_telemetry_defaults():
    """Test SessionTelemetry default values."""
    from pipeline.orchestrator import SessionTelemetry
    
    telemetry = SessionTelemetry(
        user_id="user-1",
        challenge_id="ch-1",
        challenge_name="Test",
        difficulty=1,
        cf_rating=1000,
        minutes_stuck=0,
        attempts_count=0,
        last_hint_level=0,
        challenge_tags=[],
    )
    
    assert telemetry.code_lines == 40  # Default value


def test_to_features_creates_dataframe(orchestrator_with_mocks, session_telemetry):
    """Test _to_features creates proper DataFrame."""
    orch = orchestrator_with_mocks
    features_df = orch._to_features(session_telemetry)
    
    assert isinstance(features_df, pd.DataFrame)
    assert len(features_df) == 1
    assert "cf_rating" in features_df.columns
    assert features_df.iloc[0]["cf_rating"] == 1400.0
    assert features_df.iloc[0]["minutes_stuck"] == 5.0
    assert features_df.iloc[0]["attempts_count"] == 2


def test_to_features_handles_tags(orchestrator_with_mocks):
    """Test _to_features handles challenge tags correctly."""
    from pipeline.orchestrator import SessionTelemetry
    
    telemetry = SessionTelemetry(
        user_id="user-1",
        challenge_id="ch-1",
        challenge_name="Test",
        difficulty=2,
        cf_rating=1400,
        minutes_stuck=5.0,
        attempts_count=2,
        last_hint_level=1,
        challenge_tags=["implementation", "math", "greedy"],
        code_lines=50,
    )
    
    orch = orchestrator_with_mocks
    features_df = orch._to_features(telemetry)
    
    # Check that tags are encoded
    assert len(features_df.columns) > 0


def test_skill_order_exists(orchestrator_with_mocks):
    """Test that SKILL_ORDER is properly defined."""
    from pipeline.orchestrator import SKILL_ORDER
    
    assert len(SKILL_ORDER) == 7
    assert "algo" in SKILL_ORDER
    assert "data_structures" in SKILL_ORDER
    assert "dynamic_programming" in SKILL_ORDER


def test_orchestrator_initialization(orchestrator_with_mocks):
    """Test IntelligenceOrchestrator initializes models correctly."""
    orch = orchestrator_with_mocks
    
    assert orch.m1 is not None
    assert orch.m2 is not None
    assert orch.m3 is not None
    assert orch.m4 is not None
    assert orch.model_dir is not None


def test_orchestrator_handles_missing_model_dir():
    """Test that orchestrator raises error for missing model directory."""
    from pipeline.orchestrator import IntelligenceOrchestrator
    
    with pytest.raises((RuntimeError, FileNotFoundError)):
        # Non-existent path - should raise error when trying to load models
        orch = IntelligenceOrchestrator(Path("/nonexistent/path"))


def test_feature_engineering_output_shape(orchestrator_with_mocks, session_telemetry):
    """Test that feature engineering produces expected output shape."""
    orch = orchestrator_with_mocks
    features_df = orch._to_features(session_telemetry)
    
    # Should have at least base features
    assert features_df.shape[0] == 1  # One row (one session)
    assert features_df.shape[1] >= 4  # At least basic features


def test_numeric_constraints_in_features(orchestrator_with_mocks):
    """Test that numeric constraints are applied in features."""
    from pipeline.orchestrator import SessionTelemetry
    
    # Test with boundary values
    telemetry = SessionTelemetry(
        user_id="user-1",
        challenge_id="ch-1",
        challenge_name="Test",
        difficulty=5,  # High difficulty
        cf_rating=5000,  # Very high rating
        minutes_stuck=0.0,  # Zero minutes
        attempts_count=0,  # Zero attempts
        last_hint_level=5,  # Max hint level
        challenge_tags=[],
        code_lines=1000,  # High code lines
    )
    
    orch = orchestrator_with_mocks
    features_df = orch._to_features(telemetry)
    
    assert len(features_df) == 1
    assert features_df.iloc[0]["cf_rating"] == 5000.0
    assert features_df.iloc[0]["code_lines"] == 1000
