"""
Multi-turn orchestration loop for MedRAX report pipeline.

Orchestrates: inference → critique → retrieve → revise → differential → report
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
import os
import sys
import base64
import re
import json

# Add parent directory to path to import MedRAX
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from main import initialize_agent
from langchain_core.messages import HumanMessage
from medagent.types import (
    MedRAXOutput,
    CritiqueNotes,
    RetrievedCase,
    DifferentialItem,
    ReportOutput,
    TimelineStep,
    DoctorReport,
    PatientSummary,
    VisualizationData,
    StructuredFinding,
)
from medagent.critique import critique
from medagent.retrieval import retrieve_similar_cases
from medagent.differential import compute_differential
from medagent.report import compose_doctor_report, compose_patient_summary, export_markdown, export_json
from medagent.viz import generate_visualization_data


def run_medrax_inference(
    image_path: str,
    agent,
    tools_dict: Dict[str, Any]
) -> MedRAXOutput:
    """
    Run MedRAX agent on CXR image.
    
    Args:
        image_path: Path to CXR image (png/jpg/dicom)
        agent: Initialized MedRAX agent
        tools_dict: Dictionary of tool instances
    
    Returns:
        MedRAXOutput with structured findings
    """
    try:
        # Handle DICOM if needed
        processed_image_path = image_path
        if image_path.lower().endswith('.dcm'):
            if "DicomProcessorTool" in tools_dict:
                dicom_tool = tools_dict["DicomProcessorTool"]
                result = dicom_tool.invoke({"image_path": image_path})
                if isinstance(result, dict) and "image_path" in result:
                    processed_image_path = result["image_path"]
        
        # Load and encode image
        with open(processed_image_path, "rb") as img_file:
            img_base64 = base64.b64encode(img_file.read()).decode("utf-8")
        
        # Construct query for structured CXR read
        query = (
            "Analyze this chest X-ray image. Please provide:\n"
            "1. Detailed findings (what you observe in the image)\n"
            "2. Impression (your clinical interpretation)\n"
            "3. Use the available tools to assist your analysis.\n"
            "Format your response with clear 'Findings:' and 'Impression:' sections."
        )
        
        # Create messages
        messages = [
            HumanMessage(content=f"image_path: {processed_image_path}"),
            HumanMessage(content=[
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{img_base64}"},
                }
            ]),
            HumanMessage(content=query)
        ]
        
        # Invoke agent workflow
        thread_id = f"medagent_{datetime.now().timestamp()}"
        final_state = None
        
        # Use invoke for synchronous execution
        for event in agent.workflow.stream(
            {"messages": messages},
            {"configurable": {"thread_id": thread_id}}
        ):
            if isinstance(event, dict):
                for key, value in event.items():
                    if "messages" in value:
                        final_state = value
        
        # Extract findings and impression from final response
        findings_text = ""
        impression_text = ""
        structured_findings = []
        raw_tool_outputs = {}
        
        if final_state and "messages" in final_state:
            # Get the last assistant message
            for msg in reversed(final_state["messages"]):
                if hasattr(msg, 'content') and msg.content:
                    content = str(msg.content)
                    
                    # Parse findings and impression
                    findings_match = re.search(r'Findings?[:\-]?\s*(.+?)(?=Impression|$)', content, re.IGNORECASE | re.DOTALL)
                    impression_match = re.search(r'Impression[:\-]?\s*(.+?)(?=\n\n|\Z)', content, re.IGNORECASE | re.DOTALL)
                    
                    if findings_match:
                        findings_text = findings_match.group(1).strip()
                    if impression_match:
                        impression_text = impression_match.group(1).strip()
                    
                    # If no structured sections found, use full content
                    if not findings_text and not impression_text:
                        # Try to split by common patterns
                        if "findings" in content.lower() or "impression" in content.lower():
                            parts = re.split(r'(?:findings?|impression)[:\-]', content, flags=re.IGNORECASE)
                            if len(parts) >= 2:
                                findings_text = parts[1].strip() if len(parts) > 1 else ""
                                impression_text = parts[-1].strip() if len(parts) > 2 else parts[1].strip()
                        else:
                            # Use full content as findings
                            findings_text = content[:len(content)//2]
                            impression_text = content[len(content)//2:]
        
        # Extract structured findings from text (simple parsing)
        if findings_text:
            # Look for common finding patterns
            finding_patterns = [
                r'(opacity|opacities)',
                r'(pleural effusion)',
                r'(pneumothorax)',
                r'(cardiomegaly|enlarged heart)',
                r'(normal (?:lung|heart))',
                r'(atelectasis)',
                r'(pulmonary edema)',
                r'(mass|nodule)',
            ]
            
            findings_lower = findings_text.lower()
            for pattern in finding_patterns:
                matches = re.finditer(pattern, findings_lower, re.IGNORECASE)
                for match in matches:
                    finding_label = match.group(1).lower().replace(" ", "_")
                    # Try to extract location
                    location = None
                    location_patterns = [
                        r'(right|left|bilateral)\s+(?:upper|middle|lower)?\s*(?:lobe|lung)',
                        r'(mediastinum|hila|hilum)',
                    ]
                    for loc_pattern in location_patterns:
                        loc_match = re.search(loc_pattern, findings_text[max(0, match.start()-50):match.end()+50], re.IGNORECASE)
                        if loc_match:
                            location = loc_match.group(0)
                            break
                    
                    structured_findings.append(
                        StructuredFinding(
                            label=finding_label,
                            confidence=0.8,  # Default confidence
                            location=location
                        )
                    )
        
        # Collect tool outputs if available
        if final_state and "messages" in final_state:
            for msg in final_state["messages"]:
                if hasattr(msg, 'name') and msg.name:
                    raw_tool_outputs[msg.name] = str(msg.content) if hasattr(msg, 'content') else ""
        
        return MedRAXOutput(
            findings_text=findings_text or "No specific findings reported.",
            impression_text=impression_text or "No impression provided.",
            structured_findings=structured_findings,
            raw_tool_outputs=raw_tool_outputs
        )
    
    except Exception as e:
        # Return error output
        return MedRAXOutput(
            findings_text=f"Error during inference: {str(e)}",
            impression_text="Unable to generate impression due to error.",
            structured_findings=[],
            raw_tool_outputs={"error": str(e)}
        )


def revise(
    impression: str,
    critique_notes: CritiqueNotes,
    retrieved_cases: List[RetrievedCase]
) -> str:
    """
    Revise impression with critique notes and retrieved case insights.
    
    Args:
        impression: Original impression
        critique_notes: Critique output
        retrieved_cases: Retrieved similar cases
    
    Returns:
        Revised impression with cautious medical language
    """
    if not impression:
        impression = "No impression provided."
    
    revised_parts = []
    
    # Start with original impression
    revised_parts.append(impression)
    
    # Add critique-based revisions
    if critique_notes and critique_notes.missing_checks:
        revised_parts.append(
            f"Note: Additional evaluation recommended for: {', '.join(critique_notes.missing_checks[:3])}."
        )
    
    if critique_notes and critique_notes.uncertainty_notes:
        revised_parts.append(
            f"Uncertainty: {critique_notes.uncertainty_notes[0]}"
        )
    
    # Add comparison insights from retrieved cases
    if retrieved_cases:
        top_case = retrieved_cases[0]
        if top_case.similarity_score > 0.7:
            revised_parts.append(
                f"Comparison: Similar findings observed in case {top_case.case_id} "
                f"(similarity: {top_case.similarity_score:.1%})."
            )
            if top_case.key_differences:
                revised_parts.append(
                    f"Key difference: {top_case.key_differences[0]}"
                )
    
    # Ensure cautious medical language
    revised = " ".join(revised_parts)
    
    # Add cautious language if not present
    cautious_phrases = [
        "suggestive of", "consistent with", "consider", "correlate clinically",
        "may represent", "possibly", "cannot exclude"
    ]
    
    if not any(phrase in revised.lower() for phrase in cautious_phrases):
        # Add cautious prefix if impression is too definitive
        if any(word in revised.lower() for word in ["is", "diagnosis", "definite", "confirmed"]):
            revised = f"Findings are suggestive of {revised.lower()}. Clinical correlation recommended."
    
    return revised
