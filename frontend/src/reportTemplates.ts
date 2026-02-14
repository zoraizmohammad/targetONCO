/**
 * Pipeline report templates.
 *
 * Each template defines the stage sections a pipeline report contains.
 * When the pipeline runs, images are matched to stages by prefix/label.
 * The EXAMPLE_MCMICRO_REPORT is pre-populated with the demo images from
 * data/MCMicro/ so there's always something to show.
 */

import type { PipelineId } from "./types";

/* ── Stage template ──────────────────────────────────── */

export interface StageImage {
  src: string;       // URL path (relative to /api/data/)
  caption: string;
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
    title: "Probability Maps (Single Core)",
    description:
      "UnMicst generates nuclei and contour probability maps from the DNA channel, predicting where cell boundaries lie at each pixel.",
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
      "mcquant measures per-cell intensities for every marker channel across the segmentation mask, producing a single-cell feature matrix.",
  },
  {
    id: "clustering",
    stageNumber: 6,
    title: "Cell Clustering & Annotation",
    description:
      "Cells are clustered by marker expression using PhenoGraph/Leiden and projected into UMAP space for visualization and cell-type annotation.",
  },
];

/* ── Example MCMicro report (pre-populated with data/ images) ── */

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
    "cores, and clustering revealed distinct immune and stromal compartments.",
  stages: [
    {
      ...MCMICRO_STAGES[0],
      images: [
        { src: "/api/data/MCMicro/1Stitched/stitch_1.png", caption: "Channel composite 1" },
        { src: "/api/data/MCMicro/1Stitched/stitch_2.png", caption: "Channel composite 2" },
        { src: "/api/data/MCMicro/1Stitched/stitch_3.png", caption: "Channel composite 3" },
        { src: "/api/data/MCMicro/1Stitched/stitch_4.png", caption: "Channel composite 4" },
      ],
    },
    {
      ...MCMICRO_STAGES[1],
      images: [
        { src: "/api/data/MCMicro/2TMA_dearrayed/centroids.png", caption: "Detected core centroids" },
        { src: "/api/data/MCMicro/2TMA_dearrayed/core_1.png", caption: "Core 1" },
        { src: "/api/data/MCMicro/2TMA_dearrayed/core_2.png", caption: "Core 2" },
        { src: "/api/data/MCMicro/2TMA_dearrayed/core_3.png", caption: "Core 3" },
        { src: "/api/data/MCMicro/2TMA_dearrayed/core_4.png", caption: "Core 4" },
      ],
    },
    {
      ...MCMICRO_STAGES[2],
      images: [
        { src: "/api/data/MCMicro/3probabilitymap/nuclei_pm.png", caption: "Nuclei probability map" },
        { src: "/api/data/MCMicro/3probabilitymap/contours_pm.png", caption: "Contour probability map" },
      ],
    },
    {
      ...MCMICRO_STAGES[3],
      images: [
        { src: "/api/data/MCMicro/4segmentation/segmentation1.png", caption: "Segmentation overlay" },
        { src: "/api/data/MCMicro/4segmentation/segmentation_summary.png", caption: "Segmentation summary" },
        { src: "/api/data/MCMicro/4segmentation/nuclear_size_histogram.png", caption: "Nuclear size distribution" },
      ],
    },
    {
      ...MCMICRO_STAGES[4],
      images: [
        { src: "/api/data/MCMicro/5quantification/marker_intensity_heatmap.png", caption: "Marker intensity heatmap" },
        { src: "/api/data/MCMicro/5quantification/marker_correlation_matrix.png", caption: "Marker correlation matrix" },
        { src: "/api/data/MCMicro/5quantification/spatial_and_morphology.png", caption: "Spatial & morphology features" },
        { src: "/api/data/MCMicro/5quantification/top_expressing_markers.png", caption: "Top expressing markers" },
      ],
    },
    {
      ...MCMICRO_STAGES[5],
      images: [
        { src: "/api/data/MCMicro/6clustering/cHL1_MIBI_clustered_umap.png", caption: "Clustered UMAP projection" },
        { src: "/api/data/MCMicro/6clustering/clustering_analysis.png", caption: "Cluster analysis overview" },
        { src: "/api/data/MCMicro/6clustering/comprehensive_clustering_analysis.png", caption: "Comprehensive clustering" },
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
  probmap: ["probability", "nucleipm", "contourspm", "unmicst"],
  segmentation: ["segment", "mask", "nuclear_size"],
  quantification: ["marker", "quantif", "heatmap", "correlation", "spatial", "mcquant"],
  clustering: ["cluster", "umap", "phenograph", "leiden", "annotation"],
};
