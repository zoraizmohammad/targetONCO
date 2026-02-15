# Vector Search System for Multiplexed Tissue Imaging

A production-ready Elasticsearch-based similarity search system for finding similar tissues and cells across patient cohorts using multiplexed imaging data.

## Overview

The vector search system enables researchers to:
- **Find similar tissue profiles**: Identify patients with comparable marker expression patterns
- **Match individual cells**: Discover cells with similar phenotypes across different samples
- **Filter by clinical metadata**: Narrow results by stage, MMR status, treatment, etc.
- **Cross-dataset compatibility**: Search across Orion-CRC and OncoPathology datasets seamlessly

### Key Features

- **Two-Level Embeddings**: Tissue-level (70-dim) and cell-level (10-dim) vector representations
- **Automatic Dataset Detection**: Handles both Orion-CRC and OncoPathology CSV formats
- **Clinical Metadata Integration**: Rich clinical annotations (diagnosis, stage, MMR, PFS, treatment)
- **Elasticsearch Integration**: Production-ready kNN search with cosine similarity
- **End-to-End Pipeline**: From raw CSVs to searchable embeddings

---

## Table of Contents

1. [Architecture](#architecture)
2. [Installation & Setup](#installation--setup)
3. [Quick Start](#quick-start)
4. [Preprocessing Pipeline](#preprocessing-pipeline)
5. [Elasticsearch Operations](#elasticsearch-operations)
6. [Search API](#search-api)
7. [Configuration](#configuration)
8. [Data Formats](#data-formats)
9. [Clinical Metadata](#clinical-metadata)
10. [Examples](#examples)

---

## Architecture

### System Overview

```
Quantification CSV (Orion-CRC or OncoPathology)
    ↓
Preprocessing (preprocess.py)
    ├─→ Extract 10 common markers
    ├─→ Normalize (arcsinh + z-score)
    ├─→ Generate tissue embedding (70-d: 7 stats × 10 markers)
    └─→ Generate cell embeddings (10-d: normalized marker intensities)
    ↓
JSONL Files
    ├─→ tissue_embeddings.jsonl
    └─→ cell_embeddings.jsonl
    ↓
Elasticsearch Ingestion (elastic.py)
    ├─→ biomni-tissue-embeddings index
    └─→ biomni-cell-embeddings index
    ↓
kNN Search (cosine similarity)
    ├─→ Tissue-level search
    └─→ Cell-level search
```

### Embedding Strategy

#### Tissue-Level Embeddings (70 dimensions)

For each of the 10 common markers, compute 7 statistics:
- Mean
- Standard deviation
- 10th percentile
- 25th percentile (Q1)
- Median (50th percentile)
- 75th percentile (Q3)
- 90th percentile

**Total**: 10 markers × 7 stats = 70-dimensional vector

This captures the overall tissue phenotype distribution.

#### Cell-Level Embeddings (10 dimensions)

Direct normalized marker intensities for each cell:
- Arcsinh transformation (cofactor = 5.0)
- Z-score normalization per marker
- One vector per cell (subsampled: 5000 cells per patient by default)

**Total**: 10-dimensional vector (one per marker)

This captures individual cell phenotypes.

---

## Installation & Setup

### Prerequisites

```bash
# Python dependencies
pip install pandas numpy elasticsearch

# Elasticsearch (choose one):
# Option 1: Local Elasticsearch
# Download from https://www.elastic.co/downloads/elasticsearch

# Option 2: Elastic Cloud
# Sign up at https://cloud.elastic.co
```

### Environment Variables

Set up Elasticsearch connection:

```bash
# For local Elasticsearch
export ES_URL="http://localhost:9200"
export ES_API_KEY=""  # Leave empty for local

# For Elastic Cloud
export ES_URL="https://your-cluster.es.us-east-1.aws.cloud.es.io:9243"
export ES_API_KEY="your-api-key-here"
```

### Initial Setup

```bash
cd backend/vector_search

# 1. Create Elasticsearch indices
python -m vector_search.elastic setup

# 2. Preprocess your data (see Preprocessing Pipeline)
python -m vector_search.preprocess --input-dir /path/to/csvs --output-dir ./embeddings

# 3. Ingest into Elasticsearch
python -m vector_search.elastic ingest --tissue ./embeddings/tissue_embeddings.jsonl --cells ./embeddings/cell_embeddings.jsonl
```

---

## Quick Start

### 1. Preprocess Quantification CSVs

```bash
# Batch mode (multiple patients)
python -m vector_search.preprocess \
    --input-dir /path/to/orion_crc \
    --output-dir ./orion_embeddings

# Single file mode
python -m vector_search.preprocess \
    --csv /path/to/sample_cell.csv \
    --patient-id my_sample \
    --output-dir ./my_embeddings
```

### 2. Ingest into Elasticsearch

```bash
# Create indices
python -m vector_search.elastic setup

# Ingest embeddings
python -m vector_search.elastic ingest \
    --tissue ./orion_embeddings/tissue_embeddings.jsonl \
    --cells ./orion_embeddings/cell_embeddings.jsonl
```

### 3. Search for Similar Tissues

```python
from vector_search.elastic import VectorSearchClient

vs = VectorSearchClient()

# Search from a CSV file
hits = vs.search_tissue_from_csv(
    csv_path="/path/to/query_sample.csv",
    patient_id="query_patient",
    k=5
)

for hit in hits:
    print(f"Patient: {hit['patient_id']}, Score: {hit['_score']:.4f}")
    print(f"  Stage: {hit['clinical']['stage']}")
    print(f"  MMR: {hit['clinical']['mmr_status']}")
```

---

## Preprocessing Pipeline

### Overview

The preprocessing pipeline (`preprocess.py`) converts quantification CSVs into searchable embeddings:

1. **Dataset Detection**: Automatically detects Orion-CRC vs OncoPathology format
2. **Marker Extraction**: Extracts the 10 common markers (see Configuration)
3. **Normalization**: 
   - Arcsinh transformation (cofactor = 5.0)
   - Z-score normalization per marker
4. **Embedding Generation**:
   - Tissue-level: Aggregate statistics (70-dim)
   - Cell-level: Normalized intensities (10-dim, subsampled)

### Command-Line Interface

#### Batch Processing

Process all CSVs in a directory structure:

```bash
python -m vector_search.preprocess \
    --input-dir /path/to/orion_crc \
    --output-dir ./orion_embeddings \
    --n-sample 5000
```

**Expected directory structure**:
```
orion_crc/
├── CRC01/
│   └── P37_...-CRC01.csv
├── CRC02/
│   └── P37_...-CRC02.csv
└── ...
```

#### Single File Processing

Process a single CSV:

```bash
python -m vector_search.preprocess \
    --csv /path/to/sample_cell.csv \
    --patient-id my_sample \
    --output-dir ./my_embeddings \
    --n-sample 5000
```

### Output Files

After preprocessing, you'll get:

- **`tissue_embeddings.jsonl`**: One document per patient/sample
  - `patient_id`: Patient identifier
  - `tissue_embedding`: 70-dimensional vector
  - `cell_count`: Total number of cells
  - `marker_summary`: Per-marker statistics
  - `clinical`: Clinical metadata

- **`cell_embeddings.jsonl`**: One document per sampled cell
  - `patient_id`: Patient identifier
  - `cell_id`: Cell identifier
  - `marker_embedding`: 10-dimensional vector
  - `spatial`: X/Y coordinates
  - `morphology`: Cell shape features
  - `clinical`: Clinical metadata

- **`metadata.json`**: Processing metadata
  - Marker names and descriptions
  - Embedding dimensions
  - Normalization parameters
  - Patient counts

### Python API

```python
from pathlib import Path
from vector_search.preprocess import process_csv

# Process a single CSV
cell_docs, tissue_doc, norm_info = process_csv(
    csv_path=Path("sample_cell.csv"),
    patient_id="my_sample",
    n_sample=5000
)

# cell_docs: list of cell embedding documents
# tissue_doc: single tissue embedding document
# norm_info: normalization parameters
```

---

## Elasticsearch Operations

### Index Management

```python
from vector_search.elastic import VectorSearchClient

vs = VectorSearchClient()

# Create indices (one-time setup)
vs.create_indices(delete_existing=False)

# Delete indices (clean slate)
vs.delete_indices()

# Check document counts
counts = vs.count()
# → {"biomni-tissue-embeddings": 40, "biomni-cell-embeddings": 200000}
```

### Ingestion

```python
# Ingest tissue embeddings
tissue_count = vs.ingest_tissue_jsonl("./embeddings/tissue_embeddings.jsonl")

# Ingest cell embeddings
cell_count = vs.ingest_cell_jsonl("./embeddings/cell_embeddings.jsonl")

print(f"Ingested {tissue_count} tissue docs, {cell_count} cell docs")
```

### CLI Commands

```bash
# Setup indices
python -m vector_search.elastic setup [--reset]

# Ingest embeddings
python -m vector_search.elastic ingest \
    --tissue ./embeddings/tissue_embeddings.jsonl \
    --cells ./embeddings/cell_embeddings.jsonl

# Check status
python -m vector_search.elastic status
```

---

## Search API

### Tissue-Level Search

Find patients with similar overall tissue marker profiles:

```python
from vector_search.elastic import VectorSearchClient

vs = VectorSearchClient()

# Search from CSV (recommended)
hits = vs.search_tissue_from_csv(
    csv_path="/path/to/query_sample.csv",
    patient_id="query_patient",
    k=5
)

# Search with raw vector
hits = vs.search_similar_tissue(
    query_vector=[0.1, 0.2, ...],  # 70-dim vector
    k=5,
    num_candidates=100
)

# Filtered search
hits = vs.search_similar_tissue(
    query_vector=vec,
    k=5,
    filters={"term": {"clinical.stage": "IIIB"}}
)
```

### Cell-Level Search

Find individual cells with similar marker profiles:

```python
# Search from CSV
hits = vs.search_cell_from_csv(
    csv_path="/path/to/query_sample.csv",
    cell_index=0,  # 0-based index of cell to query
    patient_id="query_patient",
    k=10
)

# Search with raw vector
hits = vs.search_similar_cell(
    query_vector=[0.1, 0.2, ...],  # 10-dim vector
    k=10,
    num_candidates=200
)

# Filtered search (e.g., only cells from stage III+ patients)
hits = vs.search_similar_cell(
    query_vector=vec,
    k=10,
    filters={"terms": {"clinical.stage": ["IIIA", "IIIB", "IIIC", "IVA", "IVB"]}}
)
```

### Search Results

Each hit contains:

**Tissue-level hits**:
- `patient_id`: Patient identifier
- `_score`: Cosine similarity (0-1, higher = more similar)
- `cell_count`: Total cells in tissue
- `tissue_embedding`: 70-dim vector (usually excluded from display)
- `marker_summary`: Per-marker statistics
- `clinical`: Clinical metadata (see Clinical Metadata section)

**Cell-level hits**:
- `patient_id`: Patient identifier
- `cell_id`: Cell identifier
- `_score`: Cosine similarity
- `marker_embedding`: 10-dim vector (usually excluded from display)
- `spatial`: `{X_centroid, Y_centroid}`
- `morphology`: `{Area, MajorAxisLength, MinorAxisLength, Eccentricity, Solidity, Extent, Orientation}`
- `clinical`: Clinical metadata

---

## Configuration

### Common Markers

The system uses 10 markers that are common between Orion-CRC and OncoPathology datasets:

| Canonical Name | Orion-CRC Column | OncoPathology Column | Description |
|----------------|------------------|---------------------|-------------|
| CD31 | `CD31` | `CD31` | Endothelial (vasculature) |
| CD45 | `CD45` | `CD45` | Pan-leukocyte |
| CD4 | `CD4` | `CD4` | Helper T cells |
| FOXP3 | `FOXP3` | `FOXP3` | Regulatory T cells |
| CD8 | `CD8a` | `CD8A` | Cytotoxic T cells |
| CD163 | `CD163` | `CD163` | M2 macrophages |
| E_cadherin | `E-cadherin` | `ECAD` | Epithelial adhesion |
| SMA | `SMA` | `SMA` | Smooth muscle / stroma |
| Pan_CK | `Pan-CK` | `KERATIN` | Pan-cytokeratin (epithelial) |
| CD3 | `CD3e` | `CD3D` | T cell lineage (CD3 complex) |

### Normalization Parameters

- **Arcsinh cofactor**: `5.0` (standard for CyCIF/multiplex imaging)
- **Z-score normalization**: Per-marker normalization across all cells
- **Cell subsampling**: `5000` cells per patient (configurable)

### Embedding Dimensions

- **Cell embeddings**: `10` dimensions (one per marker)
- **Tissue embeddings**: `70` dimensions (7 stats × 10 markers)

---

## Data Formats

### Input: Quantification CSV

The system accepts CSVs from:
- **Orion-CRC pipeline**: Uses column names like `CD8a`, `E-cadherin`
- **OncoPathology pipeline**: Uses column names like `CD8A`, `ECAD`

**Required columns**:
- Marker intensity columns (10 common markers)
- `X_centroid`, `Y_centroid` (spatial coordinates)
- `CellID` (cell identifier)
- Optional morphology columns: `Area`, `MajorAxisLength`, `MinorAxisLength`, `Eccentricity`, `Solidity`, `Extent`, `Orientation`

**Example CSV structure**:
```csv
CellID,X_centroid,Y_centroid,CD31,CD45,CD4,FOXP3,CD8a,CD163,E-cadherin,SMA,Pan-CK,CD3e,Area,...
1,1234.5,567.8,0.12,0.45,0.01,0.0,0.23,0.05,0.67,0.12,0.89,0.34,125.3,...
2,1235.1,568.2,0.11,0.44,0.02,0.0,0.24,0.06,0.68,0.11,0.88,0.35,124.8,...
```

### Output: JSONL Format

**Tissue embedding document**:
```json
{
  "patient_id": "CRC01",
  "tissue_embedding": [0.123, -0.456, 0.789, ...],  // 70 values
  "cell_count": 125000,
  "marker_summary": {
    "CD31": {"mean": 0.123, "std": 0.456, "q10": 0.01, "q25": 0.05, "median": 0.12, "q75": 0.23, "q90": 0.45},
    ...
  },
  "clinical": {
    "diagnosis": "Adenocarcinoma",
    "stage": "IIIB",
    "mmr_status": "dMMR",
    ...
  }
}
```

**Cell embedding document**:
```json
{
  "patient_id": "CRC01",
  "cell_id": 12345,
  "marker_embedding": [0.123, -0.456, 0.789, ...],  // 10 values
  "spatial": {"X_centroid": 1234.5, "Y_centroid": 567.8},
  "morphology": {"Area": 125.3, "MajorAxisLength": 15.2, ...},
  "clinical": {
    "diagnosis": "Adenocarcinoma",
    "stage": "IIIB",
    ...
  }
}
```

---

## Clinical Metadata

Each embedding document includes clinical metadata from the Orion-CRC cohort (Lin et al. 2023, Nature Cancer):

### Available Fields

- **`diagnosis`**: Histological subtype (e.g., "Adenocarcinoma")
- **`location`**: Primary tumor site (e.g., "Sigmoid", "Rectum", "Cecum")
- **`stage`**: AJCC stage (e.g., "I", "IIA", "IIIB", "IVA")
- **`tnm`**: Pathological TNM staging (e.g., "pT3 N1a cM0")
- **`mmr_status`**: Mismatch repair status
  - `"pMMR"`: Proficient/intact MMR
  - `"dMMR"`: Deficient MMR
- **`pfs_days`**: Progression-free survival in days
- **`recurrence`**: Boolean indicating disease recurrence
- **`treatment`**: Treatment received (e.g., "Surgery + adjuvant FOLFOX")

### Using Clinical Filters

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

# Only non-recurrent cases
hits = vs.search_similar_tissue(
    query_vector=vec,
    k=5,
    filters={"term": {"clinical.recurrence": False}}
)

# Combined filters (AND logic)
hits = vs.search_similar_tissue(
    query_vector=vec,
    k=5,
    filters={
        "bool": {
            "must": [
                {"term": {"clinical.stage": "IIIB"}},
                {"term": {"clinical.mmr_status": "dMMR"}}
            ]
        }
    }
)
```

---

## Examples

### Example 1: Complete Workflow

```python
from pathlib import Path
from vector_search.preprocess import process_csv
from vector_search.elastic import VectorSearchClient

# 1. Preprocess a query CSV
cell_docs, tissue_doc, norm_info = process_csv(
    csv_path=Path("query_sample.csv"),
    patient_id="query_patient",
    n_sample=5000
)

# 2. Search for similar tissues
vs = VectorSearchClient()
hits = vs.search_tissue_from_csv(
    csv_path="query_sample.csv",
    patient_id="query_patient",
    k=5
)

# 3. Display results
for i, hit in enumerate(hits, 1):
    print(f"\nHit {i} (score: {hit['_score']:.4f})")
    print(f"  Patient: {hit['patient_id']}")
    print(f"  Stage: {hit['clinical']['stage']}")
    print(f"  MMR: {hit['clinical']['mmr_status']}")
    print(f"  PFS: {hit['clinical']['pfs_days']} days")
```

### Example 2: Cell-Level Analysis

```python
from vector_search.elastic import VectorSearchClient

vs = VectorSearchClient()

# Find cells similar to the first cell in query_sample.csv
hits = vs.search_cell_from_csv(
    csv_path="query_sample.csv",
    cell_index=0,
    patient_id="query_patient",
    k=10
)

# Analyze spatial distribution of similar cells
for hit in hits:
    spatial = hit.get("spatial", {})
    print(f"Cell {hit['cell_id']} from {hit['patient_id']}")
    print(f"  Position: ({spatial.get('X_centroid')}, {spatial.get('Y_centroid')})")
    print(f"  Area: {hit.get('morphology', {}).get('Area')}")
```

### Example 3: Filtered Search for Clinical Research

```python
from vector_search.elastic import VectorSearchClient

vs = VectorSearchClient()

# Find similar tissues in stage III+ dMMR patients
hits = vs.search_similar_tissue(
    query_vector=query_tissue_vec,  # 70-dim vector
    k=10,
    filters={
        "bool": {
            "must": [
                {"terms": {"clinical.stage": ["IIIA", "IIIB", "IIIC", "IVA", "IVB"]}},
                {"term": {"clinical.mmr_status": "dMMR"}}
            ]
        }
    }
)

# Analyze treatment response
for hit in hits:
    clinical = hit["clinical"]
    print(f"{hit['patient_id']}: {clinical['treatment']}")
    print(f"  PFS: {clinical['pfs_days']} days, Recurrence: {clinical['recurrence']}")
```

### Example 4: Batch Processing

```bash
# 1. Preprocess all patients
python -m vector_search.preprocess \
    --input-dir /data/orion_crc \
    --output-dir ./orion_embeddings

# 2. Ingest into Elasticsearch
python -m vector_search.elastic ingest \
    --tissue ./orion_embeddings/tissue_embeddings.jsonl \
    --cells ./orion_embeddings/cell_embeddings.jsonl

# 3. Run example search
python -m vector_search.example_search
```

---

## Integration with Biomni Agent

The vector search system is integrated into the Biomni agent framework. The agent can automatically:

1. **Run searches** from quantification CSVs
2. **Interpret results** with clinical context
3. **Generate insights** about similar cases

**Example agent usage**:
```python
from biomni.agent import ClaudeSDKAgent

agent = ClaudeSDKAgent()

# Agent automatically uses vector search
agent.go("""
Find the 5 most similar tissue profiles to sample_cell.csv.
Focus on stage III+ patients with dMMR status.
What do the treatment outcomes tell us?
""")
```

See [`../biomni/skills/search/vector_search.md`](../biomni/skills/search/vector_search.md) for agent integration details.

---

## Performance Considerations

### Index Size

- **Tissue index**: ~40 documents (one per patient)
- **Cell index**: ~200,000 documents (5000 cells × 40 patients)
- **Storage**: ~50-100 MB per index (depending on metadata)

### Search Performance

- **Tissue search**: < 10ms (small index)
- **Cell search**: < 50ms (with proper `num_candidates` tuning)
- **Filtered search**: Performance depends on filter selectivity

### Optimization Tips

1. **Adjust `num_candidates`**: Higher values = more accurate but slower
   - Tissue: `num_candidates=100` (default)
   - Cell: `num_candidates=200` (default)

2. **Use filters**: Pre-filtering reduces search space significantly

3. **Subsampling**: Reduce `n_sample` if cell index becomes too large

---

## Troubleshooting

### Common Issues

**"No module named 'vector_search'"**
```bash
# Make sure you're in the backend directory
cd backend
python -m vector_search.elastic setup
```

**"Connection refused"**
```bash
# Check Elasticsearch is running
curl http://localhost:9200
# Or check Elastic Cloud credentials
```

**"Index not found"**
```bash
# Create indices first
python -m vector_search.elastic setup
```

**"Column not found"**
- Check that your CSV has the required marker columns
- Verify dataset format (Orion-CRC vs OncoPathology)
- See `config.py` for expected column names

---

## API Reference

### `VectorSearchClient`

Main client class for Elasticsearch operations.

**Methods**:
- `create_indices(delete_existing=False)`: Create Elasticsearch indices
- `delete_indices()`: Delete all indices
- `ingest_tissue_jsonl(jsonl_path)`: Bulk ingest tissue embeddings
- `ingest_cell_jsonl(jsonl_path)`: Bulk ingest cell embeddings
- `search_similar_tissue(query_vector, k, num_candidates, filters)`: Tissue search
- `search_similar_cell(query_vector, k, num_candidates, filters)`: Cell search
- `search_tissue_from_csv(csv_path, patient_id, k)`: End-to-end tissue search
- `search_cell_from_csv(csv_path, cell_index, patient_id, k)`: End-to-end cell search
- `count(index=None)`: Get document counts

### `process_csv(csv_path, patient_id, n_sample)`

Process a single quantification CSV into embeddings.

**Returns**: `(cell_docs, tissue_doc, norm_info)`

---

## Citation

If you use this vector search system, please cite:

1. **Orion-CRC Dataset**:
```bibtex
@article{lin2023spatial,
  title={Spatial architecture of the immune microenvironment ...},
  author={Lin, Jia-Ren and others},
  journal={Nature Cancer},
  year={2023}
}
```

2. **OncoPathology Implementation**:
```bibtex
@software{oncopathology2025,
  title={OncoPathology: Extended Biomni for Spatial Proteomics},
  author={targetONCO Contributors},
  year={2025}
}
```

---

## License

Apache 2.0 (same as Biomni base framework)

---

## Contact & Support

- **Issues**: GitHub Issues for bug reports
- **Documentation**: See [`../biomni/README.md`](../biomni/README.md) for full context
- **Integration**: See [`../biomni/skills/search/vector_search.md`](../biomni/skills/search/vector_search.md) for agent usage

