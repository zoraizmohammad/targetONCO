"""
Simple test runner for differential ranking (no pytest required).
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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
    assert len(result1) == len(result2), "Results should have same length"
    for item1, item2 in zip(result1, result2):
        assert item1.condition == item2.condition, "Conditions should match"
        assert item1.probability == item2.probability, "Probabilities should match"
    print("✓ test_deterministic_output passed")


def test_probabilities_sum_to_one():
    """Test that probabilities sum to ~1.0"""
    findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="bilateral lower lobes"),
        StructuredFinding(label="normal_heart_size", confidence=0.95, location="mediastinum")
    ]
    
    result = compute_differential(findings)
    total_prob = sum(item.probability for item in result)
    
    assert abs(total_prob - 1.0) < 0.01, f"Probabilities sum to {total_prob}, expected ~1.0"
    print(f"✓ test_probabilities_sum_to_one passed (sum: {total_prob})")


def test_expected_ordering():
    """Test that expected ordering is stable"""
    findings = [
        StructuredFinding(label="pneumothorax", confidence=0.95, location="left"),
        StructuredFinding(label="mediastinal_shift", confidence=0.9, location="mediastinum")
    ]
    
    result = compute_differential(findings)
    
    # Pneumothorax should be top
    assert result[0].condition == "Pneumothorax", f"Expected Pneumothorax, got {result[0].condition}"
    assert result[0].probability > 0.5, f"Expected probability > 0.5, got {result[0].probability}"
    print(f"✓ test_expected_ordering passed (top: {result[0].condition}, prob: {result[0].probability})")


def test_rationale_strings_non_empty():
    """Test that rationale strings are non-empty"""
    findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="bilateral lower lobes")
    ]
    
    result = compute_differential(findings)
    
    for item in result:
        assert len(item.rationale) > 0, "Rationale should not be empty"
        assert "For research/demo purposes only" in item.rationale, "Should contain disclaimer"
        assert "Not medical advice" in item.rationale, "Should contain medical advice disclaimer"
    print("✓ test_rationale_strings_non_empty passed")


def test_disclaimers_present():
    """Test that disclaimers are present"""
    findings = [
        StructuredFinding(label="normal_lungs", confidence=0.95, location="bilateral")
    ]
    
    result = compute_differential(findings)
    
    for item in result:
        assert "For research/demo purposes only" in item.rationale, "Should contain disclaimer"
        assert "Not medical advice" in item.rationale, "Should contain medical advice disclaimer"
    print("✓ test_disclaimers_present passed")


def test_empty_findings():
    """Test handling of empty findings list"""
    result = compute_differential([])
    
    assert len(result) > 0, "Should return at least one item"
    # Should default to Normal with probability 1.0
    assert result[0].condition == "Normal", f"Expected Normal, got {result[0].condition}"
    assert result[0].probability == 1.0, f"Expected probability 1.0, got {result[0].probability}"
    print("✓ test_empty_findings passed")


def test_entropy_calculation():
    """Test entropy calculation"""
    findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="bilateral lower lobes")
    ]
    
    result = compute_differential(findings)
    entropy = compute_entropy(result)
    
    # Entropy should be between 0 and log2(num_conditions)
    assert entropy >= 0.0, f"Entropy should be >= 0, got {entropy}"
    assert entropy <= 3.5, f"Entropy should be <= 3.5, got {entropy}"
    print(f"✓ test_entropy_calculation passed (entropy: {entropy})")


def test_normal_case():
    """Test normal case (normal_lungs finding)"""
    findings = [
        StructuredFinding(label="normal_lungs", confidence=0.95, location="bilateral"),
        StructuredFinding(label="normal_heart_size", confidence=0.95, location="mediastinum")
    ]
    
    result = compute_differential(findings)
    
    # Normal should be top
    assert result[0].condition == "Normal", f"Expected Normal, got {result[0].condition}"
    assert result[0].probability > 0.5, f"Expected probability > 0.5, got {result[0].probability}"
    print(f"✓ test_normal_case passed (top: {result[0].condition}, prob: {result[0].probability})")


def main():
    """Run all tests"""
    print("Running differential ranking tests...\n")
    
    tests = [
        test_deterministic_output,
        test_probabilities_sum_to_one,
        test_expected_ordering,
        test_rationale_strings_non_empty,
        test_disclaimers_present,
        test_empty_findings,
        test_entropy_calculation,
        test_normal_case,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ {test.__name__} failed: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__} error: {e}")
            failed += 1
    
    print(f"\n{'='*60}")
    print(f"Tests passed: {passed}/{len(tests)}")
    print(f"Tests failed: {failed}/{len(tests)}")
    print(f"{'='*60}")
    
    if failed == 0:
        print("✅ All tests passed!")
        return 0
    else:
        print("❌ Some tests failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())

