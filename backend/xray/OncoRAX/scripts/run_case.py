#!/usr/bin/env python3
"""
Runnable end-to-end demo for OncoRAX report pipeline.

Usage:
    python scripts/run_case.py --image demo/chest/normal1.jpg --output report.json
"""

import argparse
import json
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from medagent.pipeline import run_pipeline


def main():
    parser = argparse.ArgumentParser(
        description="Run OncoRAX report pipeline on a CXR image"
    )
    parser.add_argument(
        "--image",
        required=True,
        help="Path to CXR image (png/jpg/dicom)"
    )
    parser.add_argument(
        "--output",
        default="report.json",
        help="Output JSON file path (default: report.json)"
    )
    parser.add_argument(
        "--model-dir",
        default=None,
        help="Model weights directory (default: from env or ~/OncoRAX-models)"
    )
    parser.add_argument(
        "--tools",
        nargs="+",
        default=None,
        help="List of tools to use (default: CPU-safe minimal set)"
    )
    parser.add_argument(
        "--log-dir",
        default="logs",
        help="Directory for log files (default: logs)"
    )
    parser.add_argument(
        "--case-id",
        default=None,
        help="Optional case ID for log file naming"
    )
    
    args = parser.parse_args()
    
    # Check if image exists
    if not os.path.exists(args.image):
        print(f"Error: Image file not found: {args.image}")
        sys.exit(1)
    
    print(f"Running OncoRAX pipeline on: {args.image}")
    print(f"Output will be saved to: {args.output}")
    
    # Run pipeline
    try:
        output = run_pipeline(
            image_path=args.image,
            model_dir=args.model_dir,
            selected_tools=args.tools,
            log_dir=args.log_dir,
            case_id=args.case_id
        )
        
        # Export JSON
        output_dict = {
            "doctor_report": {
                "preamble": output.doctor_report.preamble,
                "technique": output.doctor_report.technique,
                "comparison": output.doctor_report.comparison,
                "findings": output.doctor_report.findings,
                "impression": output.doctor_report.impression,
                "differential": [
                    {
                        "condition": item.condition,
                        "probability": item.probability,
                        "rationale": item.rationale,
                        "supporting_findings": item.supporting_findings
                    }
                    for item in output.doctor_report.differential
                ],
                "recommendations": output.doctor_report.recommendations,
                "uncertainty_notes": output.doctor_report.uncertainty_notes
            },
            "patient_summary": {
                "what_we_saw": output.patient_summary.what_we_saw,
                "what_it_may_mean": output.patient_summary.what_it_may_mean,
                "what_happens_next": output.patient_summary.what_happens_next,
                "safety_line": output.patient_summary.safety_line
            },
            "timeline": [
                {
                    "step_name": step.step_name,
                    "timestamp": step.timestamp.isoformat(),
                    "action_summary": step.action_summary,
                    "artifacts": step.artifacts
                }
                for step in output.timeline
            ],
            "viz_data": {
                "confidence_band": output.viz_data.confidence_band,
                "finding_map": output.viz_data.finding_map,
                "retrieval_cards": output.viz_data.retrieval_cards,
                "annotated_image_path": output.viz_data.annotated_image_path,
                "differential_chart_path": output.viz_data.differential_chart_path,
                "confidence_distribution_path": output.viz_data.confidence_distribution_path,
                "regional_heatmap_path": output.viz_data.regional_heatmap_path,
                "finding_statistics_path": output.viz_data.finding_statistics_path,
                "finding_statistics": output.viz_data.finding_statistics,
                "oncological_metrics": output.viz_data.oncological_metrics
            },
            "doctor_report_markdown": output.doctor_report_markdown,
            "doctor_report_json": output.doctor_report_json
        }
        
        # Create output directory if it doesn't exist
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(args.output, "w") as f:
            json.dump(output_dict, f, indent=2)
        
        print(f"\n✅ Report saved to: {args.output}")
        
        # Show log file location
        import glob
        log_files = glob.glob(f"{args.log_dir}/medagent_*.log")
        if log_files:
            latest_log = max(log_files, key=os.path.getctime)
            print(f"📝 Log file: {latest_log}")
        
        # Print markdown to stdout
        print("\n" + "="*80)
        print("DOCTOR REPORT (Markdown)")
        print("="*80)
        print(output.doctor_report_markdown)
        
        # Print timeline
        print("\n" + "="*80)
        print("PIPELINE TIMELINE")
        print("="*80)
        for step in output.timeline:
            print(f"[{step.timestamp.strftime('%H:%M:%S')}] {step.step_name}: {step.action_summary}")
        
    except Exception as e:
        print(f"\n❌ Error running pipeline: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

