"""
Tests for enhanced visualization modules.
"""

import pytest
import os
import tempfile
from pathlib import Path
from medagent.types import StructuredFinding, DifferentialItem
from medagent.viz_enhanced import (
    generate_annotated_xray_image,
    get_confidence_color,
    map_location_to_region
)
from medagent.charts import (
    generate_differential_chart,
    generate_confidence_distribution,
    generate_regional_heatmap,
    generate_finding_statistics
)


class TestVizEnhanced:
    """Tests for enhanced visualization functions."""
    
    def test_get_confidence_color(self):
        """Test confidence color mapping."""
        assert get_confidence_color(0.9) == (255, 0, 0)  # Red - high
        assert get_confidence_color(0.7) == (255, 165, 0)  # Orange - moderate
        assert get_confidence_color(0.5) == (0, 255, 0)  # Green - low
    
    def test_map_location_to_region(self):
        """Test location to region mapping."""
        assert map_location_to_region("right lower lobe") == "right_lower_lobe"
        assert map_location_to_region("left upper lobe") == "left_upper_lobe"
        assert map_location_to_region("mediastinum") == "mediastinum"
        assert map_location_to_region("unknown location") is None
        assert map_location_to_region(None) is None
    
    def test_generate_annotated_xray_image(self, tmp_path):
        """Test annotated X-ray image generation."""
        # Create a dummy image
        import numpy as np
        from PIL import Image
        
        dummy_img = Image.new('RGB', (512, 512), color='white')
        img_path = tmp_path / "test_xray.jpg"
        dummy_img.save(img_path)
        
        findings = [
            StructuredFinding(label="opacity", confidence=0.9, location="right lower lobe"),
            StructuredFinding(label="pleural_effusion", confidence=0.7, location="bilateral")
        ]
        
        output_path = tmp_path / "annotated.png"
        result_path = generate_annotated_xray_image(
            str(img_path),
            findings,
            str(output_path),
            case_id="test_001"
        )
        
        assert os.path.exists(result_path)
        assert result_path == str(output_path)


class TestCharts:
    """Tests for chart generation functions."""
    
    def test_generate_differential_chart(self, tmp_path):
        """Test differential chart generation."""
        differential = [
            DifferentialItem(condition="Pneumonia", probability=0.45, rationale="High opacity", supporting_findings=["opacity"]),
            DifferentialItem(condition="Atelectasis", probability=0.30, rationale="Volume loss", supporting_findings=["volume_loss"]),
            DifferentialItem(condition="Normal", probability=0.25, rationale="No findings", supporting_findings=[])
        ]
        
        output_path = tmp_path / "differential_chart.png"
        result_path = generate_differential_chart(differential, str(output_path))
        
        assert os.path.exists(result_path)
        assert result_path == str(output_path)
    
    def test_generate_differential_chart_empty(self, tmp_path):
        """Test differential chart with empty list."""
        output_path = tmp_path / "differential_empty.png"
        result_path = generate_differential_chart([], str(output_path))
        
        assert os.path.exists(result_path)
    
    def test_generate_confidence_distribution(self, tmp_path):
        """Test confidence distribution chart."""
        findings = [
            StructuredFinding(label="opacity", confidence=0.9, location="right lower lobe"),
            StructuredFinding(label="pleural_effusion", confidence=0.7, location="bilateral"),
            StructuredFinding(label="normal_heart", confidence=0.95, location="mediastinum")
        ]
        
        output_path = tmp_path / "confidence_dist.png"
        result_path = generate_confidence_distribution(findings, str(output_path))
        
        assert os.path.exists(result_path)
    
    def test_generate_confidence_distribution_empty(self, tmp_path):
        """Test confidence distribution with empty findings."""
        output_path = tmp_path / "confidence_empty.png"
        result_path = generate_confidence_distribution([], str(output_path))
        
        assert os.path.exists(result_path)
    
    def test_generate_regional_heatmap(self, tmp_path):
        """Test regional heatmap generation."""
        findings = [
            StructuredFinding(label="opacity", confidence=0.9, location="right lower lobe"),
            StructuredFinding(label="pleural_effusion", confidence=0.7, location="left upper lobe")
        ]
        
        output_path = tmp_path / "heatmap.png"
        result_path = generate_regional_heatmap(findings, str(output_path))
        
        assert os.path.exists(result_path)
    
    def test_generate_finding_statistics(self, tmp_path):
        """Test finding statistics generation."""
        findings = [
            StructuredFinding(label="opacity", confidence=0.9, location="right lower lobe"),
            StructuredFinding(label="opacity", confidence=0.8, location="left lower lobe"),
            StructuredFinding(label="pleural_effusion", confidence=0.7, location="bilateral")
        ]
        
        output_path = tmp_path / "finding_stats.png"
        stats = generate_finding_statistics(findings, str(output_path))
        
        assert os.path.exists(output_path)
        assert stats["total_findings"] == 3
        assert stats["unique_findings"] == 2  # opacity appears twice
        assert "Opacity" in stats["finding_counts"]
        assert stats["finding_counts"]["Opacity"] == 2
        assert "mean_confidence" in stats

