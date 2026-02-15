"""Elasticsearch vector-search client for multiplexed tissue imaging.

Two indices
-----------
  biomni-tissue-embeddings  — one doc per patient/sample (70-d dense_vector)
  biomni-cell-embeddings    — one doc per cell           (10-d dense_vector)

Agent usage
-----------
    from vector_search.elastic import VectorSearchClient

    vs = VectorSearchClient()
    vs.create_indices()                                        # one-time
    vs.ingest_tissue_jsonl("vector_search/orion_embeddings/tissue_embeddings.jsonl")
    vs.ingest_cell_jsonl("vector_search/orion_embeddings/cell_embeddings.jsonl")

    hits = vs.search_similar_tissue(query_vector=[...], k=5)   # kNN search
    hits = vs.search_similar_cell(query_vector=[...], k=5)

    # End-to-end: CSV → preprocess → search
    hits = vs.search_tissue_from_csv("path/to/quant.csv", patient_id="new_sample")

CLI
---
    python -m vector_search.elastic setup
    python -m vector_search.elastic ingest --tissue ... --cells ...
    python -m vector_search.elastic search --csv ... --level tissue -k 5
    python -m vector_search.elastic status
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

from elasticsearch import Elasticsearch, helpers

# Re-use preprocessing logic from the same package
try:
    from .config import EMBEDDING_DIM, TISSUE_EMBEDDING_DIM
    from .preprocess import process_csv
except ImportError:
    from config import EMBEDDING_DIM, TISSUE_EMBEDDING_DIM  # type: ignore[no-redefine]
    from preprocess import process_csv  # type: ignore[no-redefine]

log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Connection  (read from environment variables — set in setup_local.sh)
# ---------------------------------------------------------------------------
ES_URL = os.environ.get("ES_URL", "")
ES_API_KEY = os.environ.get("ES_API_KEY", "")

TISSUE_INDEX = "biomni-tissue-embeddings"
CELL_INDEX = "biomni-cell-embeddings"

# ---------------------------------------------------------------------------
# Index mappings
# ---------------------------------------------------------------------------
_CLINICAL_PROPERTIES: dict[str, Any] = {
    "diagnosis":  {"type": "keyword"},
    "location":   {"type": "keyword"},
    "stage":      {"type": "keyword"},
    "tnm":        {"type": "keyword"},
    "mmr_status": {"type": "keyword"},
    "pfs_days":   {"type": "integer"},
    "recurrence": {"type": "boolean"},
    "treatment":  {"type": "text", "fields": {"raw": {"type": "keyword"}}},
}

TISSUE_MAPPING: dict[str, Any] = {
    "mappings": {
        "properties": {
            "patient_id": {"type": "keyword"},
            "tissue_embedding": {
                "type": "dense_vector",
                "dims": TISSUE_EMBEDDING_DIM,   # 70
                "index": True,
                "similarity": "cosine",
            },
            "cell_count": {"type": "integer"},
            "marker_summary": {"type": "object", "enabled": True},
            "clinical": {"properties": _CLINICAL_PROPERTIES},
        }
    }
}

CELL_MAPPING: dict[str, Any] = {
    "mappings": {
        "properties": {
            "patient_id": {"type": "keyword"},
            "cell_id":    {"type": "integer"},
            "marker_embedding": {
                "type": "dense_vector",
                "dims": EMBEDDING_DIM,          # 10
                "index": True,
                "similarity": "cosine",
            },
            "spatial": {
                "properties": {
                    "X_centroid": {"type": "float"},
                    "Y_centroid": {"type": "float"},
                }
            },
            "morphology": {
                "properties": {
                    "Area":            {"type": "float"},
                    "MajorAxisLength": {"type": "float"},
                    "MinorAxisLength": {"type": "float"},
                    "Eccentricity":    {"type": "float"},
                    "Solidity":        {"type": "float"},
                    "Extent":          {"type": "float"},
                    "Orientation":     {"type": "float"},
                }
            },
            "clinical": {"properties": _CLINICAL_PROPERTIES},
        }
    }
}


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------
class VectorSearchClient:
    """Thin wrapper around Elasticsearch for tissue-imaging vector search."""

    def __init__(
        self,
        es_url: str = ES_URL,
        api_key: str = ES_API_KEY,
        timeout: int = 120,
    ) -> None:
        self.es = Elasticsearch(es_url, api_key=api_key, request_timeout=timeout)
        log.info("Connected to Elasticsearch: %s", es_url)

    # ── Index management ────────────────────────────────────────────────

    def create_indices(self, delete_existing: bool = False) -> None:
        """Create the tissue and cell indices with proper mappings."""
        for name, mapping in [
            (TISSUE_INDEX, TISSUE_MAPPING),
            (CELL_INDEX, CELL_MAPPING),
        ]:
            if self.es.indices.exists(index=name):
                if delete_existing:
                    self.es.indices.delete(index=name)
                    log.info("Deleted existing index: %s", name)
                else:
                    log.info("Index already exists: %s (skip)", name)
                    continue
            self.es.indices.create(index=name, body=mapping)
            log.info("Created index: %s", name)

    def delete_indices(self) -> None:
        """Delete both indices (clean slate)."""
        for name in [TISSUE_INDEX, CELL_INDEX]:
            if self.es.indices.exists(index=name):
                self.es.indices.delete(index=name)
                log.info("Deleted index: %s", name)

    # ── Ingest ──────────────────────────────────────────────────────────

    def ingest_tissue_jsonl(self, jsonl_path: str | Path) -> int:
        """Bulk-ingest tissue embeddings from a JSONL file.

        Returns number of documents ingested.
        """
        return self._bulk_ingest(TISSUE_INDEX, jsonl_path)

    def ingest_cell_jsonl(self, jsonl_path: str | Path) -> int:
        """Bulk-ingest cell embeddings from a JSONL file.

        Returns number of documents ingested.
        """
        return self._bulk_ingest(CELL_INDEX, jsonl_path)

    def _bulk_ingest(self, index: str, jsonl_path: str | Path) -> int:
        """Read a JSONL file and bulk-index into Elasticsearch."""
        path = Path(jsonl_path)
        if not path.exists():
            raise FileNotFoundError(f"JSONL file not found: {path}")

        def _actions():
            with open(path) as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    doc = json.loads(line)
                    yield {"_index": index, "_source": doc}

        success, errors = helpers.bulk(
            self.es,
            _actions(),
            chunk_size=500,
            raise_on_error=False,
        )
        # Refresh once at the end so docs become searchable
        self.es.indices.refresh(index=index)

        if errors:
            log.warning("Bulk ingest had %d error(s)", len(errors))
        log.info("Ingested %d docs into %s", success, index)
        return success

    # ── Search ──────────────────────────────────────────────────────────

    def search_similar_tissue(
        self,
        query_vector: list[float],
        k: int = 5,
        num_candidates: int = 100,
        filters: dict[str, Any] | None = None,
    ) -> list[dict]:
        """Find the *k* most similar tissue profiles by cosine similarity.

        Parameters
        ----------
        query_vector : 70-dim tissue embedding
        k            : number of results
        num_candidates : how many candidates kNN considers (higher = more accurate)
        filters      : optional ES filter, e.g. ``{"term": {"clinical.stage": "IIIB"}}``

        Returns
        -------
        List of dicts — each contains:
            _score, patient_id, cell_count, tissue_embedding,
            marker_summary, clinical {diagnosis, stage, mmr_status, pfs_days, …}
        """
        knn_body: dict[str, Any] = {
            "field": "tissue_embedding",
            "query_vector": query_vector,
            "k": k,
            "num_candidates": num_candidates,
        }
        if filters:
            knn_body["filter"] = filters

        resp = self.es.search(index=TISSUE_INDEX, knn=knn_body, size=k)
        return self._parse_hits(resp)

    def search_similar_cell(
        self,
        query_vector: list[float],
        k: int = 10,
        num_candidates: int = 200,
        filters: dict[str, Any] | None = None,
    ) -> list[dict]:
        """Find the *k* most similar cells by cosine similarity.

        Parameters
        ----------
        query_vector : 10-dim cell marker embedding
        k            : number of results
        num_candidates : how many candidates kNN considers
        filters      : optional ES filter, e.g. ``{"term": {"patient_id": "CRC01"}}``

        Returns
        -------
        List of dicts — each contains:
            _score, patient_id, cell_id, marker_embedding,
            spatial, morphology, clinical {diagnosis, stage, …}
        """
        knn_body: dict[str, Any] = {
            "field": "marker_embedding",
            "query_vector": query_vector,
            "k": k,
            "num_candidates": num_candidates,
        }
        if filters:
            knn_body["filter"] = filters

        resp = self.es.search(index=CELL_INDEX, knn=knn_body, size=k)
        return self._parse_hits(resp)

    # ── End-to-end: CSV → embed → search ────────────────────────────────

    def search_tissue_from_csv(
        self,
        csv_path: str | Path,
        patient_id: str = "query_sample",
        k: int = 5,
    ) -> list[dict]:
        """Preprocess a quantification CSV and search for similar tissues.

        This is the main function the agent calls:
            "Find patients with a similar tissue profile to this sample."

        Parameters
        ----------
        csv_path   : path to a single-cell quantification CSV (OncoPathology or Orion format)
        patient_id : label for the query sample
        k          : number of results
        """
        _, tissue_doc, _ = process_csv(Path(csv_path), patient_id)
        query_vec: list[float] = tissue_doc["tissue_embedding"]
        log.info(
            "Query tissue vector (%d-d) generated from %s", len(query_vec), csv_path
        )
        return self.search_similar_tissue(query_vec, k=k)

    def search_cell_from_csv(
        self,
        csv_path: str | Path,
        cell_index: int = 0,
        patient_id: str = "query_sample",
        k: int = 10,
    ) -> list[dict]:
        """Preprocess a CSV, pick one cell by row index, and search for similar cells.

        Parameters
        ----------
        csv_path   : path to a single-cell quantification CSV
        cell_index : which sampled cell (0-based) to use as the query
        patient_id : label for the query sample
        k          : number of results
        """
        cell_docs, _, _ = process_csv(
            Path(csv_path), patient_id, n_sample=max(cell_index + 1, 1)
        )
        idx = min(cell_index, len(cell_docs) - 1)
        query_vec: list[float] = cell_docs[idx]["marker_embedding"]
        log.info(
            "Query cell vector (%d-d) for cell_index=%d from %s",
            len(query_vec),
            idx,
            csv_path,
        )
        return self.search_similar_cell(query_vec, k=k)

    # ── Utilities ───────────────────────────────────────────────────────

    @staticmethod
    def _parse_hits(response: dict) -> list[dict]:
        """Flatten ES response hits into a clean list of dicts."""
        results: list[dict] = []
        for hit in response["hits"]["hits"]:
            doc = hit["_source"]
            doc["_score"] = hit["_score"]
            results.append(doc)
        return results

    def count(self, index: str | None = None) -> dict[str, int]:
        """Return document counts for each index."""
        counts: dict[str, int] = {}
        for name in [TISSUE_INDEX, CELL_INDEX]:
            if index and name != index:
                continue
            if self.es.indices.exists(index=name):
                counts[name] = self.es.count(index=name)["count"]
            else:
                counts[name] = 0
        return counts


# ---------------------------------------------------------------------------
# CLI  — python -m vector_search.elastic {setup|ingest|search|status}
# ---------------------------------------------------------------------------
def main() -> None:
    import argparse

    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s")

    parser = argparse.ArgumentParser(
        description="Elasticsearch vector search management for biomni."
    )
    sub = parser.add_subparsers(dest="command")

    # setup ---------------------------------------------------------------
    p_setup = sub.add_parser("setup", help="Create indices with mappings")
    p_setup.add_argument(
        "--reset",
        action="store_true",
        help="Delete and recreate indices from scratch",
    )

    # ingest --------------------------------------------------------------
    p_ingest = sub.add_parser("ingest", help="Bulk-ingest JSONL embeddings")
    p_ingest.add_argument("--tissue", type=str, help="Path to tissue_embeddings.jsonl")
    p_ingest.add_argument("--cells", type=str, help="Path to cell_embeddings.jsonl")

    # search --------------------------------------------------------------
    p_search = sub.add_parser("search", help="Test search from a CSV file")
    p_search.add_argument("--csv", type=str, required=True, help="Path to quantification CSV")
    p_search.add_argument("--patient-id", type=str, default="query_sample")
    p_search.add_argument(
        "--level",
        choices=["tissue", "cell"],
        default="tissue",
        help="Search at tissue or cell level (default: tissue)",
    )
    p_search.add_argument("-k", type=int, default=5, help="Number of results")

    # status --------------------------------------------------------------
    sub.add_parser("status", help="Show document counts per index")

    args = parser.parse_args()
    vs = VectorSearchClient()

    if args.command == "setup":
        vs.create_indices(delete_existing=args.reset)

    elif args.command == "ingest":
        if args.tissue:
            vs.ingest_tissue_jsonl(args.tissue)
        if args.cells:
            vs.ingest_cell_jsonl(args.cells)
        if not args.tissue and not args.cells:
            parser.error("Provide at least one of --tissue or --cells")

    elif args.command == "search":
        if args.level == "tissue":
            hits = vs.search_tissue_from_csv(args.csv, args.patient_id, k=args.k)
        else:
            hits = vs.search_cell_from_csv(
                args.csv, cell_index=0, patient_id=args.patient_id, k=args.k
            )
        for i, h in enumerate(hits):
            # Print everything except the raw embedding vectors (too noisy)
            display = {
                k: v
                for k, v in h.items()
                if k not in ("tissue_embedding", "marker_embedding", "marker_summary")
            }
            print(f"\n--- Hit {i + 1}  (score={h['_score']:.4f}) ---")
            print(json.dumps(display, indent=2, default=str))

    elif args.command == "status":
        counts = vs.count()
        print(json.dumps(counts, indent=2))

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
