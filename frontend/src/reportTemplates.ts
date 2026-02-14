/**
 * Pipeline report templates.
 *
 * Each template defines the stage sections a pipeline report contains.
 * When the pipeline runs, images are matched to stages by prefix/label.
 * The EXAMPLE_MCMICRO_REPORT is pre-populated with the demo images from
 * report_outputs/MCMicro/ so there's always something to show.
 */

import type { PipelineId } from "./types";

/** Cache-bust static images when template changes */
const V = "?v=2";

/* ── Stage template ──────────────────────────────────── */

export interface StageImage {
  src: string;       // URL path (served via /api/data/)
  caption: string;
  type?: "image" | "html";  // default "image"; "html" = interactive 3D view
}

export interface ReportStage {
  id: string;
  stageNumber: number;
  title: string;
  description: string;
  images: StageImage[];
}

export interface PipelineReport {
  id: string;
  pipeline: PipelineId;
  title: string;
  timestamp: number;
  summary: string;
  stages: ReportStage[];
}

/* ── MCMicro stage definitions ───────────────────────── */

const MCMICRO_STAGES: Omit<ReportStage, "images">[] = [
  {
    id: "stitched",
    stageNumber: 1,
    title: "Image Stitching",
    description:
      "Raw microscope tiles are registered and stitched into a single multi-channel image using ASHLAR. Each stitch below represents a different channel composite.",
  },
  {
    id: "tma",
    stageNumber: 2,
    title: "TMA Dearraying",
    description:
      "Tissue microarray cores are identified and extracted using UNetCoreograph. Core centroids are detected and individual cores are cropped for downstream analysis.",
  },
  {
    id: "probmap",
    stageNumber: 3,
    title: "Probability Maps",
    description:
      "UnMicst generates nuclei and contour probability maps from the DNA channel, predicting where cell boundaries lie at each pixel. Maps are generated for both individual cores and the full TMA.",
  },
  {
    id: "segmentation",
    stageNumber: 4,
    title: "Cell Segmentation",
    description:
      "S3Segmenter uses the probability maps to produce labeled segmentation masks — each cell gets a unique ID. Nuclear morphology features are extracted.",
  },
  {
    id: "quantification",
    stageNumber: 5,
    title: "Marker Quantification",
    description:
      "mcquant measures per-cell intensities for every marker channel across the segmentation mask, producing a single-cell feature matrix with marker correlations.",
  },
  {
    id: "clustering",
    stageNumber: 6,
    title: "Cell Clustering & Annotation",
    description:
      "Cells are clustered by marker expression using PhenoGraph/Leiden and projected into UMAP space. Cell types are annotated and spatial distributions are mapped across the tissue.",
  },
  {
    id: "visualization",
    stageNumber: 7,
    title: "3D Visualization",
    description:
      "Interactive 3D views of the tissue. The cell point cloud renders every cell in spatial x/y with marker intensity as height; the volume render shows multi-channel fluorescence as a pseudo-3D projection. Open each view in a new tab to orbit, zoom, and switch markers.",
  },
];

/* ── Example MCMicro report (pre-populated with report_outputs/ images) ── */

export const EXAMPLE_MCMICRO_REPORT: PipelineReport = {
  id: "example-mcmicro-chl1",
  pipeline: "mcmicro",
  title: "cHL1 MIBI — Spatial Proteomics Analysis",
  timestamp: Date.now(),
  summary:
    "Complete MCMicro pipeline analysis of a classical Hodgkin lymphoma (cHL) tissue microarray " +
    "imaged with MIBI-TOF (Multiplexed Ion Beam Imaging). The 40-channel panel includes immune " +
    "markers (CD45, CD3D, CD8A, CD4, CD163), structural markers (KERATIN, SMA, ECAD), and " +
    "metabolic markers (FDX1, LDH, VDAC1). Segmentation identified cell populations across 4 TMA " +
    "cores, and clustering revealed distinct immune and stromal compartments with spatial mapping " +
    "of cell type distributions and marker expression patterns.",
  stages: [
    {
      ...MCMICRO_STAGES[0],
      images: [
        { src: `/api/data/MCMicro/1Stitched/stitch_1.png${V}`, caption: "Channel composite 1" },
        { src: `/api/data/MCMicro/1Stitched/stitch_2.png${V}`, caption: "Channel composite 2" },
        { src: `/api/data/MCMicro/1Stitched/stitch_3.png${V}`, caption: "Channel composite 3" },
        { src: `/api/data/MCMicro/1Stitched/stitch_4.png${V}`, caption: "Channel composite 4" },
      ],
    },
    {
      ...MCMICRO_STAGES[1],
      images: [
        { src: `/api/data/MCMicro/2TMA_dearrayed/centroids.png${V}`, caption: "Detected core centroids" },
        { src: `/api/data/MCMicro/2TMA_dearrayed/core_1.png${V}`, caption: "Core 1" },
        { src: `/api/data/MCMicro/2TMA_dearrayed/core_2.png${V}`, caption: "Core 2" },
        { src: `/api/data/MCMicro/2TMA_dearrayed/core_3.png${V}`, caption: "Core 3" },
        { src: `/api/data/MCMicro/2TMA_dearrayed/core_4.png${V}`, caption: "Core 4" },
      ],
    },
    {
      ...MCMICRO_STAGES[2],
      images: [
        { src: `/api/data/MCMicro/3probabilitymap/full_TMA_nuclei.png${V}`, caption: "Full TMA — nuclei probability" },
        { src: `/api/data/MCMicro/3probabilitymap/full_TMA_contours.png${V}`, caption: "Full TMA — contour probability" },
        { src: `/api/data/MCMicro/3probabilitymap/nuclei_pm.png${V}`, caption: "Single core — nuclei probability" },
        { src: `/api/data/MCMicro/3probabilitymap/contours_pm.png${V}`, caption: "Single core — contour probability" },
      ],
    },
    {
      ...MCMICRO_STAGES[3],
      images: [
        { src: `/api/data/MCMicro/4segmentation/segmentation1.png${V}`, caption: "Segmentation overlay" },
        { src: `/api/data/MCMicro/4segmentation/segmentation_summary.png${V}`, caption: "Segmentation summary" },
        { src: `/api/data/MCMicro/4segmentation/nuclear_size_histogram.png${V}`, caption: "Nuclear size distribution" },
      ],
    },
    {
      ...MCMICRO_STAGES[4],
      images: [
        { src: `/api/data/MCMicro/5quantification/marker_intensity_heatmap.png${V}`, caption: "Marker intensity heatmap" },
        { src: `/api/data/MCMicro/5quantification/marker_correlation_matrix.png${V}`, caption: "Marker correlation matrix" },
      ],
    },
    {
      ...MCMICRO_STAGES[5],
      images: [
        { src: `/api/data/MCMicro/6clustering_analysis/clustered_umap.png${V}`, caption: "Clustered UMAP projection" },
        { src: `/api/data/MCMicro/6clustering_analysis/cell_type_composition.png${V}`, caption: "Cell type composition" },
        { src: `/api/data/MCMicro/6clustering_analysis/cell_morphology_analysis.png${V}`, caption: "Cell morphology analysis" },
        { src: `/api/data/MCMicro/6clustering_analysis/spatial_cell_types.png${V}`, caption: "Spatial cell type distribution" },
        { src: `/api/data/MCMicro/6clustering_analysis/spatial_FDX1_expression.png${V}`, caption: "Spatial FDX1 expression" },
      ],
    },
    {
      ...MCMICRO_STAGES[6],
      images: [
        { src: `/api/data/MCMicro/7-3dvisualization/cells_3d.html${V}`, caption: "3D Cell Point Cloud", type: "html" },
        { src: `/api/data/MCMicro/7-3dvisualization/volume_3d.html${V}`, caption: "3D Volume Render", type: "html" },
      ],
    },
  ],
};

/** Stage templates for building live reports as pipeline runs */
export const MCMICRO_STAGE_TEMPLATES = MCMICRO_STAGES;

/**
 * Map of stage ID prefixes to help match incoming pipeline artifacts
 * to the correct report stage.
 */
export const STAGE_MATCHERS: Record<string, string[]> = {
  stitched: ["stitch", "ashlar", "registered"],
  tma: ["core", "centroid", "dearray"],
  probmap: ["probability", "nucleipm", "contourspm", "unmicst", "full_tma"],
  segmentation: ["segment", "mask", "nuclear_size"],
  quantification: ["marker", "quantif", "heatmap", "correlation", "mcquant"],
  clustering: ["cluster", "umap", "phenograph", "leiden", "annotation", "cell_type", "spatial", "morphology"],
  visualization: ["3d", "point_cloud", "volume", "cells_3d", "volume_3d", "visualization"],
};
