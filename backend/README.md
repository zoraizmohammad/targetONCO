# targetONCO Backend

AI-powered biomedical oncology agent backend built with [Biomni](https://github.com/snap-stanford/biomni) and Claude Agent SDK. Specialized for spatial proteomics, oncology research, and clinical radiology workflows.

## Overview

Three integrated systems:

1. **OncoPathology (biomni/)**: Extended Biomni for spatial proteomics (segmentation → quantification → analysis)
2. **Vector Search (vector_search/)**: Elasticsearch similarity search for tissues/cells across patient cohorts
3. **OncoRAX (xray/OncoRAX/)**: Multi-turn agentic pipeline for radiology reports with cancer detection

---

## Components

### OncoPathology (biomni/)

**Features**: Complete spatial proteomics pipeline (UnMicst → S3segmenter → mcquant), 100+ tools, dual agents (ClaudeSDKAgent/A1), containerized execution, skills library.

**Pipeline**: `Raw OME-TIFF → Probability Maps → Cell Segmentation → Quantification → CSV`

**Docs**: [`biomni/README.md`](./biomni/README.md)

### Vector Search (vector_search/)

**Features**: Two-level embeddings (tissue 70-dim, cell 10-dim), automatic format detection (Orion-CRC/OncoPathology), clinical metadata (stage, MMR, PFS, treatment), filtered search, end-to-end CSV processing.

**Embeddings**: Tissue = 7 stats × 10 markers; Cell = normalized marker intensities (arcsinh + z-score)

**Docs**: [`vector_search/README.md`](./vector_search/README.md)

### OncoRAX (xray/OncoRAX/)

**Features**: 6-stage pipeline (Inference → Critique → Retrieval → Revision → Differential → Report), Bayesian differential diagnosis (8+ conditions), quality assurance, Elasticsearch case retrieval (310 cases), structured reports, 100% cancer detection rate (Mass/Nodule in top 3).

**Pipeline**: `Image → OncoRAX → Critique → Retrieval → Revision → Differential → Report`

**Docs**: [`xray/OncoRAX/README.md`](./xray/OncoRAX/README.md)

---

## Installation

### Prerequisites

Python ≥ 3.11, Node.js, Docker Desktop, Elasticsearch (optional)

### Setup

```bash
# 1. Create conda environment
conda create -n treehacks26 python=3.11 -y
conda activate treehacks26

# 2. Install Node.js & Claude Code CLI
brew install node
npm install -g @anthropic-ai/claude-code
claude login

# 3. Install backend
cd backend
python -m pip install -e .

# 4. Set API key
export ANTHROPIC_API_KEY="sk-ant-..."
```

### Docker (Optional)

```bash
docker pull labsyspharm/mcquant:arm64-local
docker pull labsyspharm/unmicst:arm64-local
docker pull labsyspharm/s3segmenter:arm64-local
```

### Elasticsearch (Optional)

```bash
export ES_URL="http://localhost:9200"  # Local
# Or Elastic Cloud: export ES_URL="https://your-cluster.es..." && export ES_API_KEY="..."
```

---

## Usage

### OncoPathology

```python
from biomni.agent import ClaudeSDKAgent
agent = ClaudeSDKAgent()
agent.go("Run full OncoPathology pipeline on image.ome.tif")
```

### Vector Search

```python
from vector_search.elastic import VectorSearchClient
vs = VectorSearchClient()
hits = vs.search_tissue_from_csv("sample_cell.csv", patient_id="query", k=5)
```

### OncoRAX

```bash
python xray/OncoRAX/scripts/run_case.py --image demo/chest/normal1.jpg --output report.json
```

### CLI

```bash
biomni                    # Interactive
biomni -p "Your prompt"   # Non-interactive
```

---

## Configuration

```bash
# Required
export ANTHROPIC_API_KEY="sk-ant-..."

# Optional
export BIOMNI_PATH="data"
export BIOMNI_TIMEOUT_SECONDS="1800"
export BIOMNI_LLM="claude-sonnet-4-20250514"
export BIOMNI_COMMERCIAL_MODE="false"
```

---

## Documentation

- **OncoPathology**: [`biomni/README.md`](./biomni/README.md)
- **Vector Search**: [`vector_search/README.md`](./vector_search/README.md)
- **OncoRAX**: [`xray/OncoRAX/README.md`](./xray/OncoRAX/README.md)

---

## License

Apache 2.0

---

## Citation

**Biomni**: `@article{huang2025biomni, title={Biomni: A General-Purpose Biomedical AI Agent}, journal={bioRxiv}, year={2025}}`

**OncoPathology**: `@software{oncopathology2025, title={OncoPathology: Extended Biomni for Spatial Proteomics}, year={2025}}`
