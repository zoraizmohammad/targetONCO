"""
Elasticsearch hybrid retrieval + fallback to fixtures.

Retrieves similar cases using BM25 + vector search, or falls back to fixtures JSON.
"""

from typing import List, Dict
import os
import json
from medagent.types import RetrievedCase, StructuredFinding


def retrieve_similar_cases(
    findings_text: str,
    structured_findings: List[StructuredFinding],
    top_k: int = 5
) -> List[RetrievedCase]:
    """
    Retrieve similar cases from Elasticsearch or fixtures.
    
    Strategy:
    1. Check if Elastic env vars are set
    2. If yes: hybrid query (BM25 + KNN)
    3. If no: fallback to fixtures JSON
    
    Args:
        findings_text: Findings text to match against
        structured_findings: Structured findings for matching
        top_k: Number of cases to retrieve
    
    Returns:
        List of RetrievedCase sorted by similarity
    """
    # Check for Elasticsearch configuration
    elastic_cloud_id = os.getenv("ELASTIC_CLOUD_ID")
    elastic_api_key = os.getenv("ELASTIC_API_KEY")
    
    if elastic_cloud_id and elastic_api_key:
        # TODO: Implement Elasticsearch retrieval in Milestone 6
        # For now, fallback to fixtures
        pass
    
    # Fallback to fixtures
    fixtures_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "medagent",
        "fixtures",
        "radiology_cases.json"
    )
    
    if not os.path.exists(fixtures_path):
        # Try alternative path
        fixtures_path = os.path.join(
            os.path.dirname(__file__),
            "fixtures",
            "radiology_cases.json"
        )
    
    if not os.path.exists(fixtures_path):
        return []
    
    try:
        with open(fixtures_path, "r") as f:
            cases = json.load(f)
    except Exception as e:
        print(f"Error loading fixtures: {e}")
        return []
    
    # Simple lexical overlap matching
    findings_words = set(findings_text.lower().split()) if findings_text else set()
    findings_labels = set(f.label.lower() for f in structured_findings)
    
    scored_cases = []
    
    for case in cases:
        case_findings = case.get("findings_text", "").lower()
        case_impression = case.get("impression_text", "").lower()
        case_words = set(case_findings.split() + case_impression.split())
        
        # Calculate similarity scores
        # 1. Word overlap
        word_overlap = len(findings_words & case_words)
        word_similarity = word_overlap / max(len(findings_words), 1) if findings_words else 0
        
        # 2. Finding label overlap
        case_findings_list = case.get("structured_findings", [])
        case_labels = set()
        for f in case_findings_list:
            if isinstance(f, dict):
                case_labels.add(f.get("label", "").lower())
        
        label_overlap = len(findings_labels & case_labels)
        label_similarity = label_overlap / max(len(findings_labels), 1) if findings_labels else 0
        
        # 3. Combined similarity (weighted)
        combined_similarity = (word_similarity * 0.6) + (label_similarity * 0.4)
        
        # Generate key differences
        key_differences = []
        if findings_labels and case_labels:
            missing_in_case = findings_labels - case_labels
            extra_in_case = case_labels - findings_labels
            if missing_in_case:
                key_differences.append(f"Missing in case: {', '.join(list(missing_in_case)[:2])}")
            if extra_in_case:
                key_differences.append(f"Extra in case: {', '.join(list(extra_in_case)[:2])}")
        
        # Generate why retrieved
        why_retrieved = f"Similar word overlap ({word_overlap} words) and finding patterns"
        if label_overlap > 0:
            why_retrieved += f" ({label_overlap} matching findings)"
        
        scored_cases.append({
            "case": case,
            "similarity": combined_similarity,
            "key_differences": key_differences,
            "why_retrieved": why_retrieved
        })
    
    # Sort by similarity and return top_k
    scored_cases.sort(key=lambda x: x["similarity"], reverse=True)
    
    retrieved_cases = []
    for item in scored_cases[:top_k]:
        case = item["case"]
        retrieved_cases.append(
            RetrievedCase(
                case_id=case.get("case_id", "unknown"),
                similarity_score=item["similarity"],
                findings_text=case.get("findings_text", ""),
                impression_text=case.get("impression_text", ""),
                key_differences=item["key_differences"],
                why_retrieved=item["why_retrieved"]
            )
        )
    
    return retrieved_cases
