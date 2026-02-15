"""
Type definitions for OncoRAX report pipeline.

All types are strict (no `any`) and use dataclasses for structured data.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from datetime import datetime


@dataclass
class StructuredFinding:
    """Individual finding with location and confidence"""
    label: str
    confidence: float  # 0.0 - 1.0
    location: Optional[str] = None  # e.g., "right lower lobe"


@dataclass
class OncoRAXOutput:
    """Structured output from OncoRAX inference"""
    findings_text: str
    impression_text: str
    structured_findings: List[StructuredFinding] = field(default_factory=list)
    raw_tool_outputs: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CritiqueNotes:
    """Output from critique agent"""
    missing_checks: List[str] = field(default_factory=list)  # e.g., ["heart size", "pleural effusion"]
    contradictions: List[str] = field(default_factory=list)
    uncertainty_notes: List[str] = field(default_factory=list)
    questions_to_validate: List[str] = field(default_factory=list)


@dataclass
class RetrievedCase:
    """Similar case from retrieval"""
    case_id: str
    similarity_score: float
    findings_text: str
    impression_text: str
    key_differences: List[str] = field(default_factory=list)
    why_retrieved: str = ""


@dataclass
class DifferentialItem:
    """Ranked condition in differential"""
    condition: str
    probability: float  # Normalized, sum to ~1.0
    rationale: str  # Top contributing findings
    supporting_findings: List[str] = field(default_factory=list)


@dataclass
class DoctorReport:
    """Structured doctor report"""
    preamble: str
    technique: str
    comparison: str  # Retrieved cases summary
    findings: List[str]  # Bulleted with confidence
    impression: str
    differential: List[DifferentialItem]
    recommendations: str
    uncertainty_notes: List[str] = field(default_factory=list)


@dataclass
class PatientSummary:
    """Plain language patient summary"""
    what_we_saw: str
    what_it_may_mean: str
    what_happens_next: str
    safety_line: str


@dataclass
class TimelineStep:
    """Single step in multi-turn pipeline"""
    step_name: str  # "inference", "critique", "retrieve", "revise", "report"
    timestamp: datetime
    action_summary: str
    artifacts: Dict[str, Any] = field(default_factory=dict)


@dataclass
class VisualizationData:
    """Visualization exports for frontend"""
    confidence_band: Dict[str, Any] = field(default_factory=dict)
    finding_map: Dict[str, Any] = field(default_factory=dict)
    retrieval_cards: List[Dict[str, Any]] = field(default_factory=list)
    # Enhanced visualization paths
    annotated_image_path: Optional[str] = None
    differential_chart_path: Optional[str] = None
    confidence_distribution_path: Optional[str] = None
    regional_heatmap_path: Optional[str] = None
    finding_statistics_path: Optional[str] = None
    finding_statistics: Dict[str, Any] = field(default_factory=dict)
    oncological_metrics: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ReportOutput:
    """Complete report output"""
    doctor_report: DoctorReport
    patient_summary: PatientSummary
    timeline: List[TimelineStep]
    viz_data: VisualizationData
    doctor_report_markdown: str
    doctor_report_json: Dict[str, Any]

