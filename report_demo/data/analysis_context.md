# Spatial Proteomics Analysis Context — 1.ome.tif

> This file provides queryable context for the AI agent about the demo analysis results.
> Source: `report_demo/outputs/MCMicro/one_core_demo/`

## Sample Overview

- **Input File**: `1.ome.tif` (588 MB OME-TIFF)
- **Type**: Single tissue core, spatial proteomics
- **Total Cells Analyzed**: 3,520
- **Markers**: 19 protein markers across 10 imaging cycles
- **Analysis Date**: 2026-02-14
- **Pipeline**: MCMicro (UnMICST → S3segmenter → mcquant → K-means/PCA → Annotation)

## Marker Panel (19 markers)

### Immune Markers
| Marker | Full Name | Role |
|--------|-----------|------|
| CD45 | Leukocyte common antigen | Pan-leukocyte marker |
| CD3D | T-cell receptor component | Pan T-cell marker |
| CD4 | T-helper cell marker | Helper/regulatory T cells |
| CD8A | Cytotoxic T-cell marker | Killer T cells |
| CD14 | Monocyte marker | Monocytes/macrophages |
| CD163 | Scavenger receptor | M2 macrophages |
| CD11B | Integrin alpha M | Myeloid cells |
| CD16 | Fc receptor | NK cells, neutrophils |
| FOXP3 | Forkhead box P3 | Regulatory T cells |
| CD66B | Granulocyte marker | Neutrophils |

### Structural Markers
| Marker | Full Name | Role |
|--------|-----------|------|
| KERATIN | Cytokeratin | Epithelial cells |
| SMA | Smooth muscle actin | Myofibroblasts, smooth muscle |
| ECAD | E-cadherin | Epithelial cell-cell adhesion |
| CD31 | PECAM-1 | Endothelial cells |

### Myeloid / Innate Markers
| Marker | Full Name | Role |
|--------|-----------|------|
| IBA1 | Ionized calcium-binding | Microglia/macrophages |
| ELANE | Neutrophil elastase | Neutrophils |
| CD57 | HNK-1 | NK cells, senescent T cells |

### Metabolic / Functional
| Marker | Full Name | Role |
|--------|-----------|------|
| VDAC1 | Voltage-dependent anion channel | Mitochondrial marker |
| NCAM | Neural cell adhesion molecule | NK cells, neural |

## Cell Type Composition

| Cell Type | Cluster | Count | Percentage | Key Markers |
|-----------|---------|-------|------------|-------------|
| Macrophages/Monocytes | 0 | 506 | 14.4% | CD14 (10,960), CD163 (4,657), IBA1 (3,369), CD4 (968) |
| Epithelial cells | 1 | 623 | 17.7% | ECAD (2,183), VDAC1 (2,702), NCAM (1,076), FOXP3 (381) |
| Stromal/Other cells | 2 | 2,391 | 67.9% | CD14 (2,673), ECAD (1,834), VDAC1 (2,456), CD163 (1,625) |

## Key Marker Expression by Cluster

### Cluster 0 — Macrophages/Monocytes (n=506)
- **Highest expression**: CD14 (10,960.09), CD163 (4,656.80), IBA1 (3,368.81)
- **Notable**: Very high CD14 — 4x higher than other clusters
- **Morphology**: Mean area 231.43 px² (largest cells), spatial center (1407, 1437)
- **Interpretation**: M2-polarized macrophages with strong CD163 and IBA1 co-expression

### Cluster 1 — Epithelial cells (n=623)
- **Highest expression**: ECAD (2,182.62), VDAC1 (2,701.84), NCAM (1,075.59)
- **Notable**: Highest ECAD and FOXP3 (380.85) among all clusters
- **Morphology**: Mean area 164.01 px², spatial center (1118, 1930) — lower region
- **Interpretation**: Epithelial cells with active cell-cell adhesion; FOXP3 may indicate nearby Tregs

### Cluster 2 — Stromal/Other cells (n=2,391)
- **Highest expression**: CD14 (2,672.85), ECAD (1,834.22), VDAC1 (2,456.17)
- **Notable**: Moderate expression across most markers — default/background population
- **Morphology**: Mean area 160.47 px², spatial center (1432, 1472) — central region
- **Interpretation**: Mixed stromal/mesenchymal population; likely includes fibroblasts

## Clustering Quality

- **Method**: K-means (k=3) with PCA dimensionality reduction
- **Silhouette Score**: 0.311 (moderate separation)
- **Note**: Modest silhouette suggests overlapping populations; higher k or alternative methods may improve resolution

## Tissue Classification

- **Primary Diagnosis**: Mixed tumor type — requires additional markers
- **Confidence**: Low-Moderate
- **Reasoning**: Mixed cellular composition with dominant stromal component (67.9%) and moderate immune infiltration (14.4%)

## Clinical Implications

1. **Immune microenvironment**: 14.4% macrophage/monocyte infiltration suggests an immunologically active tumor
2. **M2 macrophage polarization**: High CD163/CD14 ratio in Cluster 0 suggests immunosuppressive M2 macrophages
3. **Stromal dominance**: 67.9% stromal cells indicate a desmoplastic (fibrotic) microenvironment
4. **Metabolic activity**: VDAC1 consistently high across all populations — elevated mitochondrial activity
5. **Epithelial compartment**: Well-defined by ECAD expression, located in lower tissue region

## Data Files Available for Querying

| File | Content | Rows |
|------|---------|------|
| `quantification/1_cell.csv` | Raw per-cell intensities + morphology | 3,520 |
| `clustering/1_cell_clustered_cells.csv` | Cells with cluster + PCA coords | 3,520 |
| `analysis/1_cell_annotated.csv` | Cells with cluster + PCA + cell type | 3,520 |
| `clustering/1_cell_clustered_cluster_stats.csv` | Per-cluster summary stats | 3 |
| `clustering/1_cell_clustered_cluster_markers.csv` | Mean markers per cluster | 3 |
| `clustering/1_cell_clustering_summary.json` | Clustering metadata | — |
| `analysis/1_comprehensive_analysis_report.json` | Full machine-readable report | — |
| `analysis/ANALYSIS_SUMMARY.md` | Markdown analysis report | — |
| `PIPELINE_SUMMARY.json` | Top-level pipeline results | — |
