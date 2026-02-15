"""
Tests for report composition.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from medagent.types import (
    DoctorReport,
    PatientSummary,
    OncoRAXOutput,
    CritiqueNotes,
    RetrievedCase,
    StructuredFinding,
    DifferentialItem
)
from medagent.report import (
    compose_doctor_report,
    compose_patient_summary,
    export_markdown,
    export_json,
    simplify_jargon
)


def test_doctor_report_includes_all_headings():
    """Test that doctor report includes all required headings"""
    OncoRAX_output = OncoRAXOutput(
        findings_text="Bilateral lower lobe opacities",
        impression_text="Pneumonia",
        structured_findings=[
            StructuredFinding(label="opacity", confidence=0.9, location="bilateral lower lobes")
        ]
    )
    
    report = compose_doctor_report(
        OncoRAX_output,
        CritiqueNotes(),
        [],
        "Pneumonia",
        []
    )
    
    markdown = export_markdown(report)
    
    required_sections = [
        "Report Preamble",
        "Technique",
        "Comparison",
        "Findings",
        "Impression",
        "Differential Diagnosis",
        "Recommendations"
    ]
    
    for section in required_sections:
        assert section in markdown, f"Missing section: {section}"
    print("✓ test_doctor_report_includes_all_headings passed")


def test_patient_summary_avoids_jargon():
    """Test that patient summary avoids jargon list"""
    findings = "Bilateral pleural effusion with cardiomegaly"
    impression = "Congestive heart failure"
    differential = []
    
    summary = compose_patient_summary(findings, impression, differential)
    
    # Check that jargon is replaced
    assert "effusion" not in summary.what_we_saw.lower() or "fluid" in summary.what_we_saw.lower()
    assert "cardiomegaly" not in summary.what_we_saw.lower() or "enlarged" in summary.what_we_saw.lower()
    
    print("✓ test_patient_summary_avoids_jargon passed")


def test_differential_table_exists():
    """Test that differential table exists in markdown"""
    differential = [
        DifferentialItem(
            condition="Pneumonia",
            probability=0.6,
            rationale="Supported by opacity findings",
            supporting_findings=["opacity"]
        ),
        DifferentialItem(
            condition="Atelectasis",
            probability=0.4,
            rationale="Supported by volume loss",
            supporting_findings=["volume_loss"]
        )
    ]
    
    report = DoctorReport(
        preamble="Test",
        technique="Chest X-ray",
        comparison="",
        findings=[],
        impression="",
        differential=differential,
        recommendations="",
        uncertainty_notes=[]
    )
    
    markdown = export_markdown(report)
    
    assert "Differential Diagnosis" in markdown
    assert "Condition" in markdown
    assert "Probability" in markdown
    assert "Pneumonia" in markdown
    
    print("✓ test_differential_table_exists passed")


def test_comparison_section_exists():
    """Test that comparison section exists"""
    retrieved_cases = [
        RetrievedCase(
            case_id="case_001",
            similarity_score=0.85,
            findings_text="Similar findings",
            impression_text="Similar impression",
            key_differences=["No effusion"],
            why_retrieved="Similar opacity pattern"
        )
    ]
    
    report = compose_doctor_report(
        OncoRAXOutput(findings_text="", impression_text="", structured_findings=[]),
        CritiqueNotes(),
        retrieved_cases,
        "",
        []
    )
    
    markdown = export_markdown(report)
    
    assert "Comparison" in markdown
    assert "case_001" in markdown or "similar" in markdown.lower()
    
    print("✓ test_comparison_section_exists passed")


def test_markdown_export_valid():
    """Test that markdown export is valid"""
    report = DoctorReport(
        preamble="Test preamble",
        technique="Chest X-ray",
        comparison="No comparison",
        findings=["- Finding 1", "- Finding 2"],
        impression="Test impression",
        differential=[],
        recommendations="Test recommendations",
        uncertainty_notes=["Test uncertainty"]
    )
    
    markdown = export_markdown(report)
    
    assert len(markdown) > 0
    assert "Test preamble" in markdown
    assert "Test impression" in markdown
    
    print("✓ test_markdown_export_valid passed")


def test_json_export_valid():
    """Test that JSON export is valid"""
    differential = [
        DifferentialItem(
            condition="Pneumonia",
            probability=0.6,
            rationale="Test rationale",
            supporting_findings=["opacity"]
        )
    ]
    
    report = DoctorReport(
        preamble="Test",
        technique="Chest X-ray",
        comparison="",
        findings=["- Finding 1"],
        impression="Test impression",
        differential=differential,
        recommendations="Test",
        uncertainty_notes=[]
    )
    
    json_data = export_json(report)
    
    assert "preamble" in json_data
    assert "findings" in json_data
    assert "differential" in json_data
    assert len(json_data["differential"]) == 1
    assert json_data["differential"][0]["condition"] == "Pneumonia"
    
    print("✓ test_json_export_valid passed")


def test_simplify_jargon():
    """Test jargon simplification"""
    text = "Bilateral pleural effusion with cardiomegaly"
    simplified = simplify_jargon(text)
    
    assert "effusion" not in simplified or "fluid" in simplified.lower()
    assert "cardiomegaly" not in simplified or "enlarged" in simplified.lower()
    
    print("✓ test_simplify_jargon passed")


def test_patient_summary_structure():
    """Test that patient summary has all required fields"""
    summary = compose_patient_summary("Test findings", "Test impression", [])
    
    assert len(summary.what_we_saw) > 0
    assert len(summary.what_it_may_mean) > 0
    assert len(summary.what_happens_next) > 0
    assert len(summary.safety_line) > 0
    assert "urgent" in summary.safety_line.lower() or "immediate" in summary.safety_line.lower()
    
    print("✓ test_patient_summary_structure passed")


def main():
    """Run all tests"""
    print("Running report composition tests...\n")
    
    tests = [
        test_doctor_report_includes_all_headings,
        test_patient_summary_avoids_jargon,
        test_differential_table_exists,
        test_comparison_section_exists,
        test_markdown_export_valid,
        test_json_export_valid,
        test_simplify_jargon,
        test_patient_summary_structure,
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

