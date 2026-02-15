"""
Critique agent for quality checks on OncoRAX outputs.

Flags missing common checks, contradictions, and uncertainty.
"""

from typing import List
from medagent.types import CritiqueNotes, StructuredFinding


# Common checks that should be evaluated in CXR
COMMON_CHECKS = [
    "heart size",
    "pleural effusion",
    "pneumothorax",
    "mediastinal shift",
    "costophrenic angles",
    "hilar structures",
    "lung fields",
    "bony structures",
]


def critique(
    findings: str,
    impression: str,
    structured_findings: List[StructuredFinding]
) -> CritiqueNotes:
    """
    Critique findings and impression for missing checks, contradictions, uncertainty.
    
    Common checks:
    - Heart size (cardiomegaly)
    - Pleural effusion
    - Pneumothorax
    - Mediastinal shift
    - Costophrenic angles
    - Hilar structures
    
    Args:
        findings: Findings text from OncoRAX
        impression: Impression text from OncoRAX
        structured_findings: List of structured findings
    
    Returns:
        CritiqueNotes with flags and questions
    """
    missing_checks = []
    contradictions = []
    uncertainty_notes = []
    questions_to_validate = []
    
    findings_lower = findings.lower() if findings else ""
    impression_lower = impression.lower() if impression else ""
    combined_text = f"{findings_lower} {impression_lower}"
    
    # Check for missing common findings
    findings_mentioned = set()
    
    # Extract what was mentioned
    if "heart" in combined_text or "cardiomegaly" in combined_text:
        findings_mentioned.add("heart size")
    if "effusion" in combined_text:
        findings_mentioned.add("pleural effusion")
    if "pneumothorax" in combined_text:
        findings_mentioned.add("pneumothorax")
    if "shift" in combined_text or "mediastinal" in combined_text:
        findings_mentioned.add("mediastinal shift")
    if "costophrenic" in combined_text or "angle" in combined_text:
        findings_mentioned.add("costophrenic angles")
    if "hilar" in combined_text or "hilum" in combined_text:
        findings_mentioned.add("hilar structures")
    if "lung" in combined_text or "pulmonary" in combined_text:
        findings_mentioned.add("lung fields")
    
    # Find missing checks
    for check in COMMON_CHECKS:
        if check not in findings_mentioned:
            missing_checks.append(check)
    
    # Limit to top 3 most important missing checks
    priority_checks = ["heart size", "pleural effusion", "pneumothorax"]
    missing_priority = [c for c in missing_checks if c in priority_checks]
    missing_other = [c for c in missing_checks if c not in priority_checks]
    missing_checks = missing_priority[:2] + missing_other[:1]
    
    # Detect contradictions
    # Example: "normal" vs "opacity" or "abnormality"
    if "normal" in combined_text and any(word in combined_text for word in ["opacity", "abnormal", "pathology", "disease"]):
        contradictions.append("Normal findings mentioned alongside abnormal findings. Please clarify.")
    
    # Example: "clear" vs "opacity"
    if "clear" in combined_text and "opacity" in combined_text:
        contradictions.append("Clear lung fields mentioned alongside opacities. Please verify.")
    
    # Example: "no effusion" vs "pleural effusion"
    if ("no effusion" in combined_text or "without effusion" in combined_text) and "effusion" in combined_text:
        contradictions.append("Conflicting statements about pleural effusion. Please verify.")
    
    # Flag uncertainty from low confidence findings
    low_confidence_findings = [f for f in structured_findings if f.confidence < 0.7]
    if low_confidence_findings:
        uncertainty_notes.append(
            f"Low confidence findings detected: {', '.join([f.label for f in low_confidence_findings[:3]])}. "
            "Clinical correlation recommended."
        )
    
    # Flag uncertainty if impression is vague
    vague_phrases = ["may be", "possibly", "could be", "unclear", "indeterminate"]
    if any(phrase in impression_lower for phrase in vague_phrases):
        uncertainty_notes.append("Impression contains uncertain language. Additional evaluation may be needed.")
    
    # Generate questions to validate
    if missing_checks:
        questions_to_validate.append(
            f"Please confirm evaluation of: {', '.join(missing_checks[:2])}."
        )
    
    if contradictions:
        questions_to_validate.append("Please review and resolve contradictory statements.")
    
    if not questions_to_validate:
        questions_to_validate.append("Standard clinical correlation recommended.")
    
    return CritiqueNotes(
        missing_checks=missing_checks,
        contradictions=contradictions,
        uncertainty_notes=uncertainty_notes,
        questions_to_validate=questions_to_validate
    )
