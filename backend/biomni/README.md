# OncoPathology: Extended Biomni Implementation for Spatial Proteomics & Oncology

## Overview

This repository extends the [Biomni](https://github.com/snap-stanford/biomni) biomedical AI agent framework with specialized tools and capabilities for **spatial proteomics analysis** and **oncology research**. The implementation, now called **"OncoPathology"**, transforms Biomni from a general-purpose biomedical agent into a production-ready system optimized for:

- **Spatial proteomics pipelines** (multiplexed imaging, cell segmentation, quantification)
- **Oncology target discovery** (gene dependencies, synthetic lethality, biomarker identification)
- **Clinical pathology workflows** (tissue analysis, cell phenotyping, spatial analysis)
- **Vector-based similarity search** (finding similar tissues/cells across patient cohorts)

This document details all extensions beyond the base Biomni implementation. For the original Biomni documentation, see [`READMEoriginal.md`](./READMEoriginal.md).

---

## Table of Contents

1. [Base Biomni Foundation](#base-biomni-foundation)
2. [Novel Extensions & Features](#novel-extensions--features)
3. [OncoPathology Pipeline](#oncopathology-pipeline)
4. [Vector Search System](#vector-search-system)
5. [Extended Tool Ecosystem](#extended-tool-ecosystem)
6. [Agent Architecture Improvements](#agent-architecture-improvements)
7. [Skills & Knowledge Library](#skills--knowledge-library)
8. [Integration with OncoRAX](#integration-with-oncorax)
9. [Usage Examples](#usage-examples)

---

## Base Biomni Foundation

This implementation builds upon Biomni's core architecture:

- **Agent Framework**: Multi-turn reasoning with LLM-driven code execution
- **Data Lake**: Access to 100+ biomedical databases (DepMap, GTEx, GWAS, etc.)
- **Tool Registry**: Automatic tool discovery and description generation
- **Environment Description**: Comprehensive catalog of available Python/R/CLI tools
- **Configuration System**: Centralized settings via `default_config`

**Reference**: See [`READMEoriginal.md`](./READMEoriginal.md) for complete base Biomni documentation.

---

## Novel Extensions & Features

### 1. **OncoPathology Spatial Proteomics Pipeline**

A complete, production-ready pipeline for analyzing multiplexed tissue imaging data:

#### Pipeline Components

1. **Probability Map Generation** (`segmentation_unmicst.py`)
   - Wrapper for UnMicst deep learning models
   - Generates nuclei foreground and contour probability maps
   - Supports multiple model variants (solo, duo, legacy)
   - Containerized execution (Docker/Singularity)

2. **Cell Segmentation** (`segmentation_s3segmenter.py`)
   - Watershed-based segmentation using probability maps
   - Supports nuclei-only and whole-cell segmentation
   - Configurable cytoplasm expansion methods
   - TMA (tissue microarray) support

3. **Single-Cell Quantification** (`quantification.py`)
   - Extracts marker intensities per cell using mcquant
   - Outputs histoCAT-compatible CSV files
   - Spatial features (centroids, area, morphology)
   - Multi-marker intensity measurements

#### Key Features

- **Containerized Execution**: All tools run in Docker/Singularity for reproducibility
- **Long-Running Task Handling**: Proper timeout management for multi-GB images (2-15+ minutes)
- **Pipeline Orchestration**: Complete workflow from raw images to quantified cells
- **Format Flexibility**: Supports OME-TIFF, TIF, and various marker file formats

**Documentation**: See [`skills/pipeline/full_OncoPathology_pipeline.md`](./skills/pipeline/full_OncoPathology_pipeline.md)

### 2. **Vector Search System**

A production-ready Elasticsearch-based similarity search for tissues and cells:

#### Architecture

- **Two-Level Embeddings**:
  - **Tissue-level**: 70-dimensional embeddings (aggregated marker profiles)
  - **Cell-level**: 10-dimensional embeddings (individual cell marker signatures)

- **Elasticsearch Integration**:
  - Dense vector indices with cosine similarity
  - Clinical metadata indexing (diagnosis, stage, MMR status, PFS, treatment)
  - Spatial and morphological features for cells
  - Filtered search capabilities

#### Capabilities

- **Tissue Similarity Search**: Find patients with similar overall marker profiles
- **Cell Similarity Search**: Find individual cells matching specific phenotypes
- **Clinical Filtering**: Narrow results by stage, MMR status, treatment, etc.
- **End-to-End CSV Processing**: Direct search from quantification CSVs

**Implementation**: [`../vector_search/elastic.py`](../vector_search/elastic.py)  
**Documentation**: [`skills/search/vector_search.md`](./skills/search/vector_search.md)

### 3. **Extended Tool Ecosystem**

#### Spatial Analysis Tools

- **Spatial-PHLEX** (`spatial_phlex.py`): Advanced spatial analysis pipeline
  - DBSCAN-based spatial clustering
  - Graph-based barrier scoring (GPU-accelerated)
  - Nearest neighbor analysis
  - Community detection for tissue microenvironments

- **Deep-IMCYTO** (`deep_imcyto.py`): Nextflow-based segmentation pipeline
  - CellProfiler integration
  - Nuclear dilation and post-processing
  - Multi-channel compensation
  - Quality control modules

- **TYPEx** (`typex.py`): Cell type classification pipeline
  - Machine learning-based phenotyping
  - Multi-marker classification
  - Quality control workflows

#### Imaging & Pathology Tools

- **Pathology Analysis** (`pathology.py`): Specialized pathology functions
  - Aortic diameter and geometry analysis
  - ATP luminescence assay processing
  - Thrombus histology analysis
  - Intracellular calcium imaging (Rhod-2)
  - Corneal nerve fiber quantification
  - Bone micro-CT morphometry

- **Bioimaging** (`bioimaging.py`): Medical image processing
  - nnUNet segmentation (BRATS, brain tumors)
  - Image registration (rigid, affine, deformable)
  - SimpleITK integration
  - Multi-modality support (MRI, CT, etc.)

- **PhenoImager Converter** (`phenoimager2mc.py`): Format conversion
  - Converts PhenoImager data to OncoPathology format
  - Marker normalization
  - Cycle-based processing

#### Visualization Tools

- **3D Volume Rendering** (`volume_render.py`): Interactive 3D visualization
- **Cell Visualization** (`visualization.py`): Plotting and visualization utilities

### 4. **Agent Architecture Improvements**

#### Claude SDK Agent (`agent/claude_sdk_agent.py`)

A new agent implementation using the official Claude Agent SDK:

**Features**:
- **Official SDK Integration**: Uses `claude-agent-sdk` with Claude Code CLI
- **Multi-Turn Sessions**: Automatic session management via `session_id`
- **Streaming Support**: Async streaming for real-time responses
- **Permission Modes**: Configurable approval strategies
  - `default`: Requires approval for each action
  - `acceptEdits`: Auto-approves file edits
  - `bypassPermissions`: Fully autonomous (use with caution)

**Advantages over Base A1 Agent**:
- Better integration with Claude's native capabilities
- Improved code execution environment
- More reliable session persistence
- Enhanced error handling

#### Enhanced A1 Agent (`agent/a1.py`)

Extended the base A1 agent with:
- OncoPathology pipeline awareness
- Vector search integration
- Improved tool discovery
- Better error messages for long-running tasks

### 5. **Skills & Knowledge Library**

Extended Biomni's skill system with domain-specific knowledge:

#### Pipeline Skills

- **Full OncoPathology Pipeline** (`skills/pipeline/full_OncoPathology_pipeline.md`)
  - Complete workflow documentation
  - Parameter reference tables
  - Troubleshooting guides
  - Common mistakes and solutions

#### Analysis Skills

- **Cell Segmentation** (`skills/segmentation/`)
  - Basic and advanced segmentation workflows
  - Best practices for different tissue types

- **Cell Quantification** (`skills/quantification/`)
  - Marker intensity extraction
  - Normalization strategies
  - Quality control

- **Clustering** (`skills/clustering/`)
  - Cell clustering workflows
  - Phenotype identification

- **Imaging** (`skills/imaging/`)
  - Illumination correction
  - Image stitching
  - Preprocessing workflows

- **Vector Search** (`skills/search/vector_search.md`)
  - Elasticsearch setup and usage
  - Embedding generation
  - Search strategies

- **Visualization** (`skills/visualization/3d_cell_visualization.md`)
  - 3D rendering workflows
  - Interactive visualization

### 6. **Configuration & Environment**

#### Enhanced Configuration (`config.py`)

Extended the base configuration with:
- OncoPathology-specific defaults
- Vector search settings
- Container runtime preferences
- Timeout management for long-running tasks

#### Environment Descriptions

- **Academic Mode** (`env_desc.py`): All datasets (including non-commercial)
- **Commercial Mode** (`env_desc_cm.py`): Commercial-licensed datasets only

Both include comprehensive tool catalogs (100+ tools).

---

## OncoPathology Pipeline

### Complete Workflow

```
Raw OME-TIFF Image
    ↓
[1] Generate Probability Maps (UnMicst)
    → NucleiPM_*.tif, ContoursPM_*.tif
    ↓
[2] Cell Segmentation (S3segmenter)
    → cell.ome.tif, nuclei.ome.tif
    ↓
[3] Single-Cell Quantification (mcquant)
    → {image_name}_cell.csv
    ↓
[4] Optional: Vector Search
    → Similar tissues/cells from database
    ↓
[5] Optional: Spatial Analysis (Spatial-PHLEX)
    → Clustering, barrier scores, interactions
```

### Key Design Decisions

1. **No Automatic Dearraying**: TMA dearraying only when explicitly requested
2. **Whole-Cell Segmentation**: Default to whole-cell masks (captures membrane markers)
3. **Containerized Execution**: All tools run in containers for reproducibility
4. **Long-Running Task Awareness**: Proper timeout and polling for multi-GB images

### Integration with Agent

The pipeline is exposed to the agent through:
- **Tool Functions**: Direct Python API
- **Skills**: Natural language documentation
- **Auto-Discovery**: Agent automatically finds and uses tools

**Example Agent Usage**:
```python
agent.go("Run the full OncoPathology pipeline on image.ome.tif")
# Agent automatically:
# 1. Generates probability maps
# 2. Segments cells
# 3. Quantifies markers
# 4. Saves results
```

---

## Vector Search System

### Architecture

```
Quantification CSV
    ↓
Preprocessing (preprocess.py)
    → Tissue embedding (70-d)
    → Cell embeddings (10-d)
    ↓
Elasticsearch Indices
    → biomni-tissue-embeddings
    → biomni-cell-embeddings
    ↓
kNN Search (cosine similarity)
    → Similar tissues/cells with clinical metadata
```

### Embedding Strategy

- **Tissue Embeddings**: Aggregated marker statistics (mean, std, quartiles) → 70 dimensions
- **Cell Embeddings**: Normalized marker intensities → 10 dimensions
- **Normalization**: Per-marker z-score normalization across dataset

### Clinical Metadata

Each document includes:
- Patient ID
- Diagnosis (histological subtype)
- Stage (AJCC staging)
- TNM classification
- MMR status (pMMR/dMMR)
- PFS (progression-free survival in days)
- Recurrence status
- Treatment information
- Location (primary tumor site)

### Usage

```python
from vector_search.elastic import VectorSearchClient

vs = VectorSearchClient()

# Find similar tissues
hits = vs.search_tissue_from_csv("sample_cell.csv", patient_id="query", k=5)

# Find similar cells
hits = vs.search_cell_from_csv("sample_cell.csv", cell_index=0, k=10)

# Filtered search
hits = vs.search_similar_tissue(
    query_vector=vec,
    k=5,
    filters={"term": {"clinical.stage": "IIIB"}}
)
```

---

## Extended Tool Ecosystem

### Tool Categories

#### 1. **Segmentation Tools**
- `segmentation_unmicst.py`: Probability map generation
- `segmentation_s3segmenter.py`: Watershed segmentation
- `deep_imcyto.py`: Nextflow segmentation pipeline
- `unetcoreograph.py`: TMA dearraying

#### 2. **Quantification Tools**
- `quantification.py`: Single-cell marker extraction
- `typex.py`: Cell type classification

#### 3. **Spatial Analysis Tools**
- `spatial_phlex.py`: Advanced spatial analysis
- `clustering.py`: Cell clustering algorithms

#### 4. **Imaging Tools**
- `bioimaging.py`: Medical image processing
- `imaging.py`: General imaging utilities
- `background_subtraction.py`: Background correction
- `basic_illumination.py`: Illumination correction

#### 5. **Pathology Tools**
- `pathology.py`: Specialized pathology analysis
- `phenoimager2mc.py`: Format conversion

#### 6. **Visualization Tools**
- `visualization.py`: Plotting utilities
- `volume_render.py`: 3D rendering

#### 7. **Database Tools**
- `database.py`: Database query utilities
- `genetics.py`: Genetic data access
- `genomics.py`: Genomic analysis
- `molecular_biology.py`: Molecular biology tools

### Tool Registry

All tools are automatically registered via `tool_registry.py`:
- Automatic function discovery
- Description generation
- Parameter documentation
- Type hints for validation

---

## Agent Architecture Improvements

### Claude SDK Agent

**Location**: `agent/claude_sdk_agent.py`

**Key Features**:
1. **Official SDK Integration**: Uses Anthropic's official Claude Agent SDK
2. **Session Management**: Automatic multi-turn conversation handling
3. **Streaming Support**: Real-time response streaming
4. **Permission Control**: Configurable approval workflows
5. **Skill Injection**: Automatic skill loading for OncoPathology pipeline

**Usage**:
```python
from biomni.agent import ClaudeSDKAgent

agent = ClaudeSDKAgent(
    path='./data',
    model='claude-sonnet-4-5',
    permission_mode='acceptEdits'
)

# Single query
result = agent.go("Analyze this tissue image")

# Multi-turn (automatic session management)
result = agent.go("What about the CD8+ cells?")

# Streaming
async for msg in agent.go_stream("Process this image"):
    print(msg)
```

### Enhanced A1 Agent

**Location**: `agent/a1.py`

**Extensions**:
- OncoPathology pipeline awareness
- Vector search integration
- Improved error handling for long-running tasks
- Better container runtime detection

---

## Integration with OncoRAX

The repository includes integration with **OncoRAX** (Oncology Radiology Agent), a specialized system for radiology report analysis:

**Location**: `../xray/OncoRAX/`

**Integration Points**:
- Shared agent infrastructure
- Common configuration system
- Unified frontend (React + FastAPI)
- Cross-modal analysis capabilities

**Features**:
- Multi-turn agentic pipeline for radiology reports
- Quality critique and validation
- Bayesian differential diagnosis
- Case retrieval and comparison
- Structured report generation

---

## Usage Examples

### Example 1: Complete OncoPathology Pipeline

```python
from biomni.agent import ClaudeSDKAgent

agent = ClaudeSDKAgent(path='./data')

# Run full pipeline
agent.go("""
Run the complete OncoPathology pipeline on image.ome.tif:
1. Generate probability maps using channel 0 (DAPI)
2. Segment cells with whole-cell segmentation using channel 2 (CD45) for cytoplasm
3. Quantify all markers and save to quantification/
""")
```

### Example 2: Vector Search

```python
from biomni.agent import ClaudeSDKAgent

agent = ClaudeSDKAgent(path='./data')

# Find similar tissues
agent.go("""
Find the 5 most similar tissue profiles to sample_cell.csv.
Include only stage III+ patients with dMMR status.
""")
```

### Example 3: Spatial Analysis

```python
from biomni.agent import ClaudeSDKAgent

agent = ClaudeSDKAgent(path='./data')

# Run spatial analysis
agent.go("""
Analyze spatial interactions in quantified_cells.csv:
- Cluster CD8+ T cells and epithelial cells
- Calculate barrier scores for myofibroblasts
- Generate visualization plots
""")
```

### Example 4: Direct Tool Usage

```python
from biomni.tool.segmentation_unmicst import generate_probability_maps
from biomni.tool.segmentation_s3segmenter import segment_cells
from biomni.tool.quantification import quantify_cells

# Step 1: Probability maps
pm_result = generate_probability_maps(
    input_image='image.ome.tif',
    output_dir='./pipeline_output/',
    channel=0,
    model='unmicst-solo'
)

# Step 2: Segmentation
seg_result = segment_cells(
    input_image='image.ome.tif',
    probability_maps_dir='./pipeline_output/',
    output_dir='./pipeline_output/segmentation/',
    segment_cytoplasm=True,
    cytoplasm_channels=[2],
    cyto_method='distanceTransform',
    cyto_dilation=5
)

# Step 3: Quantification
quant_result = quantify_cells(
    image_path='image.ome.tif',
    mask_paths=['./pipeline_output/segmentation/image/cell.ome.tif'],
    channel_names='markers.csv',
    output_dir='./pipeline_output/'
)
```

---

## Technical Implementation Details

### Container Runtime Support

All containerized tools support multiple runtimes:
- **Docker**: Primary runtime for local development
- **Singularity/Apptainer**: For HPC environments
- **Auto-detection**: Automatically selects available runtime

### Long-Running Task Management

- **Timeout Configuration**: Configurable per-tool timeouts
- **Polling Strategy**: 60-second intervals for background tasks
- **Error Handling**: Comprehensive error messages and recovery
- **Progress Tracking**: Research logs for each step

### Data Format Support

- **Images**: OME-TIFF, TIF, TIFF, H5, HDF5
- **Quantification**: CSV (histoCAT-compatible)
- **Markers**: CSV files with marker names
- **Metadata**: JSON, CSV for clinical data

### Performance Optimizations

- **GPU Support**: Where available (UnMicst, Spatial-PHLEX)
- **Parallel Processing**: Multi-threaded where applicable
- **Caching**: Intermediate results cached for pipeline restarts
- **Memory Management**: Efficient handling of large images

---

## Comparison with Base Biomni

| Feature | Base Biomni | OncoPathology Extension |
|---------|-------------|------------------------|
| **Focus** | General biomedical research | Spatial proteomics & oncology |
| **Pipeline** | Generic tool execution | Complete OncoPathology workflow |
| **Vector Search** | Not included | Elasticsearch-based similarity search |
| **Spatial Analysis** | Basic | Advanced (Spatial-PHLEX, clustering) |
| **Pathology Tools** | Limited | Comprehensive pathology analysis |
| **Container Support** | Basic | Full Docker/Singularity integration |
| **Long-Running Tasks** | Basic timeout | Sophisticated polling & management |
| **Skills Library** | General | Domain-specific (OncoPathology, vector search) |
| **Agent Types** | A1 only | A1 + Claude SDK Agent |

---

## Future Directions

### Planned Enhancements

1. **Real-Time Processing**: Stream processing for live imaging data
2. **Multi-Modal Integration**: Combine imaging with genomics/transcriptomics
3. **Clinical Integration**: EMR integration for automated reporting
4. **Federated Learning**: Privacy-preserving model training across institutions
5. **Advanced Visualization**: Interactive 3D tissue exploration
6. **Automated QC**: Quality control pipelines with automatic flagging

### Contributing

Contributions are welcome! Areas of particular interest:
- New spatial analysis algorithms
- Additional pathology tools
- Performance optimizations
- Documentation improvements
- Test coverage expansion

---

## Citation

If you use this extended Biomni implementation, please cite:

1. **Base Biomni**:
```bibtex
@article{huang2025biomni,
  title={Biomni: A General-Purpose Biomedical AI Agent},
  author={Huang, Kexin and Zhang, Serena and Wang, Hanchen and others},
  journal={bioRxiv},
  year={2025}
}
```

2. **OncoPathology Extensions** (this implementation):
```bibtex
@software{oncopathology2025,
  title={OncoPathology: Extended Biomni for Spatial Proteomics},
  author={targetONCO Contributors},
  year={2025},
  url={https://github.com/tomtommyyuan/targetONCO}
}
```

---

## License

This implementation extends Biomni (Apache 2.0) with additional tools and capabilities. Individual tools may have their own licenses:
- **UnMicst**: MIT
- **S3segmenter**: MIT
- **mcquant**: MIT
- **Spatial-PHLEX**: Apache 2.0
- **Deep-IMCYTO**: MIT

See individual tool directories for specific license information.

---

## Acknowledgments

- **Biomni Team**: For the excellent base framework
- **Tool Developers**: UnMicst, S3segmenter, mcquant, Spatial-PHLEX, Deep-IMCYTO teams
- **Community Contributors**: All those who have improved and extended this implementation

---

## Contact & Support

- **Issues**: GitHub Issues for bug reports and feature requests
- **Documentation**: See individual tool READMEs and skill files
- **Original Biomni**: [https://github.com/snap-stanford/biomni](https://github.com/snap-stanford/biomni)

---

**Last Updated**: 2025-01-XX  
**Version**: 1.0.0 (OncoPathology Extension)

