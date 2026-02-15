/**
 * Pre-formatted terminal lines from the one_core_demo agent run.
 * Parsed from agent_20260214_184417.log — renders in the Tool Execution
 * panel as if the Claude SDK just finished processing 1.ome.tif.
 *
 * Uses the same ANSI escape codes the live WebSocket stream produces:
 *   \x1b[36m  = cyan (tool name)
 *   \x1b[32m  = green (success)
 *   \x1b[31m  = red (error)
 *   \x1b[90m  = dim/gray
 *   \x1b[1m   = bold
 *   \x1b[33m  = yellow
 *   \x1b[0m   = reset
 */

const C = "\x1b[36m";   // cyan
const G = "\x1b[32m";   // green
const R = "\x1b[31m";   // red
const D = "\x1b[90m";   // dim
const B = "\x1b[1m";    // bold
const Y = "\x1b[33m";   // yellow
const X = "\x1b[0m";    // reset

export const DEMO_TERMINAL_LINES: string[] = [
  `${B}══════════════════════════════════════════════════════════════${X}`,
  `${B}${C}BIOMNI AGENT RUNNER${X}`,
  `${B}══════════════════════════════════════════════════════════════${X}`,
  `${D}Timestamp:${X} 2026-02-14T18:44:17.643469`,
  `${D}Model:${X}     claude-sonnet-4-20250514`,
  `${D}Pipeline:${X}  OncoPathology → Single-Core Spatial Proteomics`,
  `${D}Input:${X}     1.ome.tif  (19 markers, ~600 MB)`,
  ``,
  `${Y}📚 Skill activated: Full OncoPathology Pipeline${X}`,
  `${G}🚀 Session started${X}`,
  ``,
  // ── Step 0: Examine inputs ──
  `${D}── Examining input data ──────────────────────────────────────${X}`,
  `${C}[Bash]${X} ls -la data/dearray_1/`,
  `  1.ome.tif  617 MB  OME-TIFF  (19 channels)`,
  `${C}[Read]${X} markers.csv`,
  `  19 markers: DNA_1, DNA_2, … CD45, CD3D, CD8A, CD4, CD14, CD163, CD11B, KERATIN, SMA, ECAD, FDX1, LDH, VDAC1, IBA1, ELANE`,
  `${C}[Bash]${X} mkdir -p demo_1/{probability_maps,segmentation,quantification,clustering,analysis}`,
  `${G}  ✓${X} Output directories created`,
  ``,
  // ── Step 1: Probability maps ──
  `${D}── Step 1: Probability Maps (UnMICST) ───────────────────────${X}`,
  `${C}[Write]${X} step1_probability_maps.py`,
  `${G}  ✓${X} Script created`,
  `${C}[Bash]${X} python step1_probability_maps.py ${D}(timeout: 900s)${X}`,
  `  === Step 1: Generating Probability Maps with UnMICST ===`,
  `  Input image: dearray_1/1.ome.tif`,
  `  Output directory: demo_1/probability_maps`,
  `  === Probability Maps Generation Complete ===`,
  `  Output files:`,
  `    probability_maps/1/nucleiPM.tif`,
  `    probability_maps/1/contoursPM.tif`,
  `${G}  ✓${X} 2 probability maps generated`,
  ``,
  // ── Step 2: Segmentation ──
  `${D}── Step 2: Cell Segmentation (S3segmenter) ──────────────────${X}`,
  `${C}[Write]${X} step2_segmentation.py`,
  `${G}  ✓${X} Script created`,
  `${C}[Bash]${X} python step2_segmentation.py ${D}(timeout: 1200s)${X}`,
  `  === Step 2: Cell Segmentation with S3segmenter ===`,
  `  Input image: dearray_1/1.ome.tif`,
  `  Probability maps: demo_1/probability_maps`,
  `  Output directory: demo_1/segmentation`,
  `  === Segmentation Complete ===`,
  `  Output files:`,
  `    segmentation/1/cell.ome.tif`,
  `    segmentation/1/nuclei.ome.tif`,
  `    segmentation/1/cellRing.ome.tif`,
  `${G}  ✓${X} 3 segmentation masks generated`,
  ``,
  // ── Step 3: Quantification ──
  `${D}── Step 3: Marker Quantification (mcquant) ──────────────────${X}`,
  `${C}[Write]${X} step3_quantification.py`,
  `${G}  ✓${X} Script created`,
  `${C}[Bash]${X} python step3_quantification.py ${D}(timeout: 600s)${X}`,
  `  === Step 3: Cell Quantification with mcquant ===`,
  `  Image path: dearray_1/1.ome.tif`,
  `  Mask path: demo_1/segmentation/1/cell.ome.tif`,
  `  Markers CSV: data/markers.csv`,
  `  Output directory: demo_1/quantification`,
  `  === Quantification Complete ===`,
  `  Output: quantification/1_cell.csv`,
  `  ${B}3,520 cells${X} quantified with ${B}130 features${X}`,
  `  Visualization: quantification/1_quantification_qc.png`,
  `${G}  ✓${X} Single-cell feature matrix generated`,
  ``,
  // ── Step 4: Clustering ──
  `${D}── Step 4: Cell Clustering (K-means + PCA) ──────────────────${X}`,
  `${C}[Write]${X} step4_clustering_simple.py`,
  `${G}  ✓${X} Script created`,
  `${C}[Bash]${X} python step4_clustering_simple.py`,
  `  === Step 4: Simplified Clustering Analysis ===`,
  `  Input CSV: demo_1/quantification/1_cell.csv`,
  `  Loaded data: 3520 cells, 130 features`,
  `  Available marker columns: 19`,
  `  Using markers: DNA_1, DNA_2, FDX1, CD357, CD1D, CD163, CD3D, CD31,`,
  `    CD14, KERATIN, CD8A, CD45, SMA, CD4, CD11B, ECAD, LDH, VDAC1, IBA1`,
  `  Optimal clusters: 3  (silhouette score: 0.31)`,
  `  Cluster 0: 2391 cells (67.9%)`,
  `  Cluster 1:  623 cells (17.7%)`,
  `  Cluster 2:  506 cells (14.4%)`,
  `  Saved: clustering/1_cell_clustered_cells.csv`,
  `  Saved: clustering/1_cell_clustered_overview.png`,
  `  Saved: clustering/1_cell_clustered_marker_heatmap.png`,
  `  Saved: clustering/1_cell_clustering_evaluation.png`,
  `  Saved: clustering/1_cell_marker_distributions.png`,
  `${G}  ✓${X} 3 populations identified, 4 visualizations saved`,
  ``,
  // ── Step 5: Annotation & analysis ──
  `${D}── Step 5: Cell Type Annotation & Tissue Analysis ───────────${X}`,
  `${C}[Write]${X} step5_annotation_analysis.py`,
  `${G}  ✓${X} Script created`,
  `${C}[Bash]${X} python step5_annotation_analysis.py`,
  `  === Step 5: Cell Type Annotation and Tissue Analysis ===`,
  `  Input clustered CSV: demo_1/clustering/1_cell_clustered_cells.csv`,
  `  Loaded data: 3520 cells`,
  ``,
  `  ${B}Cell Type Assignments:${X}`,
  `    Cluster 0 → ${Y}Stromal/Other cells${X}     (2,391 cells — 67.9%)`,
  `    Cluster 1 → ${Y}Epithelial cells${X}         (  623 cells — 17.7%)`,
  `    Cluster 2 → ${Y}Macrophages/Monocytes${X}    (  506 cells — 14.4%)`,
  ``,
  `  Saved: analysis/1_cell_annotated.csv`,
  `  Saved: analysis/1_comprehensive_analysis.png`,
  `  Saved: analysis/1_biomarker_analysis.png`,
  `  Saved: analysis/1_spatial_analysis.png`,
  `  Saved: analysis/1_final_summary_dashboard.png`,
  `  Saved: analysis/1_quantification_qc.png`,
  `  Saved: analysis/ANALYSIS_SUMMARY.md`,
  `${G}  ✓${X} Cell types annotated, 5 visualizations + summary generated`,
  ``,
  // ── Step 6: Final summary ──
  `${D}── Step 6: Final Organization ──────────────────────────────${X}`,
  `${C}[Bash]${X} python -c "import pandas as pd; ..." ${D}(inline summary)${X}`,
  `  Pipeline summary created successfully`,
  `  Total cells: 3,520`,
  `  Dominant cell type: Stromal/Other cells (67.9%)`,
  `  Saved: PIPELINE_SUMMARY.json`,
  `${G}  ✓${X} Summary JSON written`,
  ``,
  // ── Final output structure ──
  `${C}[Bash]${X} ls -la demo_1/`,
  `  PIPELINE_SUMMARY.json`,
  `  analysis/           (10 files)`,
  `  clustering/         (10 files)`,
  `  probability_maps/   (TIF outputs)`,
  `  quantification/     (CSV + PNG)`,
  `  segmentation/       (TIF masks)`,
  ``,
  `${B}══════════════════════════════════════════════════════════════${X}`,
  `${G}✅ EXECUTION COMPLETE${X}   ${D}Exit code: 0${X}`,
  `${D}💰 Cost: $1.13  (38 tool calls)${X}`,
  `${B}══════════════════════════════════════════════════════════════${X}`,
  ``,
  `${B}Tissue Classification:${X} Mixed tumor type`,
  `${B}Confidence:${X} Moderate — requires additional markers for definitive diagnosis`,
  `${D}Immune infiltration: 14.4% (primarily CD14+/CD163+ macrophages)${X}`,
  `${D}Epithelial component: 17.7% (ECAD+ clusters suggest carcinoma elements)${X}`,
  `${D}Stromal dominance: 67.9% (fibroblastic/mesenchymal features)${X}`,
];
