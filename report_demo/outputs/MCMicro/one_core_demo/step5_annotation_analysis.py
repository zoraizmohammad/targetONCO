#!/usr/bin/env python3
"""
Step 5: Cell type annotation and tissue analysis
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import json
import warnings
warnings.filterwarnings('ignore')

# Configuration
CLUSTERED_CSV = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/clustering/1_cell_clustered_cells.csv'
CLUSTER_MARKERS_CSV = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/clustering/1_cell_clustered_cluster_markers.csv'
OUTPUT_DIR = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/analysis'

print("=== Step 5: Cell Type Annotation and Tissue Analysis ===")
print(f"Input clustered CSV: {CLUSTERED_CSV}")
print(f"Output directory: {OUTPUT_DIR}")

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load clustered data
df = pd.read_csv(CLUSTERED_CSV)
cluster_markers = pd.read_csv(CLUSTER_MARKERS_CSV, index_col=0)

print(f"Loaded data: {df.shape[0]} cells, {df.shape[1]} features")
print(f"Number of clusters: {len(df['cluster'].unique())}")

# Define cell type markers for annotation
cell_type_markers = {
    'T_cells': ['CD3D', 'CD4', 'CD8A'],
    'B_cells': [],  # No specific B cell markers in this panel
    'Macrophages': ['CD14', 'CD163', 'CD11B', 'IBA1'],
    'Neutrophils': ['CD66B', 'ELANE', 'CD16'],
    'NK_cells': ['CD16', 'CD57', 'NCAM'],
    'Endothelial': ['CD31'],
    'Epithelial': ['ECAD', 'KERATIN'],
    'Immune_general': ['CD45'],
    'Regulatory_T': ['FOXP3'],
    'Smooth_muscle': ['SMA'],
    'Metabolic': ['VDAC1']
}

# Analyze cluster marker expression
print("\n=== Cluster Marker Expression Analysis ===")
print(cluster_markers.round(2))

# Cell type annotation based on marker expression
def annotate_cell_types(cluster_markers_df):
    annotations = {}

    for cluster_id in cluster_markers_df.index:
        cluster_data = cluster_markers_df.loc[cluster_id]

        # Score each cell type based on marker expression
        scores = {}

        # T cells (CD3D+, CD4+ or CD8A+)
        if cluster_data['CD3D'] > np.percentile(cluster_markers_df['CD3D'], 75):
            if cluster_data['CD4'] > cluster_data['CD8A']:
                if cluster_data['FOXP3'] > np.percentile(cluster_markers_df['FOXP3'], 75):
                    scores['Regulatory T cells'] = 0.9
                else:
                    scores['CD4+ T cells'] = 0.8
            elif cluster_data['CD8A'] > cluster_data['CD4']:
                scores['CD8+ T cells'] = 0.8
            else:
                scores['T cells'] = 0.7

        # Macrophages/Monocytes
        macro_score = 0
        if cluster_data['CD14'] > np.percentile(cluster_markers_df['CD14'], 70):
            macro_score += 0.3
        if cluster_data['CD163'] > np.percentile(cluster_markers_df['CD163'], 70):
            macro_score += 0.3
        if cluster_data['IBA1'] > np.percentile(cluster_markers_df['IBA1'], 70):
            macro_score += 0.2
        if cluster_data['CD11B'] > np.percentile(cluster_markers_df['CD11B'], 70):
            macro_score += 0.2

        if macro_score > 0.5:
            if cluster_data['CD163'] > cluster_data['CD14']:
                scores['M2 Macrophages'] = macro_score
            else:
                scores['Macrophages/Monocytes'] = macro_score

        # Neutrophils
        neutro_score = 0
        if cluster_data['CD66B'] > np.percentile(cluster_markers_df['CD66B'], 75):
            neutro_score += 0.4
        if cluster_data['ELANE'] > np.percentile(cluster_markers_df['ELANE'], 75):
            neutro_score += 0.4
        if cluster_data['CD16'] > np.percentile(cluster_markers_df['CD16'], 70):
            neutro_score += 0.2

        if neutro_score > 0.6:
            scores['Neutrophils'] = neutro_score

        # NK cells
        if (cluster_data['CD16'] > np.percentile(cluster_markers_df['CD16'], 75) and
            cluster_data['CD57'] > np.percentile(cluster_markers_df['CD57'], 75) and
            cluster_data['CD3D'] < np.percentile(cluster_markers_df['CD3D'], 25)):
            scores['NK cells'] = 0.7

        # Epithelial cells
        epi_score = 0
        if cluster_data['ECAD'] > np.percentile(cluster_markers_df['ECAD'], 75):
            epi_score += 0.5
        if cluster_data['KERATIN'] > np.percentile(cluster_markers_df['KERATIN'], 75):
            epi_score += 0.5

        if epi_score > 0.7:
            scores['Epithelial cells'] = epi_score

        # Endothelial cells
        if cluster_data['CD31'] > np.percentile(cluster_markers_df['CD31'], 80):
            scores['Endothelial cells'] = 0.8

        # Smooth muscle cells
        if cluster_data['SMA'] > np.percentile(cluster_markers_df['SMA'], 80):
            scores['Smooth muscle cells'] = 0.7

        # General immune cells (if CD45+ but no specific type identified)
        if (cluster_data['CD45'] > np.percentile(cluster_markers_df['CD45'], 70) and
            not scores):
            scores['Immune cells'] = 0.5

        # Stromal/Other cells (low for all markers)
        if not scores:
            scores['Stromal/Other cells'] = 0.3

        # Assign the cell type with highest score
        if scores:
            best_annotation = max(scores.items(), key=lambda x: x[1])
            annotations[cluster_id] = best_annotation[0]
        else:
            annotations[cluster_id] = 'Unknown'

    return annotations

# Perform cell type annotation
cluster_annotations = annotate_cell_types(cluster_markers)

print("\n=== Cluster Annotations ===")
for cluster_id, annotation in cluster_annotations.items():
    cluster_size = len(df[df['cluster'] == cluster_id])
    percentage = cluster_size / len(df) * 100
    print(f"Cluster {cluster_id}: {annotation} ({cluster_size} cells, {percentage:.1f}%)")

# Add annotations to the dataframe
df['cell_type'] = df['cluster'].map(cluster_annotations)

# Save annotated data
annotated_csv = os.path.join(OUTPUT_DIR, '1_cell_annotated.csv')
df.to_csv(annotated_csv, index=False)

# Tissue analysis - determine if normal colon vs tumor
def analyze_tissue_composition(df):
    """Analyze tissue composition to determine normal vs tumor characteristics"""

    cell_type_counts = df['cell_type'].value_counts()
    total_cells = len(df)

    analysis = {
        'total_cells': total_cells,
        'cell_type_distribution': {}
    }

    # Calculate percentages
    for cell_type, count in cell_type_counts.items():
        percentage = count / total_cells * 100
        analysis['cell_type_distribution'][cell_type] = {
            'count': int(count),
            'percentage': round(percentage, 1)
        }

    # Tissue type determination logic
    epithelial_pct = analysis['cell_type_distribution'].get('Epithelial cells', {}).get('percentage', 0)
    immune_pct = sum([
        analysis['cell_type_distribution'].get('CD4+ T cells', {}).get('percentage', 0),
        analysis['cell_type_distribution'].get('CD8+ T cells', {}).get('percentage', 0),
        analysis['cell_type_distribution'].get('Macrophages/Monocytes', {}).get('percentage', 0),
        analysis['cell_type_distribution'].get('M2 Macrophages', {}).get('percentage', 0),
        analysis['cell_type_distribution'].get('Neutrophils', {}).get('percentage', 0),
        analysis['cell_type_distribution'].get('NK cells', {}).get('percentage', 0),
        analysis['cell_type_distribution'].get('Regulatory T cells', {}).get('percentage', 0),
        analysis['cell_type_distribution'].get('Immune cells', {}).get('percentage', 0)
    ])

    stromal_pct = analysis['cell_type_distribution'].get('Stromal/Other cells', {}).get('percentage', 0)

    # Decision logic for tissue classification
    tissue_indicators = []

    if epithelial_pct > 30:
        tissue_indicators.append("High epithelial content suggests epithelial tumor")
    elif epithelial_pct < 5:
        tissue_indicators.append("Low epithelial content - possible mesenchymal or hematopoietic tumor")

    if immune_pct > 40:
        tissue_indicators.append("High immune infiltration suggests inflammatory response")
    elif immune_pct < 10:
        tissue_indicators.append("Low immune infiltration may indicate immune exclusion")

    # Specific colon cancer indicators
    reg_t_pct = analysis['cell_type_distribution'].get('Regulatory T cells', {}).get('percentage', 0)
    macro_pct = analysis['cell_type_distribution'].get('M2 Macrophages', {}).get('percentage', 0)

    if reg_t_pct > 5:
        tissue_indicators.append("Elevated regulatory T cells suggest immunosuppressive environment")

    if macro_pct > 10:
        tissue_indicators.append("High M2 macrophages suggest tumor-promoting microenvironment")

    # Final classification
    if epithelial_pct > 25 and immune_pct > 20:
        tissue_classification = "Likely Colorectal Adenocarcinoma"
        confidence = "High"
        reasoning = "High epithelial content with significant immune infiltration typical of colorectal cancer"
    elif epithelial_pct < 10 and stromal_pct > 50:
        tissue_classification = "Possible Stromal Tumor or Mesenchymal Neoplasm"
        confidence = "Medium"
        reasoning = "Low epithelial, high stromal content suggests mesenchymal origin"
    elif immune_pct > 60:
        tissue_classification = "Possible Lymphoma or Inflammatory Condition"
        confidence = "Medium"
        reasoning = "Predominant immune cell population"
    else:
        tissue_classification = "Mixed Tumor Type - Further Analysis Needed"
        confidence = "Low"
        reasoning = "Mixed cellular composition requires additional markers for definitive classification"

    analysis['tissue_classification'] = tissue_classification
    analysis['confidence'] = confidence
    analysis['reasoning'] = reasoning
    analysis['tissue_indicators'] = tissue_indicators
    analysis['key_percentages'] = {
        'epithelial': epithelial_pct,
        'immune': immune_pct,
        'stromal': stromal_pct
    }

    return analysis

# Perform tissue analysis
tissue_analysis = analyze_tissue_composition(df)

print(f"\n=== Tissue Analysis Results ===")
print(f"Classification: {tissue_analysis['tissue_classification']}")
print(f"Confidence: {tissue_analysis['confidence']}")
print(f"Reasoning: {tissue_analysis['reasoning']}")
print(f"\nKey Cell Type Percentages:")
for key, pct in tissue_analysis['key_percentages'].items():
    print(f"  {key.capitalize()}: {pct:.1f}%")

print(f"\nTissue Indicators:")
for indicator in tissue_analysis['tissue_indicators']:
    print(f"  • {indicator}")

# Create comprehensive visualization
fig, axes = plt.subplots(2, 3, figsize=(20, 12))

# 1. Cell type distribution pie chart
cell_type_counts = df['cell_type'].value_counts()
colors = plt.cm.Set3(np.linspace(0, 1, len(cell_type_counts)))

axes[0, 0].pie(cell_type_counts.values, labels=cell_type_counts.index,
               autopct='%1.1f%%', colors=colors, startangle=90)
axes[0, 0].set_title('Cell Type Distribution', fontsize=14, fontweight='bold')

# 2. Spatial distribution of cell types
scatter = axes[0, 1].scatter(df['X_centroid'], df['Y_centroid'],
                           c=df['cluster'], cmap='tab10', s=1, alpha=0.7)
axes[0, 1].set_xlabel('X Coordinate')
axes[0, 1].set_ylabel('Y Coordinate')
axes[0, 1].set_title('Spatial Distribution of Clusters', fontsize=14, fontweight='bold')
axes[0, 1].invert_yaxis()

# 3. Cluster size comparison
cluster_counts = df['cluster'].value_counts().sort_index()
bars = axes[0, 2].bar(range(len(cluster_counts)), cluster_counts.values,
                     color=['#FF6B6B', '#4ECDC4', '#45B7D1'])
axes[0, 2].set_xlabel('Cluster')
axes[0, 2].set_ylabel('Number of Cells')
axes[0, 2].set_title('Cluster Sizes', fontsize=14, fontweight='bold')
axes[0, 2].set_xticks(range(len(cluster_counts)))
axes[0, 2].set_xticklabels([f'Cluster {i}\n({cluster_annotations[i]})'
                           for i in cluster_counts.index], fontsize=10)

# 4. Top marker expression by cluster
top_markers = ['CD45', 'CD3D', 'ECAD', 'CD14', 'CD163']
available_top_markers = [m for m in top_markers if m in cluster_markers.columns]

heatmap_data = cluster_markers[available_top_markers]
heatmap_norm = (heatmap_data - heatmap_data.min()) / (heatmap_data.max() - heatmap_data.min())

im = axes[1, 0].imshow(heatmap_norm.values, cmap='viridis', aspect='auto')
axes[1, 0].set_xticks(range(len(available_top_markers)))
axes[1, 0].set_xticklabels(available_top_markers, rotation=45)
axes[1, 0].set_yticks(range(len(heatmap_norm.index)))
axes[1, 0].set_yticklabels([f'Cluster {i}\n({cluster_annotations[i]})'
                           for i in heatmap_norm.index])
axes[1, 0].set_title('Key Marker Expression\n(Normalized)', fontsize=14, fontweight='bold')
plt.colorbar(im, ax=axes[1, 0], shrink=0.6)

# 5. Cell type percentages bar chart
cell_type_pcts = df['cell_type'].value_counts(normalize=True) * 100
axes[1, 1].barh(range(len(cell_type_pcts)), cell_type_pcts.values,
                color=colors[:len(cell_type_pcts)])
axes[1, 1].set_yticks(range(len(cell_type_pcts)))
axes[1, 1].set_yticklabels(cell_type_pcts.index)
axes[1, 1].set_xlabel('Percentage of Cells')
axes[1, 1].set_title('Cell Type Percentages', fontsize=14, fontweight='bold')
for i, v in enumerate(cell_type_pcts.values):
    axes[1, 1].text(v + 0.5, i, f'{v:.1f}%', va='center')

# 6. Tissue classification summary
axes[1, 2].text(0.1, 0.8, f"Classification:", fontsize=14, fontweight='bold', transform=axes[1, 2].transAxes)
axes[1, 2].text(0.1, 0.7, tissue_analysis['tissue_classification'], fontsize=12,
               transform=axes[1, 2].transAxes, wrap=True)
axes[1, 2].text(0.1, 0.5, f"Confidence: {tissue_analysis['confidence']}", fontsize=12,
               transform=axes[1, 2].transAxes)
axes[1, 2].text(0.1, 0.3, "Key Evidence:", fontsize=12, fontweight='bold',
               transform=axes[1, 2].transAxes)

evidence_text = f"• Epithelial: {tissue_analysis['key_percentages']['epithelial']:.1f}%\n"
evidence_text += f"• Immune: {tissue_analysis['key_percentages']['immune']:.1f}%\n"
evidence_text += f"• Stromal: {tissue_analysis['key_percentages']['stromal']:.1f}%"

axes[1, 2].text(0.1, 0.1, evidence_text, fontsize=10, transform=axes[1, 2].transAxes)
axes[1, 2].set_xlim(0, 1)
axes[1, 2].set_ylim(0, 1)
axes[1, 2].axis('off')
axes[1, 2].set_title('Tissue Analysis Summary', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '1_comprehensive_analysis.png'), dpi=300, bbox_inches='tight')
plt.close()

# Save comprehensive analysis report
analysis_report = {
    'sample_info': {
        'total_cells': len(df),
        'clusters_identified': len(df['cluster'].unique()),
        'analysis_date': '2026-02-14'
    },
    'clustering_results': {
        'method': 'K-means with PCA',
        'optimal_clusters': len(df['cluster'].unique()),
        'cluster_annotations': cluster_annotations
    },
    'cell_type_analysis': tissue_analysis,
    'marker_expression': cluster_markers.round(3).to_dict('index'),
    'conclusions': {
        'primary_finding': tissue_analysis['tissue_classification'],
        'confidence_level': tissue_analysis['confidence'],
        'clinical_relevance': tissue_analysis['reasoning']
    }
}

# Save the analysis report
with open(os.path.join(OUTPUT_DIR, '1_comprehensive_analysis_report.json'), 'w') as f:
    json.dump(analysis_report, f, indent=2)

print(f"\n=== Analysis Complete ===")
print(f"Annotated cell data saved to: {annotated_csv}")
print(f"Comprehensive analysis plot saved to: 1_comprehensive_analysis.png")
print(f"Analysis report saved to: 1_comprehensive_analysis_report.json")

# Generate summary markdown report
def generate_markdown_report():
    report = f"""# Spatial Proteomics Analysis Report

## Sample Overview
- **Total Cells Analyzed**: {tissue_analysis['total_cells']:,}
- **Clusters Identified**: {len(df['cluster'].unique())}
- **Analysis Date**: 2026-02-14

## Cell Type Composition

"""

    for cell_type, info in tissue_analysis['cell_type_distribution'].items():
        report += f"- **{cell_type}**: {info['count']} cells ({info['percentage']}%)\n"

    report += f"""
## Tissue Classification

**Primary Diagnosis**: {tissue_analysis['tissue_classification']}

**Confidence Level**: {tissue_analysis['confidence']}

**Reasoning**: {tissue_analysis['reasoning']}

## Key Findings

"""

    for indicator in tissue_analysis['tissue_indicators']:
        report += f"- {indicator}\n"

    report += f"""
## Cluster Annotations

"""

    for cluster_id, annotation in cluster_annotations.items():
        cluster_size = len(df[df['cluster'] == cluster_id])
        percentage = cluster_size / len(df) * 100
        report += f"- **Cluster {cluster_id}**: {annotation} ({cluster_size} cells, {percentage:.1f}%)\n"

    report += f"""
## Clinical Implications

Based on the cellular composition and spatial organization:

1. **Immune Infiltration**: {tissue_analysis['key_percentages']['immune']:.1f}% immune cells detected
2. **Epithelial Component**: {tissue_analysis['key_percentages']['epithelial']:.1f}% epithelial cells present
3. **Stromal Component**: {tissue_analysis['key_percentages']['stromal']:.1f}% stromal/other cells

## Methods

- **Segmentation**: UnMICST + S3segmenter pipeline
- **Quantification**: mcquant single-cell analysis
- **Clustering**: K-means clustering with PCA dimensionality reduction
- **Markers Used**: {len(cluster_markers.columns)} protein markers

## Files Generated

- `1_cell_annotated.csv`: Single-cell data with annotations
- `1_comprehensive_analysis.png`: Visualization summary
- `1_comprehensive_analysis_report.json`: Machine-readable results

"""

    return report

markdown_report = generate_markdown_report()
with open(os.path.join(OUTPUT_DIR, 'ANALYSIS_SUMMARY.md'), 'w') as f:
    f.write(markdown_report)

print(f"Summary report saved to: ANALYSIS_SUMMARY.md")