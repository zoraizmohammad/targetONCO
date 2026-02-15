"""
Multi-turn orchestration loop for OncoRAX report pipeline.

Orchestrates: inference → critique → retrieve → revise → differential → report
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
import os
import sys
import base64
import re
import json

# Add parent directory to path to import OncoRAX
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from main import initialize_agent
from langchain_core.messages import HumanMessage
from medagent.types import (
    OncoRAXOutput,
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
from medagent.logger import (
    setup_logger,
    log_pipeline_step,
    log_OncoRAX_output,
    log_differential,
    log_retrieval_results
)


def run_OncoRAX_inference(
    image_path: str,
    agent,
    tools_dict: Dict[str, Any]
) -> OncoRAXOutput:
    """
    Run OncoRAX agent on CXR image.
    
    Args:
        image_path: Path to CXR image (png/jpg/dicom)
        agent: Initialized OncoRAX agent
        tools_dict: Dictionary of tool instances
    
    Returns:
        OncoRAXOutput with structured findings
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
        
        return OncoRAXOutput(
            findings_text=findings_text or "No specific findings reported.",
            impression_text=impression_text or "No impression provided.",
            structured_findings=structured_findings,
            raw_tool_outputs=raw_tool_outputs
        )
    
    except Exception as e:
        # Return error output
        return OncoRAXOutput(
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


def run_pipeline(
    image_path: str,
    model_dir: Optional[str] = None,
    selected_tools: Optional[List[str]] = None,
    log_dir: str = "logs",
    case_id: Optional[str] = None
) -> ReportOutput:
    """
    Run complete multi-turn pipeline.
    
    Steps:
    1. Initialize OncoRAX agent
    2. run_OncoRAX_inference()
    3. critique()
    4. retrieve_similar_cases()
    5. revise()
    6. compute_differential()
    7. compose_doctor_report() + patient_summary() + timeline + viz_data
    
    Args:
        image_path: Path to CXR image
        model_dir: Model weights directory (default: from env or ~/OncoRAX-models)
        selected_tools: List of tool names (default: CPU-safe minimal set)
        log_dir: Directory for log files (default: "logs")
        case_id: Optional case ID for log file naming
    
    Returns:
        Complete ReportOutput
    """
    # Set up logging
    logger = setup_logger(log_dir=log_dir, case_id=case_id)
    logger.info("="*80)
    logger.info("OncoRAX REPORT PIPELINE STARTED")
    logger.info("="*80)
    logger.info(f"Image: {image_path}")
    logger.info(f"Model Directory: {model_dir or os.getenv('MODEL_DIR', 'default')}")
    logger.info(f"Selected Tools: {selected_tools or 'default CPU-safe set'}")
    
    timeline: List[TimelineStep] = []
    
    # Step 1: Initialize OncoRAX agent
    log_pipeline_step(logger, "initialization", "started")
    
    if selected_tools is None:
        selected_tools = [
            "ImageVisualizerTool",
            "ChestXRayClassifierTool",
            "ChestXRayReportGeneratorTool",
            "DicomProcessorTool"
        ]
    
    if model_dir is None:
        model_dir = os.getenv("MODEL_DIR", os.path.expanduser("~/OncoRAX-models"))
    
    try:
        agent, tools_dict = initialize_agent(
            "OncoRAX/docs/system_prompts.txt",
            tools_to_use=selected_tools,
            model_dir=model_dir,
            temp_dir="temp",
            device="cpu",  # Mac M4 safe
            model=os.getenv("OPENAI_MODEL", "gpt-4o"),
            temperature=0.7,
            top_p=0.95,
            openai_kwargs={
                "api_key": os.getenv("OPENAI_API_KEY"),
                "base_url": os.getenv("OPENAI_BASE_URL") if os.getenv("OPENAI_BASE_URL") else None
            }
        )
        
        log_pipeline_step(logger, "initialization", "completed", {"tools": selected_tools})
        timeline.append(TimelineStep(
            step_name="initialization",
            timestamp=datetime.now(),
            action_summary="OncoRAX agent initialized",
            artifacts={"tools": selected_tools}
        ))
    except Exception as e:
        log_pipeline_step(logger, "initialization", "failed", error=e)
        # Return error output
        error_report = DoctorReport(
            preamble="Error: Failed to initialize OncoRAX agent",
            technique="",
            comparison="",
            findings=[],
            impression=f"Error: {str(e)}",
            differential=[],
            recommendations="Please check your environment variables and model directory.",
            uncertainty_notes=[f"Initialization error: {str(e)}"]
        )
        
        return ReportOutput(
            doctor_report=error_report,
            patient_summary=PatientSummary(
                what_we_saw="Unable to analyze image",
                what_it_may_mean="Technical error occurred",
                what_happens_next="Please contact support",
                safety_line="Seek clinician advice if urgent symptoms"
            ),
            timeline=timeline,
            viz_data=VisualizationData(),
            doctor_report_markdown=export_markdown(error_report),
            doctor_report_json=export_json(error_report)
        )
    
    # Step 2: Run inference
    log_pipeline_step(logger, "inference", "started")
    try:
        OncoRAX_output = run_OncoRAX_inference(image_path, agent, tools_dict)
        log_OncoRAX_output(logger, OncoRAX_output, "inference")
        log_pipeline_step(logger, "inference", "completed", {"findings_count": len(OncoRAX_output.structured_findings)})
        timeline.append(TimelineStep(
            step_name="inference",
            timestamp=datetime.now(),
            action_summary="OncoRAX inference completed",
            artifacts={"findings_count": len(OncoRAX_output.structured_findings)}
        ))
    except Exception as e:
        log_pipeline_step(logger, "inference", "failed", error=e)
        # Continue with empty output
        OncoRAX_output = OncoRAXOutput(
            findings_text="",
            impression_text="",
            structured_findings=[],
            raw_tool_outputs={}
        )
        timeline.append(TimelineStep(
            step_name="inference",
            timestamp=datetime.now(),
            action_summary=f"Inference error: {str(e)}",
            artifacts={}
        ))
    
    # Step 3: Critique
    log_pipeline_step(logger, "critique", "started")
    try:
        critique_notes = critique(
            OncoRAX_output.findings_text,
            OncoRAX_output.impression_text,
            OncoRAX_output.structured_findings
        )
        logger.info(f"[CRITIQUE] Missing Checks: {critique_notes.missing_checks}")
        logger.info(f"[CRITIQUE] Contradictions: {critique_notes.contradictions}")
        logger.info(f"[CRITIQUE] Uncertainty Notes: {len(critique_notes.uncertainty_notes)} items")
        log_pipeline_step(logger, "critique", "completed", {"missing_checks": len(critique_notes.missing_checks)})
        timeline.append(TimelineStep(
            step_name="critique",
            timestamp=datetime.now(),
            action_summary="Critique completed",
            artifacts={"missing_checks": len(critique_notes.missing_checks)}
        ))
    except Exception as e:
        log_pipeline_step(logger, "critique", "failed", error=e)
        critique_notes = CritiqueNotes()
        timeline.append(TimelineStep(
            step_name="critique",
            timestamp=datetime.now(),
            action_summary=f"Critique error: {str(e)}",
            artifacts={}
        ))
    
    # Step 4: Retrieve
    log_pipeline_step(logger, "retrieve", "started")
    try:
        retrieved_cases = retrieve_similar_cases(
            OncoRAX_output.findings_text,
            OncoRAX_output.structured_findings
        )
        log_retrieval_results(logger, retrieved_cases)
        log_pipeline_step(logger, "retrieve", "completed", {"case_count": len(retrieved_cases)})
        timeline.append(TimelineStep(
            step_name="retrieve",
            timestamp=datetime.now(),
            action_summary=f"Retrieved {len(retrieved_cases)} similar cases",
            artifacts={"case_count": len(retrieved_cases)}
        ))
    except Exception as e:
        log_pipeline_step(logger, "retrieve", "failed", error=e)
        retrieved_cases = []
        timeline.append(TimelineStep(
            step_name="retrieve",
            timestamp=datetime.now(),
            action_summary=f"Retrieval error: {str(e)}",
            artifacts={}
        ))
    
    # Step 5: Revise
    log_pipeline_step(logger, "revise", "started")
    try:
        revised_impression = revise(
            OncoRAX_output.impression_text,
            critique_notes,
            retrieved_cases
        )
        logger.info(f"[REVISE] Original: {OncoRAX_output.impression_text[:100]}...")
        logger.info(f"[REVISE] Revised: {revised_impression[:100]}...")
        log_pipeline_step(logger, "revise", "completed")
        timeline.append(TimelineStep(
            step_name="revise",
            timestamp=datetime.now(),
            action_summary="Impression revised",
            artifacts={}
        ))
    except Exception as e:
        log_pipeline_step(logger, "revise", "failed", error=e)
        revised_impression = OncoRAX_output.impression_text
        timeline.append(TimelineStep(
            step_name="revise",
            timestamp=datetime.now(),
            action_summary=f"Revision error: {str(e)}",
            artifacts={}
        ))
    
    # Step 6: Differential
    log_pipeline_step(logger, "differential", "started")
    try:
        differential = compute_differential(OncoRAX_output.structured_findings)
        log_differential(logger, differential)
        log_pipeline_step(logger, "differential", "completed", {"differential_count": len(differential)})
        timeline.append(TimelineStep(
            step_name="differential",
            timestamp=datetime.now(),
            action_summary=f"Computed {len(differential)} differential items",
            artifacts={"differential_count": len(differential)}
        ))
    except Exception as e:
        log_pipeline_step(logger, "differential", "failed", error=e)
        differential = []
        timeline.append(TimelineStep(
            step_name="differential",
            timestamp=datetime.now(),
            action_summary=f"Differential error: {str(e)}",
            artifacts={}
        ))
    
    # Step 7: Compose reports
    log_pipeline_step(logger, "report", "started")
    try:
        doctor_report = compose_doctor_report(
            OncoRAX_output,
            critique_notes,
            retrieved_cases,
            revised_impression,
            differential
        )
        patient_summary = compose_patient_summary(
            OncoRAX_output.findings_text,
            revised_impression,
            differential
        )
        # Create output directory for visualizations
        output_viz_dir = os.path.join(log_dir, "visualizations")
        os.makedirs(output_viz_dir, exist_ok=True)
        
        viz_data = generate_visualization_data(
            OncoRAX_output.structured_findings,
            differential,
            retrieved_cases,
            image_path=image_path,
            output_dir=log_dir,
            case_id=case_id
        )
        
        logger.info(f"[REPORT] Doctor report sections: {len(doctor_report.findings)} findings, {len(doctor_report.differential)} differential items")
        logger.info(f"[REPORT] Patient summary generated: {len(patient_summary.what_we_saw)} chars")
        logger.info(f"[REPORT] Visualization data: {len(viz_data.retrieval_cards)} retrieval cards")
        
        log_pipeline_step(logger, "report", "completed")
        timeline.append(TimelineStep(
            step_name="report",
            timestamp=datetime.now(),
            action_summary="Report composition completed",
            artifacts={}
        ))
    except Exception as e:
        log_pipeline_step(logger, "report", "failed", error=e)
        # Return error report
        doctor_report = DoctorReport(
            preamble="Error: Failed to compose report",
            technique="",
            comparison="",
            findings=[],
            impression=f"Error: {str(e)}",
            differential=[],
            recommendations="",
            uncertainty_notes=[f"Report composition error: {str(e)}"]
        )
        patient_summary = PatientSummary(
            what_we_saw="Unable to generate report",
            what_it_may_mean="Technical error occurred",
            what_happens_next="Please contact support",
            safety_line="Seek clinician advice if urgent symptoms"
        )
        viz_data = VisualizationData()
    
    # Final summary
    logger.info("="*80)
    logger.info("OncoRAX REPORT PIPELINE COMPLETED")
    logger.info("="*80)
    logger.info(f"Total Steps: {len(timeline)}")
    logger.info(f"Report Sections: {len(doctor_report.findings)} findings, {len(doctor_report.differential)} differential items")
    
    # Get log file path
    log_file_path = os.path.join(log_dir, f"medagent_{case_id or 'default'}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
    logger.info(f"Log file: {log_file_path}")
    
    return ReportOutput(
        doctor_report=doctor_report,
        patient_summary=patient_summary,
        timeline=timeline,
        viz_data=viz_data,
        doctor_report_markdown=export_markdown(doctor_report),
        doctor_report_json=export_json(doctor_report)
    )
