"""
Tests for Bayesian differential ranking.
"""

import pytest
from medagent.types import StructuredFinding
from medagent.differential import compute_differential, compute_entropy


def test_deterministic_output():
    """Test that output is deterministic for fixed findings"""
    findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="bilateral lower lobes"),
        StructuredFinding(label="air_bronchogram", confidence=0.85, location="bilateral lower lobes"),
        StructuredFinding(label="normal_heart_size", confidence=0.95, location="mediastinum")
    ]
    
    result1 = compute_differential(findings)
    result2 = compute_differential(findings)
    
    # Should be identical
    assert len(result1) == len(result2)
    for item1, item2 in zip(result1, result2):
        assert item1.condition == item2.condition
        assert item1.probability == item2.probability


def test_probabilities_sum_to_one():
    """Test that probabilities sum to ~1.0"""
    findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="bilateral lower lobes"),
        StructuredFinding(label="normal_heart_size", confidence=0.95, location="mediastinum")
    ]
    
    result = compute_differential(findings)
    total_prob = sum(item.probability for item in result)
    
    assert abs(total_prob - 1.0) < 0.01, f"Probabilities sum to {total_prob}, expected ~1.0"


def test_expected_ordering():
    """Test that expected ordering is stable"""
    findings = [
        StructuredFinding(label="pneumothorax", confidence=0.95, location="left"),
        StructuredFinding(label="mediastinal_shift", confidence=0.9, location="mediastinum")
    ]
    
    result = compute_differential(findings)
    
    # Pneumothorax should be top
    assert result[0].condition == "Pneumothorax"
    assert result[0].probability > 0.5


def test_rationale_strings_non_empty():
    """Test that rationale strings are non-empty"""
    findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="bilateral lower lobes")
    ]
    
    result = compute_differential(findings)
    
    for item in result:
        assert len(item.rationale) > 0
        assert "For research/demo purposes only" in item.rationale
        assert "Not medical advice" in item.rationale


def test_disclaimers_present():
    """Test that disclaimers are present"""
    findings = [
        StructuredFinding(label="normal_lungs", confidence=0.95, location="bilateral")
    ]
    
    result = compute_differential(findings)
    
    for item in result:
        assert "For research/demo purposes only" in item.rationale
        assert "Not medical advice" in item.rationale


def test_empty_findings():
    """Test handling of empty findings list"""
    result = compute_differential([])
    
    assert len(result) > 0
    # Should default to Normal with probability 1.0
    assert result[0].condition == "Normal"
    assert result[0].probability == 1.0


def test_entropy_calculation():
    """Test entropy calculation"""
    findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="bilateral lower lobes")
    ]
    
    result = compute_differential(findings)
    entropy = compute_entropy(result)
    
    # Entropy should be between 0 and log2(num_conditions)
    num_conditions = len(result)
    max_entropy = pytest.approx(3.0, abs=1.0)  # log2(8) ≈ 3.0
    
    assert entropy >= 0.0
    assert entropy <= max_entropy


def test_supporting_findings():
    """Test that supporting findings are included"""
    findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="bilateral lower lobes"),
        StructuredFinding(label="air_bronchogram", confidence=0.85, location="bilateral lower lobes")
    ]
    
    result = compute_differential(findings)
    
    # Pneumonia should have supporting findings
    pneumonia_item = next((item for item in result if item.condition == "Pneumonia"), None)
    if pneumonia_item:
        assert len(pneumonia_item.supporting_findings) > 0


def test_normal_case():
    """Test normal case (normal_lungs finding)"""
    findings = [
        StructuredFinding(label="normal_lungs", confidence=0.95, location="bilateral"),
        StructuredFinding(label="normal_heart_size", confidence=0.95, location="mediastinum")
    ]
    
    result = compute_differential(findings)
    
    # Normal should be top
    assert result[0].condition == "Normal"
    assert result[0].probability > 0.5


def test_pneumonia_case():
    """Test pneumonia case"""
    findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="bilateral lower lobes"),
        StructuredFinding(label="air_bronchogram", confidence=0.85, location="bilateral lower lobes"),
        StructuredFinding(label="normal_heart_size", confidence=0.95, location="mediastinum")
    ]
    
    result = compute_differential(findings)
    
    # Pneumonia should be in top 3
    top_conditions = [item.condition for item in result[:3]]
    assert "Pneumonia" in top_conditions

