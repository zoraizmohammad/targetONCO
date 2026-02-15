#!/usr/bin/env python3
"""Example: search Elasticsearch for similar tissues and cells.

Usage:
    cd backend
    python -m vector_search.example_search
"""

from __future__ import annotations

import json
import logging

from vector_search.elastic import VectorSearchClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s")
log = logging.getLogger(__name__)

# The query CSV — OncoPathology quantification output
QUERY_CSV = "biomni/data/demo_1/quantification/1_cell.csv"


def main() -> None:
    vs = VectorSearchClient()

    # ── 1. Tissue-level search ──────────────────────────────────────────
    print("\n" + "=" * 70)
    print("  TISSUE-LEVEL SEARCH")
    print("  Query: tissue profile of", QUERY_CSV)
    print("=" * 70)

    tissue_hits = vs.search_tissue_from_csv(QUERY_CSV, patient_id="demo_1", k=5)

    for i, hit in enumerate(tissue_hits, 1):
        c = hit["clinical"]
        print(f"\n  Hit {i}  (cosine score = {hit['_score']:.4f})")
        print(f"    Patient ID : {hit['patient_id']}")
        print(f"    Cell count : {hit['cell_count']}")
        print(f"    Diagnosis  : {c['diagnosis']}")
        print(f"    Location   : {c.get('location', 'N/A')}")
        print(f"    Stage      : {c['stage']}")
        print(f"    TNM        : {c.get('tnm', 'N/A')}")
        print(f"    MMR status : {c['mmr_status']}")
        print(f"    PFS (days) : {c['pfs_days']}")
        print(f"    Recurrence : {c['recurrence']}")
        print(f"    Treatment  : {c['treatment']}")

    # ── 2. Cell-level search ────────────────────────────────────────────
    print("\n" + "=" * 70)
    print("  CELL-LEVEL SEARCH")
    print("  Query: first cell of", QUERY_CSV)
    print("=" * 70)

    cell_hits = vs.search_cell_from_csv(
        QUERY_CSV, cell_index=0, patient_id="demo_1", k=5
    )

    for i, hit in enumerate(cell_hits, 1):
        c = hit["clinical"]
        emb = hit.get("marker_embedding")
        emb_str = f"[{', '.join(f'{v:.3f}' for v in emb)}]" if emb else "(not returned by ES)"
        spatial = hit.get("spatial", {})
        morph = hit.get("morphology", {})
        print(f"\n  Hit {i}  (cosine score = {hit['_score']:.4f})")
        print(f"    Patient ID : {hit['patient_id']}")
        print(f"    Cell ID    : {hit['cell_id']}")
        print(f"    Embedding  : {emb_str}")
        print(f"    Spatial    : X={spatial.get('X_centroid', 'N/A')}, Y={spatial.get('Y_centroid', 'N/A')}")
        print(f"    Area       : {morph.get('Area', 'N/A')}")
        print(f"    Diagnosis  : {c['diagnosis']}")
        print(f"    Stage      : {c['stage']}")
        print(f"    MMR status : {c['mmr_status']}")
        print(f"    Treatment  : {c['treatment']}")

    print("\n" + "=" * 70)
    print("  Done!")
    print("=" * 70)


if __name__ == "__main__":
    main()
