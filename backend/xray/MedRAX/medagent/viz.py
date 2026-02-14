"""
Visualization exports (JSON + optional SVG).

Generates frontend-ready data structures for visualization.
"""

from typing import List, Dict, Any
from medagent.types import VisualizationData, StructuredFinding, DifferentialItem, RetrievedCase


def generate_visualization_data(
    structured_findings: List[StructuredFinding],
    differential: List[DifferentialItem],
    retrieved_cases: List[RetrievedCase]
) -> VisualizationData:
    """
    Generate visualization data structures.
    
    Components:
    - confidence_band: {score, label, band_segments}
    - finding_map: {regions: [...], confidence_by_region}
    - retrieval_cards: [{case_id, similarity, key_differences, why_retrieved}]
    
    Args:
        structured_findings: List of structured findings
        differential: Differential ranking
        retrieved_cases: Retrieved similar cases
    
    Returns:
        VisualizationData
    """
    # Confidence band
    # Calculate overall confidence score from findings
    if structured_findings:
        avg_confidence = sum(f.confidence for f in structured_findings) / len(structured_findings)
    else:
        avg_confidence = 0.5
    
    # Determine label based on confidence
    if avg_confidence >= 0.8:
        confidence_label = "High Confidence"
    elif avg_confidence >= 0.6:
        confidence_label = "Moderate Confidence"
    else:
        confidence_label = "Low Confidence"
    
    confidence_band = {
        "score": round(avg_confidence, 3),
        "label": confidence_label,
        "band_segments": [
            {"range": [0.8, 1.0], "color": "green", "label": "High"},
            {"range": [0.6, 0.8], "color": "yellow", "label": "Moderate"},
            {"range": [0.0, 0.6], "color": "red", "label": "Low"}
        ]
    }
    
    # Finding map
    # Extract regions from findings
    regions = []
    confidence_by_region = {}
    
    # Common lung regions
    lung_regions = [
        "right_upper_lobe", "right_middle_lobe", "right_lower_lobe",
        "left_upper_lobe", "left_lower_lobe",
        "bilateral", "mediastinum", "hila"
    ]
    
    for finding in structured_findings:
        if finding.location:
            # Normalize location to region
            location_lower = finding.location.lower()
            
            # Map to standard regions
            region = None
            for standard_region in lung_regions:
                if standard_region.replace("_", " ") in location_lower or standard_region in location_lower:
                    region = standard_region
                    break
            
            if not region:
                # Use location as-is if no match
                region = finding.location.lower().replace(" ", "_")
            
            if region not in confidence_by_region:
                confidence_by_region[region] = []
                regions.append({
                    "name": region,
                    "display_name": region.replace("_", " ").title()
                })
            
            confidence_by_region[region].append(finding.confidence)
    
    # Calculate average confidence per region
    region_confidences = {}
    for region, confidences in confidence_by_region.items():
        region_confidences[region] = round(sum(confidences) / len(confidences), 3)
    
    finding_map = {
        "regions": regions,
        "confidence_by_region": region_confidences
    }
    
    # If no regions found, add default
    if not regions:
        finding_map = {
            "regions": [{"name": "general", "display_name": "General"}],
            "confidence_by_region": {"general": round(avg_confidence, 3)}
        }
    
    # Retrieval cards
    retrieval_cards = []
    for case in retrieved_cases[:5]:  # Top 5 cases
        retrieval_cards.append({
            "case_id": case.case_id,
            "similarity": round(case.similarity_score, 3),
            "key_differences": case.key_differences[:3],  # Top 3 differences
            "why_retrieved": case.why_retrieved or "Similar findings pattern"
        })
    
    return VisualizationData(
        confidence_band=confidence_band,
        finding_map=finding_map,
        retrieval_cards=retrieval_cards
    )
