#!/usr/bin/env python3
"""
Demo script to show the complete pipeline in action (without OncoRAX agent).

This demonstrates all components working together.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from medagent.types import (
    OncoRAXOutput,
    StructuredFinding,
    CritiqueNotes,
    RetrievedCase,
    DifferentialItem
)
from medagent.critique import critique
from medagent.retrieval import retrieve_similar_cases
from medagent.differential import compute_differential
from medagent.report import compose_doctor_report, compose_patient_summary, export_markdown, export_json
from medagent.viz import generate_visualization_data
# Import revise function logic directly (avoiding main.py import)
def revise(impression: str, critique_notes, retrieved_cases: list) -> str:
    """Revise impression with critique notes and retrieved case insights"""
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


def demo_pipeline():
    """Demonstrate the complete pipeline with mock data"""
    
    print("="*80)
    print("OncoRAX REPORT PIPELINE DEMO")
    print("="*80)
    print()
    
    # Step 1: Mock OncoRAX Output
    print("STEP 1: OncoRAX Inference Output")
    print("-" * 80)
    OncoRAX_output = OncoRAXOutput(
        findings_text=(
            "Bilateral lower lobe opacities with air bronchograms. "
            "Heart size is normal. No pleural effusion. No pneumothorax."
        ),
        impression_text="Bilateral lower lobe pneumonia, likely bacterial.",
        structured_findings=[
            StructuredFinding(label="opacity", confidence=0.9, location="bilateral lower lobes"),
            StructuredFinding(label="air_bronchogram", confidence=0.85, location="bilateral lower lobes"),
            StructuredFinding(label="normal_heart_size", confidence=0.95, location="mediastinum")
        ],
        raw_tool_outputs={
            "ChestXRayClassifierTool": "Classification: Pneumonia",
            "ChestXRayReportGeneratorTool": "Report generated"
        }
    )
    
    print(f"Findings: {OncoRAX_output.findings_text}")
    print(f"Impression: {OncoRAX_output.impression_text}")
    print(f"Structured Findings: {len(OncoRAX_output.structured_findings)} findings")
    print()
    
    # Step 2: Critique
    print("STEP 2: Critique Analysis")
    print("-" * 80)
    critique_notes = critique(
        OncoRAX_output.findings_text,
        OncoRAX_output.impression_text,
        OncoRAX_output.structured_findings
    )
    
    print(f"Missing Checks: {critique_notes.missing_checks}")
    print(f"Contradictions: {critique_notes.contradictions}")
    print(f"Uncertainty Notes: {critique_notes.uncertainty_notes}")
    print(f"Questions to Validate: {critique_notes.questions_to_validate}")
    print()
    
    # Step 3: Retrieve Similar Cases
    print("STEP 3: Case Retrieval")
    print("-" * 80)
    retrieved_cases = retrieve_similar_cases(
        OncoRAX_output.findings_text,
        OncoRAX_output.structured_findings,
        top_k=3
    )
    
    print(f"Retrieved {len(retrieved_cases)} similar cases:")
    for i, case in enumerate(retrieved_cases, 1):
        print(f"  {i}. Case {case.case_id}:")
        print(f"     Similarity: {case.similarity_score:.2%}")
        print(f"     Why Retrieved: {case.why_retrieved}")
        if case.key_differences:
            print(f"     Key Differences: {', '.join(case.key_differences[:2])}")
    print()
    
    # Step 4: Revise Impression
    print("STEP 4: Revised Impression")
    print("-" * 80)
    revised_impression = revise(
        OncoRAX_output.impression_text,
        critique_notes,
        retrieved_cases
    )
    print(f"Original: {OncoRAX_output.impression_text}")
    print(f"Revised: {revised_impression}")
    print()
    
    # Step 5: Differential Ranking
    print("STEP 5: Differential Diagnosis Ranking")
    print("-" * 80)
    differential = compute_differential(OncoRAX_output.structured_findings)
    
    print("Top 5 Differential Diagnoses:")
    for i, item in enumerate(differential[:5], 1):
        print(f"  {i}. {item.condition}: {item.probability:.1%}")
        print(f"     Rationale: {item.rationale[:80]}...")
        if item.supporting_findings:
            print(f"     Supporting: {', '.join(item.supporting_findings[:3])}")
    print()
    
    # Step 6: Compose Reports
    print("STEP 6: Report Composition")
    print("-" * 80)
    doctor_report = compose_doctor_report(
        OncoRAX_output,
        critique_notes,
        retrieved_cases,
        revised_impression,
        differential
    )
    
    patient_summary = compose_patient_summary(
        OncoRAX_output.findings_text,
        revised_impression,
        differential
    )
    
    print("Doctor Report Sections:")
    print(f"  - Preamble: {doctor_report.preamble[:60]}...")
    print(f"  - Findings: {len(doctor_report.findings)} items")
    print(f"  - Impression: {doctor_report.impression[:60]}...")
    print(f"  - Differential: {len(doctor_report.differential)} conditions")
    print(f"  - Recommendations: {doctor_report.recommendations[:60]}...")
    print()
    
    print("Patient Summary:")
    print(f"  - What we saw: {patient_summary.what_we_saw[:60]}...")
    print(f"  - What it may mean: {patient_summary.what_it_may_mean[:60]}...")
    print(f"  - What happens next: {patient_summary.what_happens_next[:60]}...")
    print()
    
    # Step 7: Visualization Data
    print("STEP 7: Visualization Exports")
    print("-" * 80)
    viz_data = generate_visualization_data(
        OncoRAX_output.structured_findings,
        differential,
        retrieved_cases
    )
    
    print(f"Confidence Band: {viz_data.confidence_band['score']:.1%} ({viz_data.confidence_band['label']})")
    print(f"Finding Map: {len(viz_data.finding_map['regions'])} regions")
    print(f"Retrieval Cards: {len(viz_data.retrieval_cards)} cases")
    print()
    
    # Step 8: Export Formats
    print("STEP 8: Export Formats")
    print("-" * 80)
    markdown = export_markdown(doctor_report)
    json_data = export_json(doctor_report)
    
    print(f"Markdown length: {len(markdown)} characters")
    print(f"JSON keys: {list(json_data.keys())}")
    print()
    
    # Display Sample Markdown
    print("="*80)
    print("SAMPLE DOCTOR REPORT (Markdown)")
    print("="*80)
    print(markdown[:1000] + "..." if len(markdown) > 1000 else markdown)
    print()
    
    # Display Patient Summary
    print("="*80)
    print("PATIENT SUMMARY")
    print("="*80)
    print(f"What we saw:\n{patient_summary.what_we_saw}\n")
    print(f"What it may mean:\n{patient_summary.what_it_may_mean}\n")
    print(f"What happens next:\n{patient_summary.what_happens_next}\n")
    print(f"Safety line:\n{patient_summary.safety_line}\n")
    
    print("="*80)
    print("✅ PIPELINE DEMO COMPLETE")
    print("="*80)


if __name__ == "__main__":
    demo_pipeline()

