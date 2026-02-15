"""
Visualization exports (JSON + optional SVG).

Generates frontend-ready data structures for visualization.
"""

from typing import List, Dict, Any, Optional
from medagent.types import VisualizationData, StructuredFinding, DifferentialItem, RetrievedCase
from medagent.viz_enhanced import generate_annotated_xray_image
from medagent.charts import (
    generate_differential_chart,
    generate_confidence_distribution,
    generate_regional_heatmap,
    generate_finding_statistics
)


def generate_visualization_data(
    structured_findings: List[StructuredFinding],
    differential: List[DifferentialItem],
    retrieved_cases: List[RetrievedCase],
    image_path: Optional[str] = None,
    output_dir: Optional[str] = None,
    case_id: Optional[str] = None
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
    
    # Initialize enhanced visualization paths
    annotated_image_path = None
    differential_chart_path = None
    confidence_distribution_path = None
    regional_heatmap_path = None
    finding_statistics_path = None
    finding_statistics_dict = {}
    
    # Generate enhanced visualizations if output directory provided
    if output_dir and image_path:
        import os
        from pathlib import Path
        
        viz_dir = Path(output_dir) / "visualizations"
        viz_dir.mkdir(parents=True, exist_ok=True)
        
        case_prefix = f"_{case_id}" if case_id else ""
        
        try:
            # Generate annotated X-ray
            annotated_path = viz_dir / f"annotated_xray{case_prefix}.png"
            annotated_image_path = generate_annotated_xray_image(
                image_path, structured_findings, str(annotated_path), case_id
            )
        except Exception as e:
            print(f"Warning: Failed to generate annotated image: {e}")
        
        try:
            # Generate differential chart
            diff_path = viz_dir / f"differential_chart{case_prefix}.png"
            differential_chart_path = generate_differential_chart(
                differential, str(diff_path)
            )
        except Exception as e:
            print(f"Warning: Failed to generate differential chart: {e}")
        
        try:
            # Generate confidence distribution
            conf_dist_path = viz_dir / f"confidence_dist{case_prefix}.png"
            confidence_distribution_path = generate_confidence_distribution(
                structured_findings, str(conf_dist_path)
            )
        except Exception as e:
            print(f"Warning: Failed to generate confidence distribution: {e}")
        
        try:
            # Generate regional heatmap
            heatmap_path = viz_dir / f"regional_heatmap{case_prefix}.png"
            regional_heatmap_path = generate_regional_heatmap(
                structured_findings, str(heatmap_path)
            )
        except Exception as e:
            print(f"Warning: Failed to generate regional heatmap: {e}")
        
        try:
            # Generate finding statistics
            stats_path = viz_dir / f"finding_stats{case_prefix}.png"
            finding_statistics_dict = generate_finding_statistics(
                structured_findings, str(stats_path)
            )
            finding_statistics_path = str(stats_path)
        except Exception as e:
            print(f"Warning: Failed to generate finding statistics: {e}")
    
    return VisualizationData(
        confidence_band=confidence_band,
        finding_map=finding_map,
        retrieval_cards=retrieval_cards,
        annotated_image_path=annotated_image_path,
        differential_chart_path=differential_chart_path,
        confidence_distribution_path=confidence_distribution_path,
        regional_heatmap_path=regional_heatmap_path,
        finding_statistics_path=finding_statistics_path,
        finding_statistics=finding_statistics_dict,
        oncological_metrics={}  # Will be populated in future
    )
