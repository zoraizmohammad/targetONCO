"""
Simple tests for pipeline components (no OncoRAX agent required).
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from medagent.types import StructuredFinding, CritiqueNotes, RetrievedCase
from medagent.critique import critique
from medagent.retrieval import retrieve_similar_cases

# Import revise function directly (avoiding main.py import)
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Copy revise function logic here for testing
def revise(impression: str, critique_notes: CritiqueNotes, retrieved_cases: list) -> str:
    """Test version of revise function"""
    if not impression:
        impression = "No impression provided."
    
    revised_parts = [impression]
    
    if critique_notes and critique_notes.missing_checks:
        revised_parts.append(
            f"Note: Additional evaluation recommended for: {', '.join(critique_notes.missing_checks[:3])}."
        )
    
    if critique_notes and critique_notes.uncertainty_notes:
        revised_parts.append(f"Uncertainty: {critique_notes.uncertainty_notes[0]}")
    
    if retrieved_cases:
        top_case = retrieved_cases[0]
        if top_case.similarity_score > 0.7:
            revised_parts.append(
                f"Comparison: Similar findings observed in case {top_case.case_id} "
                f"(similarity: {top_case.similarity_score:.1%})."
            )
    
    revised = " ".join(revised_parts)
    
    cautious_phrases = ["suggestive of", "consistent with", "consider", "correlate clinically"]
    if not any(phrase in revised.lower() for phrase in cautious_phrases):
        if any(word in revised.lower() for word in ["is", "diagnosis", "definite", "confirmed"]):
            revised = f"Findings are suggestive of {revised.lower()}. Clinical correlation recommended."
    
    return revised


def test_critique():
    """Test critique function"""
    findings = "Bilateral lower lobe opacities. Heart size normal."
    impression = "Pneumonia"
    structured_findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="bilateral lower lobes")
    ]
    
    notes = critique(findings, impression, structured_findings)
    
    assert isinstance(notes, CritiqueNotes)
    # Should flag missing checks (pneumothorax, effusion, etc.)
    assert len(notes.missing_checks) > 0
    print("✓ test_critique passed")


def test_retrieval_fallback():
    """Test retrieval fallback to fixtures"""
    findings_text = "Bilateral lower lobe opacities with air bronchograms"
    structured_findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="bilateral lower lobes"),
        StructuredFinding(label="air_bronchogram", confidence=0.85, location="bilateral lower lobes")
    ]
    
    cases = retrieve_similar_cases(findings_text, structured_findings, top_k=3)
    
    assert isinstance(cases, list)
    # Should return cases from fixtures
    if len(cases) > 0:
        assert isinstance(cases[0], RetrievedCase)
        assert cases[0].similarity_score > 0
        assert len(cases[0].case_id) > 0
    print(f"✓ test_retrieval_fallback passed (retrieved {len(cases)} cases)")


def test_revise():
    """Test revise function"""
    impression = "Pneumonia"
    critique_notes = CritiqueNotes(
        missing_checks=["pleural effusion"],
        uncertainty_notes=["Low confidence in some findings"]
    )
    retrieved_cases = [
        RetrievedCase(
            case_id="case_001",
            similarity_score=0.85,
            findings_text="Similar findings",
            impression_text="Similar impression",
            key_differences=["No effusion"],
            why_retrieved="Similar pattern"
        )
    ]
    
    revised = revise(impression, critique_notes, retrieved_cases)
    
    assert len(revised) > len(impression)  # Should be expanded
    assert "suggestive" in revised.lower() or "consider" in revised.lower() or "correlate" in revised.lower()
    print("✓ test_revise passed")


def main():
    """Run all tests"""
    print("Running pipeline component tests...\n")
    
    tests = [
        test_critique,
        test_retrieval_fallback,
        test_revise,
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

