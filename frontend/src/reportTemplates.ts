/**
 * Pipeline report templates.
 *
 * Two pre-populated demo reports:
 *  1. DEMO_SINGLE_CORE — one_core_demo (from 1.ome.tif, 19 markers, 3 520 cells)
 *  2. DEMO_MULTI_CORE  — multi_core_sample (TMA with 4 cores, 40-channel MIBI-TOF)
 *
 * The live report is only created once the user actually submits data.
 */

import type { PipelineId } from "./types";
import { DEMO_TERMINAL_LINES } from "./demoTerminalLog";
import { DEMO_OncoRAX_TERMINAL_LINES } from "./demoOncoRAXTerminalLog";

/** Cache-bust static images when template changes */
const V = "?v=4";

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
  /** Terminal lines associated with this report (optional — demo reports use demo logs) */
  terminalLines?: string[];
}

/* ═══════════════════════════════════════════════════════
   STAGE TEMPLATES (used for live reports)
   ═══════════════════════════════════════════════════════ */

const OncoPathology_STAGES: Omit<ReportStage, "images">[] = [
  {
    id: "probmap",
    stageNumber: 1,
    title: "Probability Maps",
    description:
      "UnMICST generates nuclei and contour probability maps from the DNA channel, " +
      "predicting where cell boundaries lie at each pixel.",
  },
  {
    id: "segmentation",
    stageNumber: 2,
    title: "Cell Segmentation",
    description:
      "S3Segmenter uses the probability maps to produce labeled segmentation masks — " +
      "nuclei, cytoplasm, and cell ring masks. Each cell gets a unique ID.",
  },
  {
    id: "quantification",
    stageNumber: 3,
    title: "Marker Quantification",
    description:
      "mcquant measures per-cell mean and median intensities for every marker channel " +
      "across the segmentation mask, producing a single-cell feature matrix.",
  },
  {
    id: "clustering",
    stageNumber: 4,
    title: "Cell Clustering",
    description:
      "Cells are clustered by marker expression using K-means with PCA dimensionality " +
      "reduction. Marker heatmaps reveal expression patterns across populations.",
  },
  {
    id: "annotation",
    stageNumber: 5,
    title: "Annotation & Analysis",
    description:
      "Cell clusters are annotated with biological cell type labels. Spatial analysis " +
      "maps cell type distributions across the tissue.",
  },
  {
    id: "embedding",
    stageNumber: 6,
    title: "Embedding & RAG Retrieval",
    description:
      "Single-cell feature embeddings are generated and used for RAG queries over " +
      "patient histories. Results are indexed in Elasticsearch.",
  },
];

export const OncoPathology_STAGE_TEMPLATES = OncoPathology_STAGES;

export const STAGE_MATCHERS: Record<string, string[]> = {
  probmap: ["probability", "nucleipm", "contourspm", "unmicst"],
  segmentation: ["segment", "mask", "nuclear_size", "outline"],
  quantification: ["quantif", "mcquant", "qc", "intensity"],
  clustering: ["cluster", "umap", "phenograph", "leiden", "heatmap", "silhouette", "marker_dist"],
  annotation: ["annotation", "cell_type", "spatial", "morphology", "biomarker", "comprehensive", "dashboard", "summary"],
  embedding: ["embed", "rag", "retriev", "elasticsearch", "vector"],
};

/* ═══════════════════════════════════════════════════════
   DEMO 1 — Single-Core (one_core_demo / 1.ome.tif)
   ═══════════════════════════════════════════════════════ */

const D1 = "/api/data/OncoPathology/one_core_demo";

export const DEMO_SINGLE_CORE_REPORT: PipelineReport = {
  id: "demo-single-core",
  pipeline: "OncoPathology",
  title: "Single-Core — 1.ome.tif (19 markers, 3 520 cells)",
  timestamp: new Date("2026-02-14T12:00:00").getTime(),
  summary:
    "Complete OncoPathology pipeline analysis of a single tissue core from `1.ome.tif`, " +
    "a 19-marker spatial proteomics sample. The panel includes immune markers " +
    "(CD45, CD3D, CD8A, CD4, CD14, CD163, CD11B), structural markers (KERATIN, SMA, ECAD), " +
    "and metabolic/functional markers (FDX1, LDH, VDAC1, IBA1, ELANE).\n\n" +
    "**Key Results:**\n" +
    "- **3,520 cells** segmented and quantified\n" +
    "- **3 cell populations** identified via K-means + PCA (silhouette = 0.31)\n" +
    "- **Stromal/Other cells**: 2,391 (67.9%) — dominant\n" +
    "- **Epithelial cells**: 623 (17.7%)\n" +
    "- **Macrophages/Monocytes**: 506 (14.4%)\n\n" +
    "Tissue classification: Mixed tumor type. Immune infiltration at 14.4% with " +
    "notable CD14/CD163 in the macrophage population and elevated ECAD in epithelial clusters.",
  stages: [
    { ...OncoPathology_STAGES[0], images: [] },
    { ...OncoPathology_STAGES[1], images: [] },
    {
      ...OncoPathology_STAGES[2],
      images: [
        { src: `${D1}/analysis/1_quantification_qc.png${V}`, caption: "Quantification quality control" },
      ],
    },
    {
      ...OncoPathology_STAGES[3],
      images: [
        { src: `${D1}/clustering/1_cell_clustered_overview.png${V}`, caption: "Clustering overview — 3 populations" },
        { src: `${D1}/clustering/1_cell_clustered_marker_heatmap.png${V}`, caption: "Marker expression heatmap by cluster" },
        { src: `${D1}/clustering/1_cell_clustering_evaluation.png${V}`, caption: "Clustering evaluation metrics" },
        { src: `${D1}/clustering/1_cell_marker_distributions.png${V}`, caption: "Marker intensity distributions" },
      ],
    },
    {
      ...OncoPathology_STAGES[4],
      images: [
        { src: `${D1}/analysis/1_comprehensive_analysis.png${V}`, caption: "Comprehensive analysis summary" },
        { src: `${D1}/analysis/1_biomarker_analysis.png${V}`, caption: "Biomarker expression analysis" },
        { src: `${D1}/analysis/1_spatial_analysis.png${V}`, caption: "Spatial distribution of cell types" },
        { src: `${D1}/analysis/1_final_summary_dashboard.png${V}`, caption: "Final summary dashboard" },
      ],
    },
    { ...OncoPathology_STAGES[5], images: [] },
  ],
  terminalLines: DEMO_TERMINAL_LINES,
};

/* ═══════════════════════════════════════════════════════
   DEMO 2 — Multi-Core TMA (multi_core_sample)
   ═══════════════════════════════════════════════════════ */

const D2 = "/api/data/OncoPathology/multi_core_sample";

export const DEMO_MULTI_CORE_REPORT: PipelineReport = {
  id: "demo-multi-core",
  pipeline: "OncoPathology",
  title: "Multi-Core TMA — cHL1 MIBI-TOF (40 ch, 4 cores)",
  timestamp: new Date("2026-02-12T09:30:00").getTime(),
  summary:
    "Full OncoPathology + TMA dearraying pipeline on a classical Hodgkin lymphoma (cHL) " +
    "tissue microarray imaged with MIBI-TOF. The 40-channel panel includes immune " +
    "markers (CD45, CD3D, CD8A, CD4, CD163), structural markers (KERATIN, SMA, ECAD), " +
    "and metabolic markers (FDX1, LDH, VDAC1).\n\n" +
    "**Key Results:**\n" +
    "- **4 TMA cores** dearrayed and analyzed independently\n" +
    "- **16 cell populations** identified via PhenoGraph/Leiden clustering\n" +
    "- Predominant cell types: Epithelial cells, Macrophages, NK cells, " +
    "CD8+ T cells, Stromal/Smooth muscle\n" +
    "- Spatial FDX1 expression mapped across tissue\n" +
    "- 3D visualization of cell point cloud and volume rendering available\n\n" +
    "Tissue shows mixed epithelial/immune composition with distinct spatial " +
    "organization of immune infiltrates around epithelial clusters.",
  stages: [
    {
      id: "stitched",
      stageNumber: 1,
      title: "Image Stitching",
      description:
        "Raw microscope tiles are registered and stitched into a single multi-channel " +
        "image using ASHLAR. Each stitch below shows a different channel composite.",
      images: [
        { src: `${D2}/1Stitched/stitch_1.png${V}`, caption: "Channel composite 1" },
        { src: `${D2}/1Stitched/stitch_2.png${V}`, caption: "Channel composite 2" },
        { src: `${D2}/1Stitched/stitch_3.png${V}`, caption: "Channel composite 3" },
        { src: `${D2}/1Stitched/stitch_4.png${V}`, caption: "Channel composite 4" },
      ],
    },
    {
      id: "tma",
      stageNumber: 2,
      title: "TMA Dearraying",
      description:
        "Tissue microarray cores are identified and extracted using UNetCoreograph. " +
        "Core centroids are detected and individual cores cropped for downstream analysis.",
      images: [
        { src: `${D2}/2TMA_dearrayed/centroids.png${V}`, caption: "Detected core centroids" },
        { src: `${D2}/2TMA_dearrayed/core_1.png${V}`, caption: "Core 1" },
        { src: `${D2}/2TMA_dearrayed/core_2.png${V}`, caption: "Core 2" },
        { src: `${D2}/2TMA_dearrayed/core_3.png${V}`, caption: "Core 3" },
        { src: `${D2}/2TMA_dearrayed/core_4.png${V}`, caption: "Core 4" },
      ],
    },
    {
      id: "probmap",
      stageNumber: 3,
      title: "Probability Maps",
      description:
        "UnMICST generates nuclei and contour probability maps from the DNA channel " +
        "for both individual cores and the full TMA.",
      images: [
        { src: `${D2}/3probabilitymap/full_TMA_nuclei.png${V}`, caption: "Full TMA — nuclei probability" },
        { src: `${D2}/3probabilitymap/full_TMA_contours.png${V}`, caption: "Full TMA — contour probability" },
        { src: `${D2}/3probabilitymap/nuclei_pm.png${V}`, caption: "Single core — nuclei probability" },
        { src: `${D2}/3probabilitymap/contours_pm.png${V}`, caption: "Single core — contour probability" },
      ],
    },
    {
      id: "segmentation",
      stageNumber: 4,
      title: "Cell Segmentation",
      description:
        "S3Segmenter produces labeled segmentation masks. Nuclear morphology features " +
        "are extracted and quality-checked.",
      images: [
        { src: `${D2}/4segmentation/segmentation1.png${V}`, caption: "Segmentation overlay" },
        { src: `${D2}/4segmentation/segmentation_summary.png${V}`, caption: "Segmentation summary" },
        { src: `${D2}/4segmentation/nuclear_size_histogram.png${V}`, caption: "Nuclear size distribution" },
      ],
    },
    {
      id: "quantification",
      stageNumber: 5,
      title: "Marker Quantification",
      description:
        "mcquant measures per-cell intensities for every marker channel, producing a " +
        "single-cell feature matrix with marker correlations.",
      images: [
        { src: `${D2}/5quantification/marker_intensity_heatmap.png${V}`, caption: "Marker intensity heatmap" },
        { src: `${D2}/5quantification/marker_correlation_matrix.png${V}`, caption: "Marker correlation matrix" },
      ],
    },
    {
      id: "clustering",
      stageNumber: 6,
      title: "Cell Clustering & Annotation",
      description:
        "Cells are clustered by marker expression using PhenoGraph/Leiden and projected " +
        "into UMAP space. Cell types are annotated and spatial distributions mapped.",
      images: [
        { src: `${D2}/6clustering_analysis/clustered_umap.png${V}`, caption: "Clustered UMAP projection" },
        { src: `${D2}/6clustering_analysis/cell_type_composition.png${V}`, caption: "Cell type composition" },
        { src: `${D2}/6clustering_analysis/cell_morphology_analysis.png${V}`, caption: "Cell morphology analysis" },
        { src: `${D2}/6clustering_analysis/spatial_cell_types.png${V}`, caption: "Spatial cell type distribution" },
        { src: `${D2}/6clustering_analysis/spatial_FDX1_expression.png${V}`, caption: "Spatial FDX1 expression" },
      ],
    },
    {
      id: "visualization",
      stageNumber: 7,
      title: "3D Visualization",
      description:
        "Interactive 3D views of the tissue. The cell point cloud renders every cell " +
        "in spatial x/y with marker intensity as height; the volume render shows " +
        "multi-channel fluorescence. Open each in a new tab to orbit and zoom.",
      images: [
        { src: `${D2}/7-3dvisualization/cells_3d.html${V}`, caption: "3D Cell Point Cloud", type: "html" },
        { src: `${D2}/7-3dvisualization/volume_3d.html${V}`, caption: "3D Volume Render", type: "html" },
      ],
    },
  ],
  terminalLines: DEMO_TERMINAL_LINES,
};

/* ═══════════════════════════════════════════════════════
   DEMO 3 — OncoRAX (cancer4 chest X-ray)
   ═══════════════════════════════════════════════════════ */

const MX = "/api/OncoRAX/logs/visualizations";

export const DEMO_OncoRAX_REPORT: PipelineReport = {
  id: "demo-OncoRAX-cancer4",
  pipeline: "OncoRAX",
  title: "OncoRAX — cancer4.png (Chest X-ray)",
  timestamp: new Date("2026-02-14T23:02:58").getTime(),
  summary:
    "OncoRAX radiology pipeline analysis of a chest X-ray (`cancer4.png`) using automated " +
    "classification, report generation, critique, retrieval-augmented comparison, and " +
    "calibrated differential diagnosis.\n\n" +
    "**Key Results:**\n" +
    "- **8 structured findings** identified (opacity, mass, nodule, atelectasis)\n" +
    "- **80% mean confidence** across all findings\n" +
    "- **Differential**: Mass/Nodule 99.98%, all others <0.01%\n" +
    "- **5 similar cases** retrieved for comparison\n" +
    "- **Recommendations**: Clinical correlation for mass/nodule; evaluate heart size, " +
    "pneumothorax, mediastinal shift\n\n" +
    "Pipeline: INITIALIZATION → INFERENCE → CRITIQUE → RETRIEVE → REVISE → DIFFERENTIAL → REPORT",
  stages: [
    {
      id: "initialization",
      stageNumber: 1,
      title: "Initialization",
      description:
        "OncoRAX agent initialized with CPU-safe tool set: ImageVisualizerTool, " +
        "ChestXRayClassifierTool, ChestXRayReportGeneratorTool, DicomProcessorTool.",
      images: [],
    },
    {
      id: "inference",
      stageNumber: 2,
      title: "Inference",
      description:
        "Automated X-ray classification and report generation. Identified 8 structured " +
        "findings with 80% mean confidence.",
      images: [
        { src: `${MX}/annotated_xray_cancer4.png${V}`, caption: "Annotated X-Ray with finding regions" },
        { src: `${MX}/finding_stats_cancer4.png${V}`, caption: "Finding statistics summary" },
      ],
    },
    {
      id: "critique",
      stageNumber: 3,
      title: "Critique",
      description:
        "Self-critique step identified 3 missing checks (heart size, pneumothorax, " +
        "mediastinal shift) and 1 uncertainty note.",
      images: [],
    },
    {
      id: "retrieval",
      stageNumber: 4,
      title: "Retrieval",
      description:
        "Retrieved 5 similar cases from the database for comparison-based validation. " +
        "Similarity scores range from 19.6% to 28.5%.",
      images: [],
    },
    {
      id: "differential",
      stageNumber: 5,
      title: "Differential Diagnosis",
      description:
        "Bayesian differential computed across 8 conditions. Mass/Nodule dominates " +
        "at 99.98% probability.",
      images: [
        { src: `${MX}/differential_chart_cancer4.png${V}`, caption: "Differential diagnosis probability chart" },
        { src: `${MX}/confidence_dist_cancer4.png${V}`, caption: "Confidence distribution across findings" },
      ],
    },
    {
      id: "report",
      stageNumber: 6,
      title: "Report Generation",
      description:
        "Final report composed with 8 findings, 8 differential items, doctor summary, " +
        "patient summary, and 5 retrieval comparison cards.",
      images: [
        { src: `${MX}/regional_heatmap_cancer4.png${V}`, caption: "Regional confidence heatmap" },
      ],
    },
  ],
  terminalLines: DEMO_OncoRAX_TERMINAL_LINES,
};

/** All pre-populated demo reports */
export const DEMO_REPORTS: PipelineReport[] = [
  DEMO_MULTI_CORE_REPORT,
  DEMO_SINGLE_CORE_REPORT,
  DEMO_OncoRAX_REPORT,
];
