#!/usr/bin/env python3
"""Inject Orion-CRC embeddings into Elasticsearch.

Usage:
    cd backend
    python -m vector_search.ingest_crc
"""

from __future__ import annotations

import logging
from pathlib import Path

from vector_search.elastic import VectorSearchClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s")
log = logging.getLogger(__name__)

# Paths relative to backend/
TISSUE_JSONL = Path(__file__).parent / "orion_embeddings" / "tissue_embeddings.jsonl"
CELL_JSONL = Path(__file__).parent / "orion_embeddings" / "cell_embeddings.jsonl"


def main() -> None:
    log.info("=" * 60)
    log.info("Orion-CRC → Elasticsearch ingestion")
    log.info("=" * 60)

    vs = VectorSearchClient()

    # 1. Create indices (skip if already exist)
    log.info("Step 1: Creating indices …")
    vs.create_indices(delete_existing=True)

    # 2. Ingest tissue embeddings
    log.info("Step 2: Ingesting tissue embeddings from %s", TISSUE_JSONL)
    tissue_count = vs.ingest_tissue_jsonl(TISSUE_JSONL)
    log.info("  ✓ Tissue docs ingested: %d", tissue_count)

    # 3. Ingest cell embeddings
    log.info("Step 3: Ingesting cell embeddings from %s", CELL_JSONL)
    cell_count = vs.ingest_cell_jsonl(CELL_JSONL)
    log.info("  ✓ Cell docs ingested: %d", cell_count)

    # 4. Verify counts
    log.info("Step 4: Verifying …")
    counts = vs.count()
    for index_name, count in counts.items():
        log.info("  %s: %d docs", index_name, count)

    log.info("=" * 60)
    log.info("Done! All CRC data injected successfully.")
    log.info("=" * 60)


if __name__ == "__main__":
    main()
