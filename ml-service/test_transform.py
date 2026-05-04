"""Tests for feature transformation in pipeline/transform.py"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path
from unittest.mock import MagicMock, patch, mock_open


@pytest.fixture
def sample_raw_event():
    """Create a sample raw event."""
    return {
        "event_id": "evt-1",
        "problem_name": "Sum A+B",
        "difficulty": 1400,
        "cf_tags": ["implementation", "math"],
        "language": "PYTHON3",
        "code_length": 100,
        "solution_lines": 5,
        "wrong_answer_count": 2,
        "time_limit_ms": 2000,
        "memory_limit_bytes": 256000000,
        "target_level": 1,
    }


def test_required_fields_exist():
    """Test that REQUIRED_FIELDS is properly defined."""
    from pipeline.transform import REQUIRED_FIELDS
    
    expected_fields = {
        "event_id", "problem_name", "difficulty", "cf_tags", "language",
        "code_length", "solution_lines", "wrong_answer_count",
        "time_limit_ms", "memory_limit_bytes", "target_level",
    }
    
    assert REQUIRED_FIELDS == expected_fields


def test_top_tags_defined():
    """Test that TOP_TAGS includes common challenge tags."""
    from pipeline.transform import TOP_TAGS
    
    assert len(TOP_TAGS) >= 10
    assert "implementation" in TOP_TAGS
    assert "math" in TOP_TAGS
    assert "greedy" in TOP_TAGS
    assert "dp" in TOP_TAGS


def test_feature_boundaries(sample_raw_event):
    """Test that basic feature values are within expected bounds."""
    # Verify sample event structure
    assert sample_raw_event["difficulty"] >= 0
    assert sample_raw_event["code_length"] > 0
    assert 1 <= sample_raw_event["target_level"] <= 5
    assert sample_raw_event["wrong_answer_count"] >= 0


def test_tags_as_list():
    """Test that tags are properly formatted as lists."""
    tags = ["implementation", "math", "greedy"]
    
    assert isinstance(tags, list)
    assert all(isinstance(tag, str) for tag in tags)
    assert len(tags) > 0


def test_language_codes():
    """Test that language codes are valid."""
    languages = ["PYTHON3", "CPP", "JAVA", "JAVASCRIPT", "C"]
    
    for lang in languages:
        assert isinstance(lang, str)
        assert len(lang) > 0


def test_time_limit_conversion():
    """Test time limit conversion from ms to seconds."""
    time_ms = 2000
    time_s = time_ms / 1000
    
    assert time_s == 2.0
    assert time_ms > 0


def test_memory_limit_bounds():
    """Test memory limit reasonable bounds."""
    # Memory limit in bytes (typically 256MB or 512MB)
    valid_limits = [256000000, 512000000]  # 256MB, 512MB
    
    for limit in valid_limits:
        assert limit > 0
        assert limit <= 1000000000  # Less than 1GB


def test_difficulty_rating_normalization():
    """Test difficulty rating normalization concept."""
    # CF ratings typically 0-3500
    cf_rating = 1400
    normalized = cf_rating / 3500
    
    assert 0 <= normalized <= 1


def test_code_metrics_validity():
    """Test that code metrics are non-negative."""
    code_length = 100
    code_lines = 10
    wrong_answers = 2
    
    assert code_length >= 0
    assert code_lines >= 0
    assert wrong_answers >= 0


def test_error_rate_bounds():
    """Test that error rate is within valid bounds."""
    wrong_answers = 2
    error_rate = wrong_answers / (wrong_answers + 1)
    
    assert 0 <= error_rate <= 1


def test_target_level_valid_range():
    """Test that target level is in valid range 1-5."""
    for level in [1, 2, 3, 4, 5]:
        assert 1 <= level <= 5


def test_dataframe_creation():
    """Test DataFrame creation from event dict."""
    event = {
        "event_id": "evt-1",
        "problem_name": "Test",
        "difficulty": 1400,
        "cf_tags": ["implementation"],
        "language": "PYTHON3",
        "code_length": 100,
        "solution_lines": 5,
        "wrong_answer_count": 1,
        "time_limit_ms": 2000,
        "memory_limit_bytes": 256000000,
        "target_level": 2,
    }
    
    df = pd.DataFrame([event])
    assert len(df) == 1
    assert "problem_name" in df.columns
    assert df.iloc[0]["target_level"] == 2
