"""
Elasticsearch hybrid retrieval + fallback to fixtures.

Retrieves similar cases using BM25 + vector search, or falls back to fixtures JSON.
"""

from typing import List, Dict, Optional
import os
import json
from medagent.types import RetrievedCase, StructuredFinding


def _generate_embedding(text: str) -> List[float]:
    """
    Generate embedding for query text.
    
    Uses Jina v2 API (preferred) or sentence-transformers (fallback).
    
    Args:
        text: Text to embed
    
    Returns:
        List of 1024 float values (embedding vector)
    """
    jina_api_key = os.getenv("JINA_API_KEY")
    
    # Try Jina v2 first
    if jina_api_key:
        try:
            import requests
            response = requests.post(
                "https://api.jina.ai/v1/embeddings",
                headers={
                    "Authorization": f"Bearer {jina_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "jina-embeddings-v2-base-en",
                    "input": [text],
                    "dimensions": 1024
                },
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
            return result["data"][0]["embedding"]
        except Exception:
            # Fall through to sentence-transformers
            pass
    
    # Fallback to sentence-transformers
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('all-MiniLM-L6-v2')  # 384 dims
        embedding = model.encode(text, convert_to_numpy=True).tolist()
        
        # Pad or truncate to 1024 dims
        if len(embedding) < 1024:
            embedding = embedding + [0.0] * (1024 - len(embedding))
        else:
            embedding = embedding[:1024]
        
        return embedding
    except ImportError:
        raise ImportError(
            "sentence-transformers not installed. "
            "Install with: pip install sentence-transformers>=2.2.0 "
            "Or set JINA_API_KEY for Jina v2 embeddings"
        )


def _blend_scores(bm25_score: float, vector_score: float, bm25_weight: float = 0.4) -> float:
    """
    Blend BM25 and vector similarity scores.
    
    Args:
        bm25_score: BM25 relevance score (normalized 0-1)
        vector_score: Vector similarity score (0-1, cosine similarity)
        bm25_weight: Weight for BM25 score (default: 0.4, so vector gets 0.6)
    
    Returns:
        Blended score (0-1)
    """
    # Normalize BM25 score (assuming it's in a reasonable range)
    # Elasticsearch BM25 scores can vary, so we normalize by dividing by a constant
    # In practice, you might want to use min-max normalization from actual results
    normalized_bm25 = min(1.0, bm25_score / 10.0)  # Rough normalization
    
    # Blend scores
    blended = (bm25_weight * normalized_bm25) + ((1 - bm25_weight) * vector_score)
    return min(1.0, max(0.0, blended))  # Clamp to [0, 1]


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
        try:
            from elasticsearch import Elasticsearch
            
            # Create Elasticsearch client
            es_client = Elasticsearch(
                cloud_id=elastic_cloud_id,
                api_key=elastic_api_key,
                request_timeout=30
            )
            
            # Check connection
            if not es_client.ping():
                print("Warning: Elasticsearch connection failed, falling back to fixtures")
                # Fall through to fixtures
            else:
                index_name = os.getenv("ELASTIC_INDEX_RADIOLOGY", "radiology_cases")
                
                # Prepare query text
                query_text = findings_text
                if structured_findings:
                    finding_labels = [f.label.replace("_", " ") for f in structured_findings]
                    query_text += " " + " ".join(finding_labels)
                
                # Generate query embedding
                try:
                    query_embedding = _generate_embedding(query_text)
                except Exception as e:
                    print(f"Warning: Failed to generate embedding ({e}), falling back to fixtures")
                    # Fall through to fixtures
                    query_embedding = None
                
                if query_embedding:
                    # Build hybrid query: BM25 + KNN
                    query = {
                        "size": top_k,
                        "query": {
                            "bool": {
                                "should": [
                                    # BM25 match on findings_text
                                    {
                                        "match": {
                                            "findings_text": {
                                                "query": findings_text,
                                                "boost": 1.0
                                            }
                                        }
                                    },
                                    # BM25 match on impression_text
                                    {
                                        "match": {
                                            "impression_text": {
                                                "query": findings_text,
                                                "boost": 0.8
                                            }
                                        }
                                    }
                                ]
                            }
                        },
                        "knn": {
                            "field": "embedding_vector",
                            "query_vector": query_embedding,
                            "k": top_k,
                            "num_candidates": top_k * 10
                        },
                        "_source": ["case_id", "findings_text", "impression_text", "structured_findings"]
                    }
                    
                    # Execute hybrid query
                    response = es_client.search(index=index_name, body=query)
                    
                    # Process results
                    retrieved_cases = []
                    hits = response.get("hits", {}).get("hits", [])
                    
                    for hit in hits:
                        source = hit["_source"]
                        score = hit.get("_score", 0.0)
                        
                        # Get vector score from knn if available
                        vector_score = 0.0
                        if "knn" in hit:
                            vector_score = hit["knn"].get("score", 0.0)
                        
                        # Blend scores
                        blended_score = _blend_scores(score, vector_score)
                        
                        # Extract structured findings
                        case_structured = source.get("structured_findings", [])
                        case_labels = set()
                        for f in case_structured:
                            if isinstance(f, dict):
                                case_labels.add(f.get("label", "").lower())
                        
                        # Generate key differences
                        findings_labels = set(f.label.lower() for f in structured_findings)
                        key_differences = []
                        if findings_labels and case_labels:
                            missing = findings_labels - case_labels
                            extra = case_labels - findings_labels
                            if missing:
                                key_differences.append(f"Missing in case: {', '.join(list(missing)[:2])}")
                            if extra:
                                key_differences.append(f"Extra in case: {', '.join(list(extra)[:2])}")
                        
                        # Generate why retrieved
                        why_retrieved = f"Hybrid search: BM25 score {score:.2f}, vector similarity {vector_score:.2f}"
                        
                        retrieved_cases.append(
                            RetrievedCase(
                                case_id=source.get("case_id", "unknown"),
                                similarity_score=blended_score,
                                findings_text=source.get("findings_text", ""),
                                impression_text=source.get("impression_text", ""),
                                key_differences=key_differences,
                                why_retrieved=why_retrieved
                            )
                        )
                    
                    # Sort by blended score (should already be sorted, but ensure)
                    retrieved_cases.sort(key=lambda x: x.similarity_score, reverse=True)
                    
                    return retrieved_cases[:top_k]
        
        except ImportError:
            print("Warning: elasticsearch package not installed, falling back to fixtures")
            # Fall through to fixtures
        except Exception as e:
            print(f"Warning: Elasticsearch retrieval failed ({e}), falling back to fixtures")
            # Fall through to fixtures
    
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
