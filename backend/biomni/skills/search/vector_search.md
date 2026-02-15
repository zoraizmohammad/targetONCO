# Vector Search Skill — Find Similar Tissues & Cells in Elasticsearch

Search an Elasticsearch database of Orion-CRC patient data for tissues or cells
that are most similar to a given quantification CSV. Returns full clinical metadata
(diagnosis, stage, MMR status, PFS, treatment, recurrence) for each match.

## Prerequisites

- Elasticsearch index already populated (run `python -m vector_search.ingest_crc` once)
- The `elasticsearch` Python package must be installed (`pip install elasticsearch`)

---

## Quick Start: Tissue-Level Search

Find patients whose overall tissue marker profile is most similar to a query CSV.

```python
from vector_search.elastic import VectorSearchClient

vs = VectorSearchClient()
hits = vs.search_tissue_from_csv(
    csv_path="/path/to/quantification/sample_cell.csv",  # OncoPathology or Orion CSV
    patient_id="my_sample",
    k=5,
)

for h in hits:
    c = h["clinical"]
    print(f"Patient: {h['patient_id']}  Score: {h['_score']:.4f}")
    print(f"  Diagnosis : {c['diagnosis']}")
    print(f"  Stage     : {c['stage']}")
    print(f"  MMR       : {c['mmr_status']}")
    print(f"  PFS (days): {c['pfs_days']}")
    print(f"  Treatment : {c['treatment']}")
    print(f"  Recurrence: {c['recurrence']}")
    print()
```

---

## Quick Start: Cell-Level Search

Find individual cells in the database most similar to a specific cell from a query CSV.

```python
from vector_search.elastic import VectorSearchClient

vs = VectorSearchClient()
hits = vs.search_cell_from_csv(
    csv_path="/path/to/quantification/sample_cell.csv",
    cell_index=0,         # 0-based index of the cell to query
    patient_id="my_sample",
    k=10,
)

for h in hits:
    c = h["clinical"]
    print(f"Patient: {h['patient_id']}  Cell: {h['cell_id']}  Score: {h['_score']:.4f}")
    print(f"  Stage: {c['stage']}  MMR: {c['mmr_status']}  Treatment: {c['treatment']}")
    print()
```

---

## Searching with a Raw Vector

If you already have an embedding vector (e.g. from `preprocess.py`), search directly:

```python
from vector_search.elastic import VectorSearchClient

vs = VectorSearchClient()

# Tissue search (70-dim vector)
tissue_hits = vs.search_similar_tissue(query_vector=[...], k=5)

# Cell search (10-dim vector)
cell_hits = vs.search_similar_cell(query_vector=[...], k=10)
```

---

## Filtered Search

Narrow results by clinical attributes:

```python
# Only stage III+ patients
hits = vs.search_similar_tissue(
    query_vector=vec,
    k=5,
    filters={"terms": {"clinical.stage": ["IIIA", "IIIB", "IIIC", "IVA", "IVB"]}}
)

# Only dMMR patients
hits = vs.search_similar_tissue(
    query_vector=vec,
    k=5,
    filters={"term": {"clinical.mmr_status": "dMMR"}}
)

# Only cells from a specific patient
hits = vs.search_similar_cell(
    query_vector=vec,
    k=10,
    filters={"term": {"patient_id": "CRC01"}}
)
```

---

## Generating Embeddings from CSV (without searching)

To preprocess a CSV into embeddings without searching:

```python
from pathlib import Path
from vector_search.preprocess import process_csv

cell_docs, tissue_doc, norm_info = process_csv(
    csv_path=Path("/path/to/quantification/sample_cell.csv"),
    patient_id="my_sample",
    n_sample=500,
)

# tissue_doc["tissue_embedding"] → 70-dim vector
# cell_docs[i]["marker_embedding"] → 10-dim vector per cell
```

---

## Database Status

```python
from vector_search.elastic import VectorSearchClient
vs = VectorSearchClient()
print(vs.count())
# → {"biomni-tissue-embeddings": 5, "biomni-cell-embeddings": 2500}
```

---

## What the Search Returns

### Tissue-level hit fields
| Field | Description |
|-------|-------------|
| `patient_id` | Patient identifier (e.g. CRC01) |
| `_score` | Cosine similarity (0–1, higher = more similar) |
| `cell_count` | Total cells in the tissue |
| `marker_summary` | Per-marker statistics (mean, std, quartiles) |
| `clinical.diagnosis` | Histological subtype |
| `clinical.location` | Primary tumour site |
| `clinical.stage` | AJCC stage (I–IVB) |
| `clinical.tnm` | Pathological TNM staging |
| `clinical.mmr_status` | Mismatch repair: pMMR or dMMR |
| `clinical.pfs_days` | Progression-free survival (days) |
| `clinical.recurrence` | Whether disease recurred (true/false) |
| `clinical.treatment` | Treatment received |

### Cell-level hit fields
All clinical fields above, plus:
| Field | Description |
|-------|-------------|
| `cell_id` | Cell identifier within the patient |
| `spatial.X_centroid` | X position of cell |
| `spatial.Y_centroid` | Y position of cell |
| `morphology.Area` | Cell area in pixels |
| `morphology.Eccentricity` | Cell shape eccentricity |

---

## Common Markers Used (10 shared between Orion-CRC and OncoPathology)

CD31, CD45, CD4, FOXP3, CD8, CD163, E-cadherin, SMA, Pan-CK, CD3

These markers are automatically mapped between dataset formats. The CSV can be in
either Orion-CRC format (e.g. `CD8a`, `E-cadherin`) or OncoPathology format (e.g. `CD8A`, `ECAD`).
