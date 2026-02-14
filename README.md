# targetONCO

AI-powered biomedical oncology agent for precision cancer target discovery — built with [Biomni](https://github.com/snap-stanford/biomni) and the Claude Agent SDK.

## What It Does

targetONCO helps researchers identify and validate therapeutic targets for cancer by combining:

- **Large-scale biomedical data** — gene dependencies (DepMap), protein interactions, gene expression (GTEx), GWAS catalogs, knowledge graphs, and more
- **AI-driven analysis** — an interactive agent that reasons over multi-modal datasets, runs bioinformatics pipelines, and generates actionable insights
- **Spatial proteomics & imaging** — containerized tools for cell segmentation, quantification, and spatial analysis via Docker

## Project Structure

```
targetONCO/
├── frontend/         # React UI + FastAPI server
│   ├── dev.sh        # One-command dev launcher
│   ├── server/       # FastAPI WebSocket bridge to agent
│   └── src/          # React + TypeScript + Tailwind
├── backend/          # Biomni-based agent backend
│   ├── biomni/       # Core Python package
│   │   ├── cli.py    # Interactive & non-interactive CLI
│   │   ├── config.py # Centralized configuration
│   │   └── ...
│   ├── biomni_env/   # Conda environment spec
│   ├── pyproject.toml
│   └── README.md     # Detailed setup & usage guide
└── README.md         # ← You are here
```

## Quick Start

### Prerequisites

- Python >= 3.11
- Node.js (for Claude Code CLI)
- Docker Desktop (for containerized bioimaging tools)

### Setup

```bash
# 1. Clone the repo
git clone git@github.com:tomtommyyuan/targetONCO.git
cd targetONCO

# 2. Create conda environment
conda create -n treehacks26 python=3.11 -y
conda activate treehacks26

# 3. Install Claude Code CLI
brew install node
npm install -g @anthropic-ai/claude-code
claude login

# 4. Install the backend package
cd backend
python -m pip install -e .

# 5. Set your API key
export ANTHROPIC_API_KEY="sk-ant-..."
```

### Run the Frontend

```bash
./frontend/dev.sh
```

This starts both the FastAPI backend (`:8000`) and Vite dev server (`:5173`) in one terminal. Open **http://localhost:5173**. Press `Ctrl+C` to stop both.

### Run the CLI

```bash
# Interactive session
biomni

# Single query
biomni -p "Identify top synthetic lethal partners for KRAS-mutant lung cancer"
```

See [`backend/README.md`](backend/README.md) for the full setup guide, environment variables, Docker image setup, Python API usage, and CLI options.

## Data Lake

targetONCO ships with access to a curated biomedical data lake including:

| Category | Examples |
|----------|----------|
| Gene dependencies | DepMap CRISPR (gene effect, dependency, expression) |
| Protein interactions | Affinity capture, proximity labeling, two-hybrid, co-fractionation |
| Genetics & variants | GWAS catalog, GeneBass (missense, pLoF, synonymous) |
| Gene expression | GTEx tissue-level TPM, Human Protein Atlas |
| Drug discovery | Broad Repurposing Hub, synthetic lethality data |
| Knowledge graphs | Precision medicine KG (17k diseases, 4M+ relationships) |
| Single-cell | CZI Cell Census, cell type markers |
| Ontologies | Gene Ontology (GO), Human Phenotype Ontology (HPO) |

## Tool Ecosystem

The agent can leverage 100+ bioinformatics tools across Python packages, R packages, and CLI tools — from `scanpy` and `DESeq2` to `samtools` and `plink`. See [`backend/biomni/env_desc_cm.py`](backend/biomni/env_desc_cm.py) for the full catalog.

## License

Apache 2.0 — see [LICENSE](backend/LICENSE).
