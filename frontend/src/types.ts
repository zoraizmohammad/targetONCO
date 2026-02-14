// WebSocket message protocol between React frontend and FastAPI server

// --- Pipelines ---

export type PipelineId = "medrax" | "mcmicro" | "embedding";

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
    id: "medrax",
    label: "Radiology Report",
    shortLabel: "MedRAX",
    description: "X-ray image through MedRAX to generate a radiology report and clinical summary",
    inputLabel: "X-ray image",
    acceptedFiles: ".png,.jpg,.jpeg,.dcm,.dicom",
    stages: ["Upload", "MedRAX Analysis", "Report Generation", "Summary"],
    color: "text-blue-400",
  },
  {
    id: "mcmicro",
    label: "Spatial Proteomics",
    shortLabel: "MCMicro",
    description: "OME-TIFF through MCMicro pipeline to cell annotation with NLP clinical summary",
    inputLabel: "OME-TIFF file",
    acceptedFiles: ".tif,.tiff,.ome.tif,.ome.tiff",
    stages: ["Upload", "MCMicro", "Segmentation", "Quantification", "Cell Annotation", "NLP Summary"],
    color: "text-emerald-400",
  },
  {
    id: "embedding",
    label: "Embedding RAG",
    shortLabel: "Embed/RAG",
    description: "OME-TIFF to model embeddings with RAG over patient histories and Elasticsearch",
    inputLabel: "OME-TIFF file",
    acceptedFiles: ".tif,.tiff,.ome.tif,.ome.tiff",
    stages: ["Upload", "Model Inference", "Embedding", "RAG Retrieval", "Elasticsearch", "Report"],
    color: "text-violet-400",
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
