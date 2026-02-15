"""
Statistical charts and graphs for X-ray analysis.

Generates various charts including differential diagnosis, confidence distributions,
regional heatmaps, and finding statistics.
"""

import matplotlib.pyplot as plt
import numpy as np
from typing import List, Dict, Any, Optional
from pathlib import Path

try:
    import seaborn as sns
    HAS_SEABORN = True
except ImportError:
    HAS_SEABORN = False

from medagent.types import DifferentialItem, StructuredFinding


def generate_differential_chart(
    differential: List[DifferentialItem],
    output_path: str,
    top_n: int = 10
) -> str:
    """
    Create horizontal bar chart of differential probabilities.
    
    Args:
        differential: List of differential items
        output_path: Path to save chart
        top_n: Number of top conditions to show
    
    Returns:
        Path to saved chart
    """
    # Get top N conditions
    top_differential = differential[:top_n]
    
    if not top_differential:
        # Create empty chart
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No differential diagnoses available', 
                ha='center', va='center', fontsize=14)
        ax.set_xlabel('Probability', fontsize=12)
        ax.set_title('Differential Diagnosis Ranking', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        return output_path
    
    conditions = [d.condition for d in top_differential]
    probabilities = [d.probability for d in top_differential]
    
    # Color coding
    colors = []
    for prob in probabilities:
        if prob > 0.3:
            colors.append('#2ecc71')  # Green - high probability
        elif prob > 0.1:
            colors.append('#f39c12')  # Orange - moderate
        else:
            colors.append('#e74c3c')  # Red - low probability
    
    # Create chart
    fig, ax = plt.subplots(figsize=(10, max(6, len(conditions) * 0.6)))
    
    bars = ax.barh(conditions, probabilities, color=colors, edgecolor='black', linewidth=1.5)
    
    # Add probability labels
    for i, (cond, prob) in enumerate(zip(conditions, probabilities)):
        ax.text(prob + 0.01, i, f'{prob:.1%}', 
                va='center', fontweight='bold', fontsize=10)
    
    ax.set_xlabel('Probability', fontsize=12, fontweight='bold')
    ax.set_title('Differential Diagnosis Ranking', fontsize=14, fontweight='bold', pad=20)
    ax.set_xlim(0, min(1.1, max(probabilities) * 1.2))
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    
    # Add color legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='#2ecc71', label='High (>30%)'),
        Patch(facecolor='#f39c12', label='Moderate (10-30%)'),
        Patch(facecolor='#e74c3c', label='Low (<10%)')
    ]
    ax.legend(handles=legend_elements, loc='lower right', fontsize=9)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    return output_path


def generate_confidence_distribution(
    structured_findings: List[StructuredFinding],
    output_path: str
) -> str:
    """
    Create histogram of confidence scores.
    
    Args:
        structured_findings: List of structured findings
        output_path: Path to save chart
    
    Returns:
        Path to saved chart
    """
    if not structured_findings:
        # Create empty chart
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.text(0.5, 0.5, 'No findings available', 
                ha='center', va='center', fontsize=14)
        ax.set_xlabel('Confidence Score', fontsize=12)
        ax.set_ylabel('Frequency', fontsize=12)
        ax.set_title('Confidence Score Distribution', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        return output_path
    
    confidences = [f.confidence for f in structured_findings]
    mean_conf = np.mean(confidences)
    std_conf = np.std(confidences)
    
    fig, ax = plt.subplots(figsize=(8, 5))
    
    n, bins, patches = ax.hist(confidences, bins=20, color='#3498db', 
                              edgecolor='black', alpha=0.7)
    
    # Color bars by confidence level
    for i, (patch, bin_val) in enumerate(zip(patches, bins[:-1])):
        if bin_val >= 0.8:
            patch.set_facecolor('#e74c3c')  # Red - high
        elif bin_val >= 0.6:
            patch.set_facecolor('#f39c12')  # Orange - moderate
        else:
            patch.set_facecolor('#2ecc71')  # Green - low
    
    # Add mean line
    ax.axvline(mean_conf, color='red', linestyle='--', linewidth=2, 
               label=f'Mean: {mean_conf:.2f}')
    
    # Add std lines
    ax.axvline(mean_conf - std_conf, color='orange', linestyle=':', linewidth=1.5, alpha=0.7)
    ax.axvline(mean_conf + std_conf, color='orange', linestyle=':', linewidth=1.5, alpha=0.7,
               label=f'±1 SD: {std_conf:.2f}')
    
    ax.set_xlabel('Confidence Score', fontsize=12, fontweight='bold')
    ax.set_ylabel('Frequency', fontsize=12, fontweight='bold')
    ax.set_title('Confidence Score Distribution', fontsize=14, fontweight='bold', pad=20)
    ax.legend(fontsize=9)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    
    # Add statistics text
    stats_text = f'N={len(confidences)}\nMean={mean_conf:.3f}\nStd={std_conf:.3f}'
    ax.text(0.02, 0.98, stats_text, transform=ax.transAxes,
            fontsize=9, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    return output_path


def generate_regional_heatmap(
    structured_findings: List[StructuredFinding],
    output_path: str
) -> str:
    """
    Create heatmap of findings by lung region.
    
    Args:
        structured_findings: List of structured findings
        output_path: Path to save chart
    
    Returns:
        Path to saved chart
    """
    # Standard lung regions
    regions = ['RUL', 'RML', 'RLL', 'LUL', 'LLL', 'Mediastinum', 'Hila']
    region_mapping = {
        'RUL': 'right_upper_lobe',
        'RML': 'right_middle_lobe',
        'RLL': 'right_lower_lobe',
        'LUL': 'left_upper_lobe',
        'LLL': 'left_lower_lobe',
        'Mediastinum': 'mediastinum',
        'Hila': 'hila'
    }
    
    # Map findings to regions
    region_confidences: Dict[str, List[float]] = {r: [] for r in regions}
    
    for finding in structured_findings:
        mapped_region = None
        if finding.location:
            location_lower = finding.location.lower()
            for region, keywords in [
                ('RUL', ['right upper']), ('RML', ['right middle']),
                ('RLL', ['right lower']), ('LUL', ['left upper']),
                ('LLL', ['left lower']), ('Mediastinum', ['mediastinum']),
                ('Hila', ['hila', 'hilum'])
            ]:
                if any(kw in location_lower for kw in keywords):
                    mapped_region = region
                    break
        
        if mapped_region:
            region_confidences[mapped_region].append(finding.confidence)
        elif 'bilateral' in (finding.location or '').lower():
            # Add to all lung regions
            for r in ['RUL', 'RML', 'RLL', 'LUL', 'LLL']:
                region_confidences[r].append(finding.confidence)
    
    # Calculate average confidence per region
    region_avg = {}
    for region in regions:
        if region_confidences[region]:
            region_avg[region] = np.mean(region_confidences[region])
        else:
            region_avg[region] = 0.0
    
    # Create heatmap data
    data = [[region_avg[r] for r in regions]]
    
    fig, ax = plt.subplots(figsize=(10, 3))
    
    if HAS_SEABORN:
        sns.heatmap(data, xticklabels=regions, yticklabels=['Confidence'],
                    annot=True, fmt='.2f', cmap='YlOrRd', cbar_kws={'label': 'Confidence Score'},
                    vmin=0, vmax=1, linewidths=1, linecolor='black')
    else:
        # Fallback to matplotlib imshow
        im = ax.imshow(data, cmap='YlOrRd', aspect='auto', vmin=0, vmax=1)
        ax.set_xticks(range(len(regions)))
        ax.set_xticklabels(regions)
        ax.set_yticks([0])
        ax.set_yticklabels(['Confidence'])
        ax.set_title('Finding Confidence by Lung Region', fontsize=14, fontweight='bold', pad=15)
        
        # Add annotations
        for i, region in enumerate(regions):
            ax.text(i, 0, f'{region_avg[region]:.2f}', 
                   ha='center', va='center', fontweight='bold', color='white' if region_avg[region] > 0.5 else 'black')
        
        plt.colorbar(im, ax=ax, label='Confidence Score')
    
    ax.set_title('Finding Confidence by Lung Region', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('Lung Region', fontsize=11, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    return output_path


def generate_finding_statistics(
    structured_findings: List[StructuredFinding],
    output_path: str
) -> Dict[str, Any]:
    """
    Generate finding statistics and bar chart.
    
    Args:
        structured_findings: List of structured findings
        output_path: Path to save chart
    
    Returns:
        Dictionary with statistics
    """
    if not structured_findings:
        # Create empty chart
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No findings available', 
                ha='center', va='center', fontsize=14)
        ax.set_xlabel('Finding Type', fontsize=12)
        ax.set_ylabel('Count', fontsize=12)
        ax.set_title('Finding Frequency Distribution', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        return {"total_findings": 0, "finding_counts": {}, "mean_confidence": 0.0}
    
    # Count findings by label
    finding_counts: Dict[str, int] = {}
    finding_confidences: Dict[str, List[float]] = {}
    
    for finding in structured_findings:
        label = finding.label.replace("_", " ").title()
        finding_counts[label] = finding_counts.get(label, 0) + 1
        if label not in finding_confidences:
            finding_confidences[label] = []
        finding_confidences[label].append(finding.confidence)
    
    # Calculate statistics
    stats = {
        "total_findings": len(structured_findings),
        "unique_findings": len(finding_counts),
        "finding_counts": finding_counts,
        "mean_confidence": np.mean([f.confidence for f in structured_findings]),
        "finding_avg_confidence": {
            label: np.mean(confs) 
            for label, confs in finding_confidences.items()
        }
    }
    
    # Create bar chart
    if finding_counts:
        labels = list(finding_counts.keys())
        counts = list(finding_counts.values())
        avg_confs = [stats["finding_avg_confidence"].get(label, 0) for label in labels]
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Chart 1: Finding counts
        colors1 = plt.cm.viridis(np.linspace(0, 1, len(labels)))
        bars1 = ax1.barh(labels, counts, color=colors1, edgecolor='black', linewidth=1)
        ax1.set_xlabel('Count', fontsize=12, fontweight='bold')
        ax1.set_title('Finding Frequency', fontsize=13, fontweight='bold')
        ax1.grid(axis='x', alpha=0.3, linestyle='--')
        
        # Add count labels
        for i, (label, count) in enumerate(zip(labels, counts)):
            ax1.text(count + 0.1, i, str(count), va='center', fontweight='bold')
        
        # Chart 2: Average confidence per finding
        colors2 = []
        for conf in avg_confs:
            if conf >= 0.8:
                colors2.append('#e74c3c')
            elif conf >= 0.6:
                colors2.append('#f39c12')
            else:
                colors2.append('#2ecc71')
        
        bars2 = ax2.barh(labels, avg_confs, color=colors2, edgecolor='black', linewidth=1)
        ax2.set_xlabel('Average Confidence', fontsize=12, fontweight='bold')
        ax2.set_title('Average Confidence by Finding', fontsize=13, fontweight='bold')
        ax2.set_xlim(0, 1)
        ax2.grid(axis='x', alpha=0.3, linestyle='--')
        
        # Add confidence labels
        for i, (label, conf) in enumerate(zip(labels, avg_confs)):
            ax2.text(conf + 0.02, i, f'{conf:.2f}', va='center', fontweight='bold')
        
        plt.suptitle('Finding Statistics', fontsize=14, fontweight='bold', y=1.02)
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close()
    
    return stats

