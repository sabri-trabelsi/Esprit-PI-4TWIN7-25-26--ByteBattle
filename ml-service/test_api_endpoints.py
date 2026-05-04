"""Tests for FastAPI endpoints in api/app.py"""

import pytest
from api.app import (
    SubmitRequest, GetHintRequest, ProfileRequest, 
    PredictLevelCompatRequest
)


def test_submit_request_creation(sample_submit_request):
    """Test SubmitRequest model creation."""
    req = SubmitRequest(**sample_submit_request)
    
    assert req.user_id == "test-user-1"
    assert req.challenge_id == "challenge-123"
    assert req.difficulty == 2
    assert len(req.challenge_tags) == 2


def test_submit_request_defaults():
    """Test SubmitRequest with default values."""
    req = SubmitRequest(
        user_id="user-1",
        challenge_id="challenge-1",
    )
    
    assert req.difficulty == 2
    assert req.cf_rating == 1400
    assert req.minutes_stuck == 0
    assert req.attempts_count == 0
    assert req.challenge_tags == []


def test_get_hint_request_creation(sample_hint_request):
    """Test GetHintRequest model creation."""
    req = GetHintRequest(**sample_hint_request)
    
    assert req.user_id == "test-user-1"
    assert req.challenge_id == "challenge-123"
    assert req.force_level is None


def test_profile_request_creation(sample_profile_request):
    """Test ProfileRequest model creation."""
    req = ProfileRequest(**sample_profile_request)
    
    assert req.user_id == "test-user-1"
    assert req.top_k == 5
    assert "algo" in req.current_skills


def test_predict_level_compat_request_creation(sample_predict_request):
    """Test PredictLevelCompatRequest model creation."""
    req = PredictLevelCompatRequest(**sample_predict_request)
    
    assert req.problem_name == "Sum A+B"
    assert req.language == "PYTHON3"
    assert req.code_length == 150
    assert req.wrong_answer_count == 2


def test_request_model_validation_errors():
    """Test that request models validate field constraints."""
    from pydantic import ValidationError
    
    # Test negative minutes_stuck (should fail)
    with pytest.raises(ValidationError):
        SubmitRequest(
            user_id="user",
            challenge_id="ch",
            minutes_stuck=-5,  # Invalid: must be >= 0
        )
    
    # Test negative attempts_count (should fail)
    with pytest.raises(ValidationError):
        SubmitRequest(
            user_id="user",
            challenge_id="ch",
            attempts_count=-1,  # Invalid: must be >= 0
        )


def test_predict_level_compat_invalid_force_level():
    """Test that invalid force_level is rejected."""
    from pydantic import ValidationError
    
    with pytest.raises(ValidationError):
        GetHintRequest(
            user_id="user",
            challenge_id="ch",
            force_level=10,  # Invalid: must be 1-5
        )


def test_submit_request_field_validation():
    """Test SubmitRequest field validation."""
    from pydantic import ValidationError
    
    # Test invalid code_lines (must be >= 1)
    with pytest.raises(ValidationError):
        SubmitRequest(
            user_id="user",
            challenge_id="ch",
            code_lines=0,  # Should fail (must be >= 1)
        )
    
    # Test with explicit constraint
    with pytest.raises(ValidationError):
        SubmitRequest(
            user_id="user",
            challenge_id="ch",
            last_hint_level=6,  # Invalid: must be 0-5
        )


def test_predict_level_compat_with_tags_override(sample_predict_request):
    """Test PredictLevelCompatRequest with tag override."""
    sample_predict_request["cf_tags_override"] = ["graphs", "dp"]
    req = PredictLevelCompatRequest(**sample_predict_request)
    
    assert req.cf_tags_override == ["graphs", "dp"]


def test_profile_request_top_k_bounds():
    """Test ProfileRequest top_k bounds."""
    from pydantic import ValidationError
    
    # Valid: 1-20
    req = ProfileRequest(
        user_id="user",
        challenge_id="ch",
        top_k=10,
    )
    assert req.top_k == 10
    
    # Invalid: > 20
    with pytest.raises(ValidationError):
        ProfileRequest(
            user_id="user",
            challenge_id="ch",
            top_k=25,  # Exceeds max of 20
        )


def test_hint_request_force_level_bounds():
    """Test GetHintRequest force_level bounds."""
    from pydantic import ValidationError
    
    # Valid: 1-5
    req = GetHintRequest(
        user_id="user",
        challenge_id="ch",
        force_level=3,
    )
    assert req.force_level == 3
    
    # Valid: None (no force)
    req2 = GetHintRequest(
        user_id="user",
        challenge_id="ch",
        force_level=None,
    )
    assert req2.force_level is None


def test_predict_level_compat_difficulty_override():
    """Test PredictLevelCompatRequest difficulty override."""
    req = PredictLevelCompatRequest(
        problem_name="Test",
        difficulty_override=2000,
    )
    
    assert req.difficulty_override == 2000


def test_submit_request_challenge_name_optional():
    """Test that challenge_name has default."""
    req = SubmitRequest(
        user_id="user",
        challenge_id="ch",
        challenge_name="",  # Empty is valid
    )
    
    assert req.challenge_name == ""
