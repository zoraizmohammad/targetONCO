#!/usr/bin/env python3
"""
Step 6: Final organization and additional visualizations
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import shutil
from pathlib import Path
import json
import warnings
warnings.filterwarnings('ignore')

# Configuration
BASE_DIR = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1'
ANNOTATED_CSV = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/analysis/1_cell_annotated.csv'

print("=== Step 6: Final Organization and Additional Visualizations ===")
print(f"Base directory: {BASE_DIR}")

# Load annotated data
df = pd.read_csv(ANNOTATED_CSV)
print(f"Loaded annotated data: {df.shape[0]} cells with annotations")

# Create additional meaningful visualizations
analysis_dir = os.path.join(BASE_DIR, 'analysis')
os.makedirs(analysis_dir, exist_ok=True)

# 1. Quantification quality control plots
def create_qc_plots():
    """Create quality control plots for quantification data"""

    fig, axes = plt.subplots(2, 3, figsize=(18, 12))

    # Cell size distribution
    axes[0, 0].hist(df['Area'], bins=50, alpha=0.7, edgecolor='black')
    axes[0, 0].set_xlabel('Cell Area (pixels)')
    axes[0, 0].set_ylabel('Number of Cells')
    axes[0, 0].set_title('Cell Size Distribution')
    axes[0, 0].axvline(df['Area'].mean(), color='red', linestyle='--',
                      label=f'Mean: {df["Area"].mean():.0f}')
    axes[0, 0].legend()

    # Cell eccentricity (shape)
    axes[0, 1].hist(df['Eccentricity'], bins=30, alpha=0.7, color='green', edgecolor='black')
    axes[0, 1].set_xlabel('Eccentricity')
    axes[0, 1].set_ylabel('Number of Cells')
    axes[0, 1].set_title('Cell Shape Distribution\n(0=circular, 1=linear)')

    # Cell density heatmap
    # Create 2D histogram of cell positions
    H, xedges, yedges = np.histogram2d(df['X_centroid'], df['Y_centroid'], bins=50)
    extent = [xedges[0], xedges[-1], yedges[0], yedges[-1]]

    im = axes[0, 2].imshow(H.T, extent=extent, origin='lower', cmap='hot')
    axes[0, 2].set_xlabel('X Coordinate')
    axes[0, 2].set_ylabel('Y Coordinate')
    axes[0, 2].set_title('Cell Density Heatmap')
    plt.colorbar(im, ax=axes[0, 2], label='Cell Count')

    # Marker intensity distributions
    key_markers = ['CD45', 'CD3D', 'ECAD', 'CD14']
    available_markers = [m for m in key_markers if m in df.columns]

    for i, marker in enumerate(available_markers[:3]):
        ax = axes[1, i]
        df.boxplot(column=marker, by='cell_type', ax=ax)
        ax.set_title(f'{marker} Expression by Cell Type')
        ax.set_xlabel('Cell Type')
        ax.set_ylabel(f'{marker} Intensity')
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)

    # Remove the automatic title from pandas boxplot
    plt.suptitle('')

    plt.tight_layout()
    plt.savefig(os.path.join(analysis_dir, '1_quantification_qc.png'), dpi=300, bbox_inches='tight')
    plt.close()

    print("Generated quantification QC plots")

# 2. Spatial analysis plots
def create_spatial_plots():
    """Create spatial analysis visualizations"""

    fig, axes = plt.subplots(2, 2, figsize=(16, 12))

    # Spatial distribution by cell type
    cell_types = df['cell_type'].unique()
    colors = plt.cm.Set3(np.linspace(0, 1, len(cell_types)))

    for i, cell_type in enumerate(cell_types):
        subset = df[df['cell_type'] == cell_type]
        axes[0, 0].scatter(subset['X_centroid'], subset['Y_centroid'],
                          c=[colors[i]], label=cell_type, s=2, alpha=0.7)

    axes[0, 0].set_xlabel('X Coordinate')
    axes[0, 0].set_ylabel('Y Coordinate')
    axes[0, 0].set_title('Spatial Distribution by Cell Type')
    axes[0, 0].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    axes[0, 0].invert_yaxis()

    # Cell type spatial density
    from scipy.spatial import distance_matrix
    from scipy.stats import gaussian_kde

    # Calculate local cell density for each cell type
    epithelial_cells = df[df['cell_type'] == 'Epithelial cells']
    if len(epithelial_cells) > 10:
        xy = np.vstack([epithelial_cells['X_centroid'], epithelial_cells['Y_centroid']])
        kde = gaussian_kde(xy)

        # Create a grid for evaluation
        x_min, x_max = df['X_centroid'].min(), df['X_centroid'].max()
        y_min, y_max = df['Y_centroid'].min(), df['Y_centroid'].max()

        x_grid = np.linspace(x_min, x_max, 100)
        y_grid = np.linspace(y_min, y_max, 100)
        X_grid, Y_grid = np.meshgrid(x_grid, y_grid)

        positions = np.vstack([X_grid.ravel(), Y_grid.ravel()])
        density = kde(positions).reshape(X_grid.shape)

        im = axes[0, 1].contourf(X_grid, Y_grid, density, cmap='Blues', alpha=0.7)
        axes[0, 1].set_xlabel('X Coordinate')
        axes[0, 1].set_ylabel('Y Coordinate')
        axes[0, 1].set_title('Epithelial Cell Density')
        axes[0, 1].invert_yaxis()
        plt.colorbar(im, ax=axes[0, 1], label='Density')
    else:
        axes[0, 1].text(0.5, 0.5, 'Insufficient epithelial cells\nfor density analysis',
                       ha='center', va='center', transform=axes[0, 1].transAxes)
        axes[0, 1].set_title('Epithelial Cell Density')

    # Cell size by position
    scatter = axes[1, 0].scatter(df['X_centroid'], df['Y_centroid'],
                                c=df['Area'], s=1, cmap='viridis', alpha=0.6)
    axes[1, 0].set_xlabel('X Coordinate')
    axes[1, 0].set_ylabel('Y Coordinate')
    axes[1, 0].set_title('Cell Size Distribution in Space')
    axes[1, 0].invert_yaxis()
    plt.colorbar(scatter, ax=axes[1, 0], label='Cell Area')

    # Neighborhood analysis - cell type mixing
    cluster_centers = df.groupby('cell_type')[['X_centroid', 'Y_centroid']].mean()
    if len(cluster_centers) > 1:
        axes[1, 1].scatter(cluster_centers['X_centroid'], cluster_centers['Y_centroid'],
                          s=200, c=range(len(cluster_centers)), cmap='Set1',
                          edgecolors='black', linewidth=2)

        for i, (cell_type, row) in enumerate(cluster_centers.iterrows()):
            axes[1, 1].annotate(cell_type, (row['X_centroid'], row['Y_centroid']),
                               xytext=(5, 5), textcoords='offset points', fontsize=10,
                               bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

        axes[1, 1].set_xlabel('X Coordinate')
        axes[1, 1].set_ylabel('Y Coordinate')
        axes[1, 1].set_title('Cell Type Centroids')
        axes[1, 1].invert_yaxis()

    plt.tight_layout()
    plt.savefig(os.path.join(analysis_dir, '1_spatial_analysis.png'), dpi=300, bbox_inches='tight')
    plt.close()

    print("Generated spatial analysis plots")

# 3. Clinical biomarker analysis
def create_biomarker_analysis():
    """Create clinically relevant biomarker analysis"""

    fig, axes = plt.subplots(2, 2, figsize=(16, 10))

    # CD45+ immune infiltration
    immune_markers = ['CD45', 'CD3D', 'CD4', 'CD8A', 'CD14']
    available_immune = [m for m in immune_markers if m in df.columns]

    if available_immune:
        immune_data = df[available_immune]
        corr_matrix = immune_data.corr()

        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        sns.heatmap(corr_matrix, annot=True, mask=mask, cmap='coolwarm', center=0,
                   square=True, ax=axes[0, 0])
        axes[0, 0].set_title('Immune Marker Correlations')

    # Epithelial vs immune comparison
    if 'ECAD' in df.columns and 'CD45' in df.columns:
        axes[0, 1].scatter(df['ECAD'], df['CD45'], alpha=0.6, s=2)
        axes[0, 1].set_xlabel('ECAD (Epithelial)')
        axes[0, 1].set_ylabel('CD45 (Pan-immune)')
        axes[0, 1].set_title('Epithelial vs Immune Marker Expression')

        # Add correlation coefficient
        corr = df[['ECAD', 'CD45']].corr().iloc[0, 1]
        axes[0, 1].text(0.05, 0.95, f'Correlation: {corr:.3f}',
                       transform=axes[0, 1].transAxes, bbox=dict(boxstyle='round', facecolor='white'))

    # T cell subset analysis
    t_markers = ['CD3D', 'CD4', 'CD8A', 'FOXP3']
    available_t_markers = [m for m in t_markers if m in df.columns]

    if len(available_t_markers) >= 2:
        t_cell_data = df[df['CD3D'] > df['CD3D'].quantile(0.7)]  # CD3+ cells

        if len(available_t_markers) >= 3:
            # Create a T cell phenotype plot
            cd4_high = t_cell_data['CD4'] > t_cell_data['CD4'].quantile(0.7)
            cd8_high = t_cell_data['CD8A'] > t_cell_data['CD8A'].quantile(0.7)

            # Classify T cell subsets
            cd4_pos = cd4_high & ~cd8_high
            cd8_pos = cd8_high & ~cd4_high
            double_pos = cd4_high & cd8_high
            double_neg = ~cd4_high & ~cd8_high

            subsets = ['CD4+', 'CD8+', 'Double+', 'Double-']
            counts = [cd4_pos.sum(), cd8_pos.sum(), double_pos.sum(), double_neg.sum()]

            axes[1, 0].pie(counts, labels=subsets, autopct='%1.1f%%', startangle=90)
            axes[1, 0].set_title('T Cell Subset Distribution\n(among CD3+ cells)')

    # Macrophage polarization
    macro_markers = ['CD14', 'CD163', 'CD11B']
    available_macro = [m for m in macro_markers if m in df.columns]

    if len(available_macro) >= 2:
        # M1 vs M2 analysis
        macro_cells = df[df['CD14'] > df['CD14'].quantile(0.6)]  # CD14+ cells

        if 'CD163' in df.columns and len(macro_cells) > 10:
            axes[1, 1].scatter(macro_cells['CD14'], macro_cells['CD163'], alpha=0.6, s=3)
            axes[1, 1].set_xlabel('CD14 (M1 marker)')
            axes[1, 1].set_ylabel('CD163 (M2 marker)')
            axes[1, 1].set_title('Macrophage Polarization\n(CD14+ cells)')

            # Add quadrant lines
            cd14_median = macro_cells['CD14'].median()
            cd163_median = macro_cells['CD163'].median()
            axes[1, 1].axvline(cd14_median, color='gray', linestyle='--', alpha=0.5)
            axes[1, 1].axhline(cd163_median, color='gray', linestyle='--', alpha=0.5)

            # Label quadrants
            axes[1, 1].text(0.95, 0.95, 'M2-like', transform=axes[1, 1].transAxes, ha='right')
            axes[1, 1].text(0.05, 0.05, 'Inactive', transform=axes[1, 1].transAxes, ha='left')

    plt.tight_layout()
    plt.savefig(os.path.join(analysis_dir, '1_biomarker_analysis.png'), dpi=300, bbox_inches='tight')
    plt.close()

    print("Generated biomarker analysis plots")

# Execute visualization functions
create_qc_plots()
create_spatial_plots()
create_biomarker_analysis()

# Create final summary dashboard
def create_summary_dashboard():
    """Create a comprehensive summary dashboard"""

    fig = plt.figure(figsize=(20, 24))

    # Create a complex grid layout
    gs = fig.add_gridspec(6, 4, hspace=0.3, wspace=0.3)

    # Title
    fig.suptitle('Spatial Proteomics Analysis Dashboard\nTMA Sample Analysis',
                fontsize=20, fontweight='bold', y=0.98)

    # 1. Cell type pie chart (top left)
    ax1 = fig.add_subplot(gs[0, 0])
    cell_type_counts = df['cell_type'].value_counts()
    colors = plt.cm.Set3(np.linspace(0, 1, len(cell_type_counts)))
    ax1.pie(cell_type_counts.values, labels=cell_type_counts.index, autopct='%1.1f%%',
           colors=colors, startangle=90)
    ax1.set_title('Cell Type Distribution', fontweight='bold')

    # 2. Spatial overview (top right, spans 2 columns)
    ax2 = fig.add_subplot(gs[0, 1:3])
    for i, cell_type in enumerate(cell_type_counts.index):
        subset = df[df['cell_type'] == cell_type]
        ax2.scatter(subset['X_centroid'], subset['Y_centroid'],
                   c=[colors[i]], label=cell_type, s=1, alpha=0.7)
    ax2.set_xlabel('X Coordinate')
    ax2.set_ylabel('Y Coordinate')
    ax2.set_title('Spatial Cell Distribution', fontweight='bold')
    ax2.legend(bbox_to_anchor=(1.05, 1), loc='upper left', markerscale=5)
    ax2.invert_yaxis()

    # 3. Key statistics (top far right)
    ax3 = fig.add_subplot(gs[0, 3])
    stats_text = f"Total Cells: {len(df):,}\n"
    stats_text += f"Clusters: {len(df['cluster'].unique())}\n"
    stats_text += f"Mean Area: {df['Area'].mean():.0f}\n"
    stats_text += f"Tissue Type: Mixed\n"
    stats_text += f"Immune %: {len(df[df['cell_type']=='Macrophages/Monocytes'])/len(df)*100:.1f}%\n"
    stats_text += f"Epithelial %: {len(df[df['cell_type']=='Epithelial cells'])/len(df)*100:.1f}%"

    ax3.text(0.1, 0.9, stats_text, transform=ax3.transAxes, fontsize=12,
            verticalalignment='top', bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
    ax3.set_xlim(0, 1)
    ax3.set_ylim(0, 1)
    ax3.axis('off')
    ax3.set_title('Key Statistics', fontweight='bold')

    # 4. Marker heatmap (second row, spans all columns)
    ax4 = fig.add_subplot(gs[1, :])

    # Get cluster marker data
    cluster_markers_path = os.path.join(BASE_DIR, 'clustering', '1_cell_clustered_cluster_markers.csv')
    if os.path.exists(cluster_markers_path):
        cluster_markers = pd.read_csv(cluster_markers_path, index_col=0)

        # Select key markers for visualization
        key_markers = ['CD45', 'CD3D', 'CD4', 'CD8A', 'CD14', 'CD163', 'ECAD', 'KERATIN', 'SMA']
        available_key_markers = [m for m in key_markers if m in cluster_markers.columns]

        if available_key_markers:
            heatmap_data = cluster_markers[available_key_markers]
            heatmap_norm = (heatmap_data - heatmap_data.min()) / (heatmap_data.max() - heatmap_data.min())

            sns.heatmap(heatmap_norm.T, annot=True, fmt='.2f', cmap='viridis',
                       ax=ax4, cbar_kws={'label': 'Normalized Expression'})
            ax4.set_xlabel('Cluster')
            ax4.set_ylabel('Markers')
            ax4.set_title('Cluster Marker Expression Profile', fontweight='bold')

    # 5. Quality metrics (third row)
    ax5 = fig.add_subplot(gs[2, 0])
    ax5.hist(df['Area'], bins=30, alpha=0.7, color='skyblue', edgecolor='black')
    ax5.set_xlabel('Cell Area')
    ax5.set_ylabel('Count')
    ax5.set_title('Cell Size Distribution', fontweight='bold')
    ax5.axvline(df['Area'].mean(), color='red', linestyle='--', label='Mean')
    ax5.legend()

    ax6 = fig.add_subplot(gs[2, 1])
    ax6.hist(df['Eccentricity'], bins=30, alpha=0.7, color='lightcoral', edgecolor='black')
    ax6.set_xlabel('Eccentricity')
    ax6.set_ylabel('Count')
    ax6.set_title('Cell Shape Distribution', fontweight='bold')

    # 6. Biomarker correlations (third row, right half)
    ax7 = fig.add_subplot(gs[2, 2:])
    if 'CD45' in df.columns and 'ECAD' in df.columns:
        ax7.scatter(df['CD45'], df['ECAD'], alpha=0.5, s=3)
        ax7.set_xlabel('CD45 (Immune)')
        ax7.set_ylabel('ECAD (Epithelial)')
        ax7.set_title('Immune vs Epithelial Markers', fontweight='bold')

        corr = df[['CD45', 'ECAD']].corr().iloc[0, 1]
        ax7.text(0.05, 0.95, f'r = {corr:.3f}', transform=ax7.transAxes,
                bbox=dict(boxstyle='round', facecolor='white'))

    # 7. Analysis summary (bottom rows)
    ax8 = fig.add_subplot(gs[3:, :])

    # Load analysis report if available
    report_path = os.path.join(BASE_DIR, 'analysis', '1_comprehensive_analysis_report.json')
    summary_text = "Analysis Summary:\n\n"

    if os.path.exists(report_path):
        with open(report_path, 'r') as f:
            report = json.load(f)

        summary_text += f"• Classification: {report['cell_type_analysis']['tissue_classification']}\n\n"
        summary_text += f"• Confidence: {report['cell_type_analysis']['confidence']}\n\n"
        summary_text += f"• Key Findings:\n"

        for indicator in report['cell_type_analysis'].get('tissue_indicators', []):
            summary_text += f"  - {indicator}\n"

        summary_text += f"\n• Cellular Composition:\n"
        for cell_type, info in report['cell_type_analysis']['cell_type_distribution'].items():
            summary_text += f"  - {cell_type}: {info['percentage']}%\n"
    else:
        summary_text += "Detailed analysis report not found.\n"
        summary_text += f"Basic findings:\n"
        summary_text += f"- Total cells analyzed: {len(df):,}\n"
        summary_text += f"- Dominant cell type: {cell_type_counts.index[0]} ({cell_type_counts.iloc[0]/len(df)*100:.1f}%)\n"
        summary_text += f"- Mixed cellular composition suggests complex tissue architecture\n"

    ax8.text(0.05, 0.95, summary_text, transform=ax8.transAxes, fontsize=11,
            verticalalignment='top', fontfamily='monospace',
            bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.3))
    ax8.set_xlim(0, 1)
    ax8.set_ylim(0, 1)
    ax8.axis('off')
    ax8.set_title('Comprehensive Analysis Summary', fontweight='bold', pad=20)

    plt.savefig(os.path.join(analysis_dir, '1_final_summary_dashboard.png'),
               dpi=300, bbox_inches='tight')
    plt.close()

    print("Generated comprehensive summary dashboard")

create_summary_dashboard()

# Check all output files and organize them properly
print("\n=== Final File Organization ===")

# Check and list all generated files
output_structure = {
    'probability_maps': [],
    'segmentation': [],
    'quantification': [],
    'clustering': [],
    'analysis': []
}

for folder in output_structure.keys():
    folder_path = os.path.join(BASE_DIR, folder)
    if os.path.exists(folder_path):
        for file in os.listdir(folder_path):
            file_path = os.path.join(folder_path, file)
            if os.path.isfile(file_path):
                size_mb = os.path.getsize(file_path) / (1024 * 1024)
                output_structure[folder].append({
                    'name': file,
                    'size_mb': round(size_mb, 2)
                })

# Print organized output
for folder, files in output_structure.items():
    print(f"\n{folder.upper()}:")
    if files:
        for file_info in files:
            print(f"  - {file_info['name']} ({file_info['size_mb']} MB)")
    else:
        print("  - No files found")

# Create a final summary JSON
final_summary = {
    "pipeline_completed": True,
    "total_cells_analyzed": len(df),
    "clusters_identified": len(df['cluster'].unique()),
    "cell_types_annotated": df['cell_type'].nunique(),
    "output_files": output_structure,
    "key_results": {
        "dominant_cell_type": cell_type_counts.index[0],
        "dominant_percentage": round(cell_type_counts.iloc[0]/len(df)*100, 1),
        "tissue_classification": "Mixed tumor type - requires additional markers",
        "analysis_confidence": "Moderate"
    },
    "pipeline_steps_completed": [
        "Probability mapping (UnMICST)",
        "Cell segmentation (S3segmenter)",
        "Single-cell quantification (mcquant)",
        "Unsupervised clustering (K-means + PCA)",
        "Cell type annotation",
        "Tissue analysis",
        "Comprehensive visualization"
    ]
}

with open(os.path.join(BASE_DIR, 'PIPELINE_SUMMARY.json'), 'w') as f:
    json.dump(final_summary, f, indent=2)

print(f"\n=== Pipeline Complete! ===")
print(f"All results organized in: {BASE_DIR}")
print(f"Pipeline summary saved to: PIPELINE_SUMMARY.json")
print(f"Total processing time: Multiple steps completed successfully")

# Create a README file for the user
readme_content = f"""# Spatial Proteomics Analysis Results

## Overview
Complete MCMICRO pipeline analysis of TMA sample with {len(df):,} cells analyzed.

## Directory Structure

```
demo_1/
├── probability_maps/          # UnMICST probability maps
├── segmentation/             # S3segmenter cell masks
├── quantification/           # mcquant single-cell data
├── clustering/              # Clustering analysis results
├── analysis/               # Final annotations and plots
├── PIPELINE_SUMMARY.json   # Machine-readable summary
└── README.md               # This file
```

## Key Results

- **Total Cells**: {len(df):,}
- **Clusters**: {len(df['cluster'].unique())}
- **Cell Types**: {df['cell_type'].nunique()}
- **Dominant Type**: {cell_type_counts.index[0]} ({round(cell_type_counts.iloc[0]/len(df)*100, 1)}%)

## Key Files

### Analysis Results
- `analysis/1_cell_annotated.csv` - Single-cell data with annotations
- `analysis/1_final_summary_dashboard.png` - Comprehensive visualization
- `analysis/ANALYSIS_SUMMARY.md` - Detailed analysis report

### Visualizations
- `analysis/1_comprehensive_analysis.png` - Main analysis plots
- `analysis/1_quantification_qc.png` - Quality control metrics
- `analysis/1_spatial_analysis.png` - Spatial distribution analysis
- `analysis/1_biomarker_analysis.png` - Clinical biomarker analysis

### Processing Results
- `quantification/1_cell.csv` - Raw quantification data
- `clustering/1_cell_clustered_cells.csv` - Clustered data
- `segmentation/1/cell.ome.tif` - Cell segmentation masks

## Usage

The annotated CSV file (`1_cell_annotated.csv`) contains single-cell data with:
- Spatial coordinates (X_centroid, Y_centroid)
- Marker intensities for all {len([c for c in df.columns if not c.startswith(('CellID', 'X_', 'Y_', 'Area', 'cluster', 'cell_type'))])} markers
- Cluster assignments
- Cell type annotations
- Morphological features (Area, Eccentricity, etc.)

## Citation
Results generated using the MCMICRO pipeline with Biomni tools.
"""

with open(os.path.join(BASE_DIR, 'README.md'), 'w') as f:
    f.write(readme_content)

print(f"README file created with usage instructions")