// WebSocket message protocol between React frontend and FastAPI server

// --- Pipelines ---

export type PipelineId = "OncoRAX" | "OncoPathology";

export interface PipelineConfig {
  id: PipelineId;
  label: string;
  shortLabel: string;
  description: string;
  inputLabel: string;       // e.g. "X-ray image" or "OME-TIFF"
  acceptedFiles: string;    // file input accept string
  stages: string[];         // ordered pipeline stage names
  color: string;            // accent color class
}

export const PIPELINES: PipelineConfig[] = [
  {
    id: "OncoRAX",
    label: "Radiology Report",
    shortLabel: "OncoRAX",
    description: "X-ray image through OncoRAX to generate a radiology report and clinical summary",
    inputLabel: "X-ray image",
    acceptedFiles: ".png,.jpg,.jpeg,.dcm,.dicom",
    stages: ["Upload", "OncoRAX Analysis", "Report Generation", "Summary"],
    color: "text-blue-400",
  },
  {
    id: "OncoPathology",
    label: "Spatial Proteomics + RAG",
    shortLabel: "OncoPathology",
    description:
      "OME-TIFF + markers CSV through the OncoPathology pipeline: probability maps, segmentation, " +
      "quantification, clustering, cell annotation, then embedding generation with RAG retrieval",
    inputLabel: "OME-TIFF + markers CSV",
    acceptedFiles: ".tif,.tiff,.ome.tif,.ome.tiff,.csv",
    stages: [
      "Upload",
      "Probability Maps",
      "Segmentation",
      "Quantification",
      "Clustering",
      "Annotation & Analysis",
      "Embedding / RAG",
    ],
    color: "text-emerald-400",
  },
];

// --- Client -> Server ---

export interface ChatMessage {
  type: "chat";
  content: string;
  pipeline?: PipelineId;
}

export interface ResetMessage {
  type: "reset";
}

export type ClientMessage = ChatMessage | ResetMessage;

// --- Server -> Client ---

export interface AssistantTextEvent {
  type: "assistant_text";
  content: string;
}

export interface ToolExecEvent {
  type: "tool_exec";
  tool: string;
  input: string;
}

export interface ToolResultEvent {
  type: "tool_result";
  output: string;
  is_error: boolean;
}

export interface ArtifactEvent {
  type: "artifact";
  artifact_type: "image" | "table" | "file";
  data: string;
  label?: string;
}

export interface StatusEvent {
  type: "status";
  status: "thinking" | "executing" | "done" | "error";
  detail?: string;
}

export type ServerEvent =
  | AssistantTextEvent
  | ToolExecEvent
  | ToolResultEvent
  | ArtifactEvent
  | StatusEvent;

// --- UI State ---

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: number;
}

export interface Artifact {
  id: string;
  type: "image" | "table" | "file";
  data: string;
  label: string;
  timestamp: number;
}

export type AgentStatus = "idle" | "thinking" | "executing" | "done" | "error";

export type ViewMode = "doctor" | "patient";

/** A single analysis tab — each has its own chat, terminal, insights, and report */
export interface AnalysisSession {
  id: string;
  name: string;               // empty string = unnamed (must name before switching away)
  pipeline: PipelineId;
  running: boolean;            // true = pipeline still executing
  messages: Message[];
  terminalLines: string[];
  artifacts: Artifact[];
  chatStatus: AgentStatus;
  /** Report ID (references a PipelineReport from reportTemplates) */
  reportId: string | null;
  createdAt: number;
}

// --- Report ---

export interface ReportSection {
  id: string;
  title: string;
  content: string;       // markdown text
  images: Artifact[];    // associated images for this section
  timestamp: number;
}

export interface Report {
  pipeline: PipelineId;
  sections: ReportSection[];
  summary: string;        // final NLP / clinical summary
  generatedAt: number;
}
