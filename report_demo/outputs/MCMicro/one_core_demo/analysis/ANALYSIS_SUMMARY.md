# Spatial Proteomics Analysis Report

## Sample Overview
- **Total Cells Analyzed**: 3,520
- **Clusters Identified**: 3
- **Analysis Date**: 2026-02-14

## Cell Type Composition

- **Stromal/Other cells**: 2391 cells (67.9%)
- **Epithelial cells**: 623 cells (17.7%)
- **Macrophages/Monocytes**: 506 cells (14.4%)

## Tissue Classification

**Primary Diagnosis**: Mixed Tumor Type - Further Analysis Needed

**Confidence Level**: Low

**Reasoning**: Mixed cellular composition requires additional markers for definitive classification

## Key Findings


## Cluster Annotations

- **Cluster 0**: Macrophages/Monocytes (506 cells, 14.4%)
- **Cluster 1**: Epithelial cells (623 cells, 17.7%)
- **Cluster 2**: Stromal/Other cells (2391 cells, 67.9%)

## Clinical Implications

Based on the cellular composition and spatial organization:

1. **Immune Infiltration**: 14.4% immune cells detected
2. **Epithelial Component**: 17.7% epithelial cells present
3. **Stromal Component**: 67.9% stromal/other cells

## Methods

- **Segmentation**: UnMICST + S3segmenter pipeline
- **Quantification**: mcquant single-cell analysis
- **Clustering**: K-means clustering with PCA dimensionality reduction
- **Markers Used**: 19 protein markers

## Files Generated

- `1_cell_annotated.csv`: Single-cell data with annotations
- `1_comprehensive_analysis.png`: Visualization summary
- `1_comprehensive_analysis_report.json`: Machine-readable results

