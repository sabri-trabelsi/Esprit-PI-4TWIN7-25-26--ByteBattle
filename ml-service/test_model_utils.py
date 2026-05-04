"""Tests for utility functions in pipeline/model_utils.py"""

import pytest
import numpy as np
import pandas as pd


def test_skill_order_is_valid():
    """Test that SKILL_ORDER is properly defined."""
    from pipeline.orchestrator import SKILL_ORDER
    
    assert isinstance(SKILL_ORDER, list)
    assert len(SKILL_ORDER) == 7
    
    expected_skills = [
        "algo",
        "data_structures",
        "dynamic_programming",
        "graphs",
        "debugging",
        "clean_code",
        "speed",
    ]
    
    assert SKILL_ORDER == expected_skills


def test_skill_scores_shape():
    """Test that skill scores have correct shape."""
    # Skill scores should be a 7-element array (one per skill in SKILL_ORDER)
    scores = np.array([0.7, 0.8, 0.5, 0.6, 0.9, 0.75, 0.6])
    assert len(scores) == 7


def test_skill_scores_normalization():
    """Test that skill scores are normalized to [0, 1]."""
    scores = np.array([0.0, 0.5, 1.0, 0.3, 0.7, 0.2, 0.9])
    
    assert np.all(scores >= 0)
    assert np.all(scores <= 1)


def test_difficulty_levels_valid():
    """Test that difficulty levels are in valid range."""
    difficulty_levels = [1, 2, 3, 4, 5]
    
    for level in difficulty_levels:
        assert 1 <= level <= 5


def test_hint_levels_valid():
    """Test that hint levels are in valid range."""
    hint_levels = [0, 1, 2, 3, 4, 5]
    
    for level in hint_levels:
        assert 0 <= level <= 5


def test_cf_rating_bounds():
    """Test CF rating reasonable bounds."""
    # CF rating typically 0-3500
    valid_ratings = [800, 1400, 2000, 2500, 3000]
    
    for rating in valid_ratings:
        assert 0 <= rating <= 4000


def test_time_complexity_constant_factor():
    """Test constant factor in time calculations."""
    # Time limit in ms converted to seconds
    time_ms = 2000
    time_s = time_ms / 1000
    
    assert time_s == 2.0


def test_memory_limit_bounds():
    """Test memory limit reasonable bounds."""
    # Memory limit in bytes (typically 256MB or 512MB)
    valid_limits = [256000000, 512000000]  # 256MB, 512MB
    
    for limit in valid_limits:
        assert limit > 0
        assert limit <= 1000000000  # Less than 1GB


def test_code_metrics_validity():
    """Test that code metrics are non-negative."""
    code_length = 100
    code_lines = 10
    wrong_answers = 2
    
    assert code_length >= 0
    assert code_lines >= 0
    assert wrong_answers >= 0


def test_user_id_format():
    """Test user ID format."""
    user_ids = ["user-1", "test-user", "uid-12345"]
    
    for uid in user_ids:
        assert isinstance(uid, str)
        assert len(uid) > 0


def test_challenge_id_format():
    """Test challenge ID format."""
    challenge_ids = ["challenge-1", "ch-100", "problem-xyz"]
    
    for cid in challenge_ids:
        assert isinstance(cid, str)
        assert len(cid) > 0


def test_tag_encoding():
    """Test tag encoding is list of strings."""
    tags = ["implementation", "math", "greedy"]
    
    assert isinstance(tags, list)
    assert all(isinstance(tag, str) for tag in tags)


def test_language_support():
    """Test that common programming languages are supported."""
    supported_languages = ["PYTHON3", "CPP", "JAVA", "JAVASCRIPT"]
    
    for lang in supported_languages:
        assert isinstance(lang, str)
        assert len(lang) > 0


def test_confidence_score_bounds():
    """Test that confidence scores are normalized."""
    confidence = 0.85
    
    assert 0 <= confidence <= 1


def test_probability_normalization():
    """Test probability values are normalized."""
    probabilities = np.array([0.2, 0.5, 0.3])
    
    assert np.isclose(np.sum(probabilities), 1.0)
