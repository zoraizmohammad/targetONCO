#!/usr/bin/env python3
"""
Elasticsearch ingest script for radiology cases.

Loads cases from fixtures JSON, generates embeddings, and indexes into Elasticsearch.
"""

import os
import sys
import json
from pathlib import Path
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

try:
    from elasticsearch import Elasticsearch
    from elasticsearch.helpers import bulk
except ImportError:
    print("ERROR: elasticsearch package not installed.")
    print("Install with: pip install elasticsearch>=8.0.0")
    sys.exit(1)


def generate_embedding_batch(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings for multiple texts in a single API call (batch processing).
    
    Args:
        texts: List of texts to embed
    
    Returns:
        List of embedding vectors (v3 embeddings)
    """
    jina_api_key = os.getenv("JINA_API_KEY")
    
    if not jina_api_key:
        raise ValueError("JINA_API_KEY environment variable is required for embeddings.")
    
    import requests
    import time
    
    max_retries = 5
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            response = requests.post(
                "https://api.jina.ai/v1/embeddings",
                headers={
                    "Authorization": f"Bearer {jina_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "jina-embeddings-v3",
                    "task": "text-matching",
                    "input": texts
                },
                timeout=60
            )
            
            if response.status_code == 429:
                if attempt < max_retries - 1:
                    wait_time = min(retry_delay * (2 ** attempt), 60)
                    print(f"\n   ⚠️  Rate limited, waiting {wait_time}s before retry {attempt + 1}/{max_retries}...")
                    time.sleep(wait_time)
                    continue
                else:
                    raise Exception(f"Rate limit exceeded after {max_retries} attempts")
            
            response.raise_for_status()
            result = response.json()
            return [item["embedding"] for item in result["data"]]
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429 and attempt < max_retries - 1:
                wait_time = min(retry_delay * (2 ** attempt), 60)
                print(f"\n   ⚠️  Rate limited, waiting {wait_time}s before retry {attempt + 1}/{max_retries}...")
                time.sleep(wait_time)
                continue
            raise
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = min(retry_delay * (2 ** attempt), 60)
                print(f"\n   ⚠️  Error ({e}), waiting {wait_time}s before retry {attempt + 1}/{max_retries}...")
                time.sleep(wait_time)
                continue
            raise ValueError(f"Jina API embedding generation failed after {max_retries} attempts: {e}")


def generate_embedding(text: str) -> List[float]:
    """
    Generate embedding for text using Jina v2 or sentence-transformers.
    
    Args:
        text: Text to embed
    
    Returns:
        List of float values (embedding vector from jina-embeddings-v3)
    """
    jina_api_key = os.getenv("JINA_API_KEY")
    
    # Require Jina API key (no fallback for production)
    if not jina_api_key:
        raise ValueError("JINA_API_KEY environment variable is required for embeddings. No fallback available.")
    
    # Use Jina v2 API with retry logic for rate limiting
    import requests
    import time
    
    max_retries = 5
    retry_delay = 2  # Start with 2 seconds
    
    for attempt in range(max_retries):
        try:
            response = requests.post(
                "https://api.jina.ai/v1/embeddings",
                headers={
                    "Authorization": f"Bearer {jina_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "jina-embeddings-v3",
                    "task": "text-matching",
                    "input": [text]
                },
                timeout=30
            )
            
            # Handle rate limiting (429)
            if response.status_code == 429:
                if attempt < max_retries - 1:
                    wait_time = retry_delay * (2 ** attempt)  # Exponential backoff
                    # Cap wait time at 60 seconds
                    wait_time = min(wait_time, 60)
                    print(f"\n   ⚠️  Rate limited, waiting {wait_time}s before retry {attempt + 1}/{max_retries}...")
                    time.sleep(wait_time)
                    continue
                else:
                    raise Exception(f"Rate limit exceeded after {max_retries} attempts")
            
            response.raise_for_status()
            result = response.json()
            return result["data"][0]["embedding"]
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429 and attempt < max_retries - 1:
                wait_time = retry_delay * (2 ** attempt)
                print(f"   Rate limited, waiting {wait_time}s before retry {attempt + 1}/{max_retries}...")
                time.sleep(wait_time)
                continue
            raise
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = retry_delay * (2 ** attempt)
                print(f"   Error ({e}), waiting {wait_time}s before retry {attempt + 1}/{max_retries}...")
                time.sleep(wait_time)
                continue
            raise ValueError(f"Jina API embedding generation failed after {max_retries} attempts: {e}")
    
    # No fallback - Jina API key is required
    raise ValueError("Jina API embedding generation failed. JINA_API_KEY is required.")


def load_cases(fixtures_path: str) -> List[Dict[str, Any]]:
    """
    Load cases from fixtures JSON file.
    
    Args:
        fixtures_path: Path to fixtures JSON file
    
    Returns:
        List of case dictionaries
    """
    try:
        with open(fixtures_path, "r") as f:
            cases = json.load(f)
        return cases if isinstance(cases, list) else []
    except FileNotFoundError:
        print(f"ERROR: Fixtures file not found: {fixtures_path}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON in fixtures file: {e}")
        sys.exit(1)


def prepare_documents(cases: List[Dict[str, Any]], index_name: str) -> List[Dict[str, Any]]:
    """
    Prepare documents for bulk indexing with batched embedding generation.
    
    Args:
        cases: List of case dictionaries
        index_name: Elasticsearch index name
    
    Returns:
        List of document dictionaries ready for bulk indexing
    """
    documents = []
    
    import time
    
    # Prepare texts for batch embedding
    texts = []
    case_indices = []
    
    for i, case in enumerate(cases):
        text_for_embedding = f"{case.get('findings_text', '')} {case.get('impression_text', '')}".strip()
        if text_for_embedding:
            texts.append(text_for_embedding)
            case_indices.append(i)
    
    print(f"\nGenerating embeddings for {len(texts)} cases in batches...")
    
    # Process in batches of 10 to avoid rate limits
    batch_size = 10
    all_embeddings = {}
    
    for batch_start in range(0, len(texts), batch_size):
        batch_end = min(batch_start + batch_size, len(texts))
        batch_texts = texts[batch_start:batch_end]
        batch_indices = case_indices[batch_start:batch_end]
        
        print(f"   Processing batch {batch_start//batch_size + 1}/{(len(texts) + batch_size - 1)//batch_size} ({batch_end - batch_start} cases)...")
        
        try:
            batch_embeddings = generate_embedding_batch(batch_texts)
            for idx, embedding in zip(batch_indices, batch_embeddings):
                all_embeddings[idx] = embedding
        except Exception as e:
            print(f"   ⚠️  Error in batch, processing individually...")
            # Fallback to individual processing for this batch
            for idx, text in zip(batch_indices, batch_texts):
                try:
                    embedding = generate_embedding(text)
                    all_embeddings[idx] = embedding
                    time.sleep(0.2)  # Delay between individual requests
                except Exception as e2:
                    print(f"   ❌ Failed to generate embedding for case {cases[idx].get('case_id', idx)}: {e2}")
        
        # Small delay between batches
        if batch_end < len(texts):
            time.sleep(0.5)
    
    # Build documents with embeddings
    for i, case in enumerate(cases):
        if i not in all_embeddings:
            continue
        
        embedding = all_embeddings[i]
        
        # Prepare document
        doc = {
            "_index": index_name,
            "_id": case.get("case_id", f"case_{i}"),
            "_source": {
                "case_id": case.get("case_id", f"case_{i}"),
                "findings_text": case.get("findings_text", ""),
                "impression_text": case.get("impression_text", ""),
                "structured_findings": case.get("structured_findings", []),
                "embedding_vector": embedding,
                "metadata": {
                    "source": "fixtures",
                    "ingested_at": None  # Will be set by Elasticsearch
                }
            }
        }
        
        documents.append(doc)
    
    return documents


def ingest_documents(es_client: Elasticsearch, documents: List[Dict[str, Any]]) -> bool:
    """
    Bulk ingest documents into Elasticsearch.
    
    Args:
        es_client: Elasticsearch client
        documents: List of document dictionaries
    
    Returns:
        True if successful, False otherwise
    """
    try:
        success_count = 0
        error_count = 0
        
        # Use bulk helper for efficient indexing
        from elasticsearch.helpers import bulk
        result = bulk(es_client, documents, chunk_size=50, request_timeout=120, max_retries=3)
        
        # bulk() returns (success_count, error_list)
        if isinstance(result, tuple) and len(result) >= 1:
            success_count = result[0]
            if len(result) > 1:
                error_list = result[1]
                error_count = len(error_list) if error_list else 0
                if error_list:
                    for error in error_list[:5]:  # Show first 5 errors
                        print(f"\n⚠️  Error indexing: {error}")
            else:
                error_count = 0
        else:
            # Fallback if return format is different
            success_count = result if isinstance(result, int) else len(documents)
            error_count = 0
        
        print(f"\n✅ Ingestion complete:")
        print(f"   - Successfully indexed: {success_count} documents")
        if error_count > 0:
            print(f"   - Errors: {error_count} documents")
        
        return error_count == 0
        
    except Exception as e:
        print(f"\n❌ Error during bulk ingestion: {e}")
        return False


def main():
    """Main function."""
    # Get configuration from environment
    elastic_cloud_id = os.getenv("ELASTIC_CLOUD_ID")
    elastic_api_key = os.getenv("ELASTIC_API_KEY")
    index_name = os.getenv("ELASTIC_INDEX_RADIOLOGY", "radiology_cases")
    
    if not elastic_cloud_id or not elastic_api_key:
        print("ERROR: Elasticsearch credentials not found in environment.")
        print("Required environment variables:")
        print("  - ELASTIC_CLOUD_ID")
        print("  - ELASTIC_API_KEY")
        print("  - ELASTIC_INDEX_RADIOLOGY (optional, default: 'radiology_cases')")
        print("  - JINA_API_KEY (REQUIRED, for Jina v2 embeddings - no fallback)")
        sys.exit(1)
    
    # Find fixtures file
    fixtures_path = Path(__file__).parent.parent / "medagent" / "fixtures" / "radiology_cases.json"
    if not fixtures_path.exists():
        # Try alternative path
        fixtures_path = Path(__file__).parent.parent / "medagent" / "fixtures" / "radiology_cases.json"
    
    if not fixtures_path.exists():
        print(f"ERROR: Fixtures file not found: {fixtures_path}")
        sys.exit(1)
    
    print(f"Loading cases from: {fixtures_path}")
    cases = load_cases(str(fixtures_path))
    print(f"✅ Loaded {len(cases)} cases")
    
    print(f"\nConnecting to Elasticsearch...")
    print(f"  Index: {index_name}")
    
    try:
        # Create Elasticsearch client
        # Handle both Cloud ID and URL formats
        if elastic_cloud_id.startswith('http'):
            # If it's a URL, use hosts parameter instead
            es_client = Elasticsearch(
                hosts=[elastic_cloud_id],
                api_key=elastic_api_key,
                request_timeout=30
            )
        else:
            # Use Cloud ID format
            es_client = Elasticsearch(
                cloud_id=elastic_cloud_id,
                api_key=elastic_api_key,
                request_timeout=30
            )
        
        # Test connection
        if not es_client.ping():
            print("❌ Failed to connect to Elasticsearch")
            sys.exit(1)
        
        print("✅ Connected to Elasticsearch")
        
        # Check if index exists
        if not es_client.indices.exists(index=index_name):
            print(f"❌ Index '{index_name}' does not exist.")
            print(f"   Run scripts/elastic_setup.py first to create the index.")
            sys.exit(1)
        
        # Prepare documents
        print(f"\nPreparing documents for indexing...")
        documents = prepare_documents(cases, index_name)
        print(f"✅ Prepared {len(documents)} documents")
        
        # Ingest documents
        print(f"\nIngesting documents into Elasticsearch...")
        success = ingest_documents(es_client, documents)
        
        if success:
            # Refresh index to make documents searchable
            es_client.indices.refresh(index=index_name)
            
            # Get document count
            count = es_client.count(index=index_name)["count"]
            print(f"\n✅ Ingestion complete! Index '{index_name}' now contains {count} documents.")
        else:
            print(f"\n❌ Ingestion completed with errors. Please check above.")
            sys.exit(1)
            
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

