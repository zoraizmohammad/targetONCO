#!/usr/bin/env python3
"""
Elasticsearch setup script for radiology cases index.

Creates index with proper mapping for BM25 + vector search.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

try:
    from elasticsearch import Elasticsearch
    from elasticsearch.exceptions import RequestError
except ImportError:
    print("ERROR: elasticsearch package not installed.")
    print("Install with: pip install elasticsearch>=8.0.0")
    sys.exit(1)


def create_index(es_client: Elasticsearch, index_name: str) -> bool:
    """
    Create Elasticsearch index with mapping for hybrid search.
    
    Args:
        es_client: Elasticsearch client
        index_name: Name of the index to create
    
    Returns:
        True if successful, False otherwise
    """
    mapping = {
        "mappings": {
            "properties": {
                "case_id": {
                    "type": "keyword"
                },
                "findings_text": {
                    "type": "text",
                    "analyzer": "standard",
                    "fields": {
                        "keyword": {
                            "type": "keyword"
                        }
                    }
                },
                "impression_text": {
                    "type": "text",
                    "analyzer": "standard",
                    "fields": {
                        "keyword": {
                            "type": "keyword"
                        }
                    }
                },
                "structured_findings": {
                    "type": "nested",
                    "properties": {
                        "label": {
                            "type": "keyword"
                        },
                        "confidence": {
                            "type": "float"
                        },
                        "location": {
                            "type": "keyword"
                        }
                    }
                },
                "embedding_vector": {
                    "type": "dense_vector",
                    "dims": 1024,
                    "index": True,
                    "similarity": "cosine"
                },
                "metadata": {
                    "type": "object",
                    "enabled": True
                }
            }
        },
        "settings": {
            "number_of_shards": 1,
            "number_of_replicas": 0,
            "index": {
                "knn": True,
                "knn.algo_param.ef_search": 100
            }
        }
    }
    
    try:
        # Check if index exists
        if es_client.indices.exists(index=index_name):
            print(f"Index '{index_name}' already exists.")
            # In non-interactive mode, keep existing index
            import sys
            if not sys.stdin.isatty():
                print(f"Keeping existing index '{index_name}' (non-interactive mode)")
                return True
            response = input("Do you want to delete and recreate it? (yes/no): ")
            if response.lower() == "yes":
                es_client.indices.delete(index=index_name)
                print(f"Deleted existing index '{index_name}'")
            else:
                print(f"Keeping existing index '{index_name}'")
                return True
        
        # Create index
        es_client.indices.create(index=index_name, body=mapping)
        print(f"✅ Successfully created index '{index_name}'")
        print(f"   - BM25 fields: findings_text, impression_text")
        print(f"   - Vector field: embedding_vector (1024 dims, cosine similarity)")
        print(f"   - Nested field: structured_findings")
        return True
        
    except RequestError as e:
        print(f"❌ Error creating index: {e}")
        if "resource_already_exists_exception" in str(e):
            print(f"   Index '{index_name}' already exists. Use --force to recreate.")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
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
        sys.exit(1)
    
    print(f"Connecting to Elasticsearch...")
    print(f"  Cloud ID: {elastic_cloud_id[:20]}...")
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
        
        # Get cluster info
        info = es_client.info()
        print(f"   Cluster: {info.get('cluster_name', 'unknown')}")
        print(f"   Version: {info.get('version', {}).get('number', 'unknown')}")
        
        # Create index
        success = create_index(es_client, index_name)
        
        if success:
            print(f"\n✅ Setup complete! Index '{index_name}' is ready for ingestion.")
            print(f"   Next step: Run scripts/elastic_ingest.py to add cases")
        else:
            print(f"\n❌ Setup failed. Please check errors above.")
            sys.exit(1)
            
    except Exception as e:
        print(f"❌ Error connecting to Elasticsearch: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

