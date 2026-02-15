"""
Enhanced visualization: Annotated X-ray images with findings marked.

Generates annotated X-ray images with bounding boxes, labels, and confidence indicators.
"""

import os
import cv2
import numpy as np
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any
from PIL import Image, ImageDraw, ImageFont
import matplotlib.pyplot as plt
import matplotlib.patches as patches

from medagent.types import StructuredFinding


def get_confidence_color(confidence: float) -> Tuple[int, int, int]:
    """
    Get color based on confidence level.
    
    Args:
        confidence: Confidence score (0.0-1.0)
    
    Returns:
        RGB color tuple
    """
    if confidence >= 0.8:
        return (255, 0, 0)  # Red - high concern
    elif confidence >= 0.6:
        return (255, 165, 0)  # Orange - moderate
    else:
        return (0, 255, 0)  # Green - normal/low concern


def map_location_to_region(location: Optional[str]) -> Optional[str]:
    """
    Map finding location to standard lung region.
    
    Args:
        location: Location string (e.g., "right lower lobe")
    
    Returns:
        Standard region name or None
    """
    if not location:
        return None
    
    location_lower = location.lower()
    
    # Standard regions
    region_mapping = {
        "right_upper_lobe": ["right upper", "rul"],
        "right_middle_lobe": ["right middle", "rml"],
        "right_lower_lobe": ["right lower", "rll"],
        "left_upper_lobe": ["left upper", "lul"],
        "left_lower_lobe": ["left lower", "lll"],
        "mediastinum": ["mediastinum", "mediastinal"],
        "hila": ["hila", "hilum", "hilar"],
        "bilateral": ["bilateral", "both", "both sides"]
    }
    
    for region, keywords in region_mapping.items():
        if any(keyword in location_lower for keyword in keywords):
            return region
    
    return None


def get_region_bbox(region: str, image_width: int, image_height: int) -> Optional[Tuple[int, int, int, int]]:
    """
    Get approximate bounding box for a lung region.
    
    Args:
        region: Standard region name
        image_width: Image width in pixels
        image_height: Image height in pixels
    
    Returns:
        Bounding box (x1, y1, x2, y2) or None
    """
    # Approximate regions for chest X-ray (PA view)
    # These are rough estimates - in production, use actual segmentation
    region_boxes = {
        "right_upper_lobe": (int(image_width * 0.5), 0, image_width, int(image_height * 0.33)),
        "right_middle_lobe": (int(image_width * 0.5), int(image_height * 0.33), image_width, int(image_height * 0.66)),
        "right_lower_lobe": (int(image_width * 0.5), int(image_height * 0.66), image_width, image_height),
        "left_upper_lobe": (0, 0, int(image_width * 0.5), int(image_height * 0.33)),
        "left_lower_lobe": (0, int(image_height * 0.33), int(image_width * 0.5), image_height),
        "mediastinum": (int(image_width * 0.4), int(image_height * 0.3), int(image_width * 0.6), int(image_height * 0.7)),
        "hila": (int(image_width * 0.4), int(image_height * 0.25), int(image_width * 0.6), int(image_height * 0.35)),
        "bilateral": (0, 0, image_width, image_height)
    }
    
    return region_boxes.get(region)


def generate_annotated_xray_image(
    image_path: str,
    structured_findings: List[StructuredFinding],
    output_path: str,
    case_id: Optional[str] = None
) -> str:
    """
    Generate annotated X-ray image with findings marked.
    
    Args:
        image_path: Path to original X-ray image
        structured_findings: List of structured findings to annotate
        output_path: Path to save annotated image
        case_id: Optional case ID for filename
    
    Returns:
        Path to saved annotated image
    """
    # Load image
    try:
        img = cv2.imread(image_path)
        if img is None:
            # Try with PIL if OpenCV fails
            pil_img = Image.open(image_path)
            img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    except Exception as e:
        raise ValueError(f"Failed to load image {image_path}: {e}")
    
    # Convert to RGB for annotation
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    height, width = img_rgb.shape[:2]
    
    # Create figure
    fig, ax = plt.subplots(1, 1, figsize=(12, 12))
    ax.imshow(img_rgb, cmap='gray' if len(img_rgb.shape) == 2 else None)
    ax.axis('off')
    
    # Group findings by region
    findings_by_region: Dict[str, List[StructuredFinding]] = {}
    for finding in structured_findings:
        region = map_location_to_region(finding.location) or "general"
        if region not in findings_by_region:
            findings_by_region[region] = []
        findings_by_region[region].append(finding)
    
    # Draw annotations for each region
    colors_used = []
    for region, findings in findings_by_region.items():
        if region == "general":
            # For general findings, place in center
            bbox = (int(width * 0.3), int(height * 0.3), int(width * 0.7), int(height * 0.7))
        else:
            bbox = get_region_bbox(region, width, height)
            if not bbox:
                continue
        
        x1, y1, x2, y2 = bbox
        
        # Get average confidence for this region
        avg_confidence = sum(f.confidence for f in findings) / len(findings)
        color = get_confidence_color(avg_confidence)
        colors_used.append((color, region))
        
        # Draw bounding box
        rect = patches.Rectangle(
            (x1, y1), x2 - x1, y2 - y1,
            linewidth=3, edgecolor=[c/255.0 for c in color], 
            facecolor='none', linestyle='--'
        )
        ax.add_patch(rect)
        
        # Add label with findings
        finding_labels = [f.label.replace("_", " ").title() for f in findings[:3]]
        label_text = f"{region.replace('_', ' ').title()}\n" + "\n".join(finding_labels)
        if len(findings) > 3:
            label_text += f"\n+{len(findings) - 3} more"
        
        # Position label
        label_x = x1 + 5
        label_y = y1 + 15
        
        # Add text background for readability
        ax.text(
            label_x, label_y, label_text,
            fontsize=10, color='white',
            bbox=dict(boxstyle='round,pad=0.5', facecolor=[c/255.0 for c in color], alpha=0.7),
            verticalalignment='top',
            weight='bold'
        )
        
        # Add confidence score
        conf_text = f"Conf: {avg_confidence:.2f}"
        ax.text(
            x2 - 5, y1 + 5, conf_text,
            fontsize=9, color='white',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='black', alpha=0.7),
            horizontalalignment='right',
            verticalalignment='top'
        )
    
    # Add title
    title = f"Annotated Chest X-ray"
    if case_id:
        title += f" - Case {case_id}"
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    
    # Add legend for colors
    if colors_used:
        legend_elements = [
            patches.Patch(facecolor=[c/255.0 for c in color], label=region.replace('_', ' ').title())
            for color, region in colors_used[:5]  # Top 5 regions
        ]
        ax.legend(handles=legend_elements, loc='upper right', fontsize=9)
    
    # Save figure
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    return output_path

