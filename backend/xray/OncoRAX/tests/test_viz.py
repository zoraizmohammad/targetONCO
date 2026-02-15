"""
Tests for visualization exports.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from medagent.types import StructuredFinding, DifferentialItem, RetrievedCase
from medagent.viz import generate_visualization_data


def test_confidence_band_structure():
    """Test that confidence_band has correct structure"""
    findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="bilateral lower lobes")
    ]
    
    viz_data = generate_visualization_data(findings, [], [])
    
    assert "confidence_band" in viz_data.__dict__
    assert "score" in viz_data.confidence_band
    assert "label" in viz_data.confidence_band
    assert "band_segments" in viz_data.confidence_band
    assert len(viz_data.confidence_band["band_segments"]) == 3
    
    print("✓ test_confidence_band_structure passed")


def test_finding_map_structure():
    """Test that finding_map has correct structure"""
    findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="right lower lobe")
    ]
    
    viz_data = generate_visualization_data(findings, [], [])
    
    assert "finding_map" in viz_data.__dict__
    assert "regions" in viz_data.finding_map
    assert "confidence_by_region" in viz_data.finding_map
    assert isinstance(viz_data.finding_map["regions"], list)
    
    print("✓ test_finding_map_structure passed")


def test_retrieval_cards_structure():
    """Test that retrieval_cards have correct structure"""
    retrieved_cases = [
        RetrievedCase(
            case_id="case_001",
            similarity_score=0.85,
            findings_text="Test",
            impression_text="Test",
            key_differences=["Diff 1"],
            why_retrieved="Similar pattern"
        )
    ]
    
    viz_data = generate_visualization_data([], [], retrieved_cases)
    
    assert "retrieval_cards" in viz_data.__dict__
    assert len(viz_data.retrieval_cards) == 1
    assert "case_id" in viz_data.retrieval_cards[0]
    assert "similarity" in viz_data.retrieval_cards[0]
    
    print("✓ test_retrieval_cards_structure passed")


def test_empty_findings():
    """Test handling of empty findings"""
    viz_data = generate_visualization_data([], [], [])
    
    assert viz_data.confidence_band["score"] == 0.5  # Default
    assert len(viz_data.finding_map["regions"]) > 0  # Should have default region
    
    print("✓ test_empty_findings passed")


def test_json_serializable():
    """Test that visualization data is JSON-serializable"""
    import json
    
    findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="bilateral")
    ]
    
    viz_data = generate_visualization_data(findings, [], [])
    
    # Try to serialize
    json_str = json.dumps({
        "confidence_band": viz_data.confidence_band,
        "finding_map": viz_data.finding_map,
        "retrieval_cards": viz_data.retrieval_cards
    })
    
    assert len(json_str) > 0
    
    print("✓ test_json_serializable passed")


def main():
    """Run all tests"""
    print("Running visualization export tests...\n")
    
    tests = [
        test_confidence_band_structure,
        test_finding_map_structure,
        test_retrieval_cards_structure,
        test_empty_findings,
        test_json_serializable,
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
            import traceback
            traceback.print_exc()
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

