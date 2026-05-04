import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, MagicMock

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))


@pytest.fixture
def mock_orchestrator():
    """Mock IntelligenceOrchestrator for testing."""
    orchestrator = MagicMock()
    orchestrator.submit.return_value = {
        "success": True,
        "level": 3,
        "reason": "Medium difficulty estimated"
    }
    orchestrator.get_hint.return_value = {
        "hint": "Try using a loop",
        "level": 1,
        "context": "Basic hint"
    }
    orchestrator.profile.return_value = {
        "top_skills": ["algo", "data_structures"],
        "weak_skills": ["dynamic_programming"],
        "recommendations": ["practice dp"]
    }
    orchestrator.predict_level_compat.return_value = {
        "estimated_level": 2,
        "confidence": 0.85
    }
    return orchestrator


@pytest.fixture
def sample_submit_request():
    """Sample SubmitRequest for testing."""
    return {
        "user_id": "test-user-1",
        "challenge_id": "challenge-123",
        "challenge_name": "Sum A+B",
        "difficulty": 2,
        "cf_rating": 1400,
        "minutes_stuck": 5.0,
        "attempts_count": 2,
        "last_hint_level": 0,
        "challenge_tags": ["implementation", "math"],
        "code_lines": 40,
    }


@pytest.fixture
def sample_hint_request():
    """Sample GetHintRequest for testing."""
    return {
        "user_id": "test-user-1",
        "challenge_id": "challenge-123",
        "challenge_name": "Sum A+B",
        "difficulty": 2,
        "cf_rating": 1400,
        "minutes_stuck": 5.0,
        "attempts_count": 2,
        "last_hint_level": 0,
        "challenge_tags": ["implementation", "math"],
        "code_lines": 40,
        "force_level": None,
    }


@pytest.fixture
def sample_profile_request():
    """Sample ProfileRequest for testing."""
    return {
        "user_id": "test-user-1",
        "challenge_id": "challenge-123",
        "challenge_name": "Sum A+B",
        "difficulty": 2,
        "cf_rating": 1400,
        "minutes_stuck": 5.0,
        "attempts_count": 2,
        "last_hint_level": 0,
        "challenge_tags": ["implementation", "math"],
        "code_lines": 40,
        "current_skills": {"algo": 0.7, "data_structures": 0.8},
        "top_k": 5,
    }


@pytest.fixture
def sample_predict_request():
    """Sample PredictLevelCompatRequest for testing."""
    return {
        "problem_name": "Sum A+B",
        "language": "PYTHON3",
        "code_length": 150,
        "wrong_answer_count": 2,
        "difficulty_override": None,
        "cf_tags_override": ["math", "implementation"],
    }
