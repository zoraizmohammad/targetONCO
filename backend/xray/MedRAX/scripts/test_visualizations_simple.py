#!/usr/bin/env python3
"""
Simple test script for visualization modules (without pytest).
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from medagent.types import StructuredFinding, DifferentialItem
from medagent.viz_enhanced import generate_annotated_xray_image, get_confidence_color
from medagent.charts import (
    generate_differential_chart,
    generate_confidence_distribution,
    generate_regional_heatmap,
    generate_finding_statistics
)

def test_visualizations():
    """Test visualization functions."""
    print("Testing enhanced visualizations...")
    
    # Create temp directory
    test_dir = Path("test_output")
    test_dir.mkdir(exist_ok=True)
    
    # Test data
    findings = [
        StructuredFinding(label="opacity", confidence=0.9, location="right lower lobe"),
        StructuredFinding(label="pleural_effusion", confidence=0.7, location="bilateral"),
        StructuredFinding(label="normal_heart", confidence=0.95, location="mediastinum")
    ]
    
    differential = [
        DifferentialItem(condition="Pneumonia", probability=0.45, rationale="High opacity", supporting_findings=["opacity"]),
        DifferentialItem(condition="Atelectasis", probability=0.30, rationale="Volume loss", supporting_findings=["volume_loss"]),
        DifferentialItem(condition="Normal", probability=0.25, rationale="No findings", supporting_findings=[])
    ]
    
    # Test with demo image
    demo_image = "demo/chest/normal1.jpg"
    if not os.path.exists(demo_image):
        print(f"Warning: {demo_image} not found, skipping annotated image test")
    else:
        try:
            annotated_path = test_dir / "annotated_test.png"
            result = generate_annotated_xray_image(
                demo_image, findings, str(annotated_path), "test_001"
            )
            print(f"✅ Annotated image generated: {result}")
        except Exception as e:
            print(f"❌ Annotated image failed: {e}")
    
    # Test charts
    try:
        diff_path = test_dir / "differential_test.png"
        result = generate_differential_chart(differential, str(diff_path))
        print(f"✅ Differential chart generated: {result}")
    except Exception as e:
        print(f"❌ Differential chart failed: {e}")
    
    try:
        conf_path = test_dir / "confidence_test.png"
        result = generate_confidence_distribution(findings, str(conf_path))
        print(f"✅ Confidence distribution generated: {result}")
    except Exception as e:
        print(f"❌ Confidence distribution failed: {e}")
    
    try:
        heatmap_path = test_dir / "heatmap_test.png"
        result = generate_regional_heatmap(findings, str(heatmap_path))
        print(f"✅ Regional heatmap generated: {result}")
    except Exception as e:
        print(f"❌ Regional heatmap failed: {e}")
    
    try:
        stats_path = test_dir / "stats_test.png"
        stats = generate_finding_statistics(findings, str(stats_path))
        print(f"✅ Finding statistics generated: {stats_path}")
        print(f"   Stats: {stats}")
    except Exception as e:
        print(f"❌ Finding statistics failed: {e}")
    
    print("\n✅ Visualization tests completed!")
    print(f"Output files saved to: {test_dir}")

if __name__ == "__main__":
    test_visualizations()

