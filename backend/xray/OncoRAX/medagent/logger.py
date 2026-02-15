"""
Logging configuration for OncoRAX report pipeline.

Generates structured log files for debugging and audit purposes.
"""

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional


def setup_logger(
    log_dir: str = "logs",
    log_level: int = logging.INFO,
    case_id: Optional[str] = None
) -> logging.Logger:
    """
    Set up logger with file and console handlers.
    
    Args:
        log_dir: Directory to save log files
        log_level: Logging level (default: INFO)
        case_id: Optional case ID for log file naming
    
    Returns:
        Configured logger instance
    """
    # Create logs directory if it doesn't exist
    log_path = Path(log_dir)
    log_path.mkdir(exist_ok=True)
    
    # Create logger
    logger = logging.getLogger("medagent")
    logger.setLevel(log_level)
    
    # Remove existing handlers to avoid duplicates
    logger.handlers = []
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    console_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # File handler - detailed logs
    if case_id:
        log_filename = f"medagent_{case_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    else:
        log_filename = f"medagent_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    file_handler = logging.FileHandler(log_path / log_filename)
    file_handler.setLevel(log_level)
    file_handler.setFormatter(detailed_formatter)
    logger.addHandler(file_handler)
    
    # Console handler - simplified output
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    return logger


def log_pipeline_step(
    logger: logging.Logger,
    step_name: str,
    status: str,
    details: Optional[dict] = None,
    error: Optional[Exception] = None
):
    """
    Log a pipeline step with structured information.
    
    Args:
        logger: Logger instance
        step_name: Name of the pipeline step
        status: Status (started, completed, failed)
        details: Optional dictionary with step details
        error: Optional exception if step failed
    """
    message = f"[{step_name.upper()}] {status}"
    
    if details:
        details_str = ", ".join([f"{k}={v}" for k, v in details.items()])
        message += f" - {details_str}"
    
    if status == "started":
        logger.info(message)
    elif status == "completed":
        logger.info(message)
    elif status == "failed":
        logger.error(message)
        if error:
            logger.exception(f"Error in {step_name}: {str(error)}")
    else:
        logger.info(message)


def log_OncoRAX_output(logger: logging.Logger, output, step: str = "inference"):
    """
    Log OncoRAX output in a structured way.
    
    Args:
        logger: Logger instance
        output: OncoRAXOutput object
        step: Step name for context
    """
    logger.info(f"[{step.upper()}] OncoRAX Output:")
    logger.info(f"  Findings: {output.findings_text[:200]}..." if len(output.findings_text) > 200 else f"  Findings: {output.findings_text}")
    logger.info(f"  Impression: {output.impression_text[:200]}..." if len(output.impression_text) > 200 else f"  Impression: {output.impression_text}")
    logger.info(f"  Structured Findings Count: {len(output.structured_findings)}")
    
    for i, finding in enumerate(output.structured_findings[:5], 1):  # Log first 5
        logger.info(f"    {i}. {finding.label} (confidence: {finding.confidence:.2f}, location: {finding.location})")


def log_differential(logger: logging.Logger, differential, top_n: int = 5):
    """
    Log differential diagnosis ranking.
    
    Args:
        logger: Logger instance
        differential: List of DifferentialItem objects
        top_n: Number of top items to log
    """
    logger.info(f"[DIFFERENTIAL] Top {top_n} Conditions:")
    total_prob = sum(item.probability for item in differential)
    logger.info(f"  Total Probability: {total_prob:.4f} (should be ~1.0)")
    
    for i, item in enumerate(differential[:top_n], 1):
        logger.info(f"  {i}. {item.condition}: {item.probability:.1%}")
        logger.info(f"     Rationale: {item.rationale[:100]}...")
        if item.supporting_findings:
            logger.info(f"     Supporting: {', '.join(item.supporting_findings[:3])}")


def log_retrieval_results(logger: logging.Logger, retrieved_cases):
    """
    Log case retrieval results.
    
    Args:
        logger: Logger instance
        retrieved_cases: List of RetrievedCase objects
    """
    logger.info(f"[RETRIEVAL] Retrieved {len(retrieved_cases)} cases:")
    for i, case in enumerate(retrieved_cases[:5], 1):  # Log top 5
        logger.info(f"  {i}. Case {case.case_id}:")
        logger.info(f"     Similarity: {case.similarity_score:.2%}")
        logger.info(f"     Why Retrieved: {case.why_retrieved}")
        if case.key_differences:
            logger.info(f"     Key Differences: {', '.join(case.key_differences[:2])}")

