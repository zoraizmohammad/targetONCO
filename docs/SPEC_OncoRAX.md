# Technical Specification: OncoRAX Report Pipeline

## Architecture Overview

### System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Next.js Dashboard                     │
│              (Frontend - Out of Scope)                    │
└──────────────────────┬──────────────────────────────────┘
                       │
                       │ HTTP/JSON (future)
                       │
┌──────────────────────▼──────────────────────────────────┐
│              OncoRAX Report Pipeline                      │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │         medagent/pipeline.py                   │    │
│  │  (Multi-turn orchestration loop)               │    │
│  └──────┬───────────┬───────────┬────────────────┘    │
│         │           │           │                        │
│  ┌──────▼───┐ ┌─────▼────┐ ┌───▼──────────┐            │
│  │critique  │ │retrieval │ │differential  │            │
│  │.py       │ │.py       │ │.py           │            │
│  └──────────┘ └─────┬────┘ └──────────────┘            │
│                     │                                   │
│              ┌──────▼──────┐                           │
│              │ Elasticsearch│                           │
│              │ (or fixtures)│                           │
│              └─────────────┘                           │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │         medagent/report.py                     │    │
│  │  (Doctor + Patient report composer)            │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │         medagent/viz.py                        │    │
│  │  (Visualization exports)                       │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
└──────────────────────┬──────────────────────────────────┘
                       │
                       │ initialize_agent()
                       │
┌──────────────────────▼──────────────────────────────────┐
│              OncoRAX Core (bowang-lab)                   │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │         main.py                                 │    │
│  │  initialize_agent(prompt_file, tools_to_use)  │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │         OncoRAX/agent/agent.py                   │    │
│  │  Agent.workflow.stream()                        │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │         OncoRAX/tools/*                           │    │
│  │  ChestXRayClassifierTool, etc.                   │    │
│  └────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

---

## Folder Structure

```
backend/xray/OncoRAX/
├── medagent/                          # New wrapper package
│   ├── __init__.py
│   ├── pipeline.py                    # Multi-turn orchestration
│   ├── critique.py                    # Critique agent
│   ├── retrieval.py                   # Elasticsearch + fallback
│   ├── differential.py                # Bayesian ranking
│   ├── report.py                      # Report composer
│   ├── types.py                       # Structured schemas
│   └── viz.py                         # Visualization exports
│
├── medagent/fixtures/                 # Fallback data
│   └── radiology_cases.json           # 20-50 case corpus (no PHI)
│
├── scripts/                           # Runnable scripts
│   ├── run_case.py                    # End-to-end demo
│   ├── elastic_setup.py               # Create index mapping
│   └── elastic_ingest.py              # Ingest fixtures + embeddings
│
├── tests/                             # Test suite
│   ├── test_differential.py           # Differential ranking tests
│   └── test_report.py                 # Report composition tests
│
├── OncoRAX/                            # Existing OncoRAX core (unchanged)
│   ├── agent/
│   ├── tools/
│   └── ...
│
├── main.py                            # Existing entry point
└── ...
```

---

## Type Definitions

### Core Types (medagent/types.py)

```python
from dataclasses import dataclass
from typing import List, Dict, Optional, Any
from datetime import datetime

@dataclass
class StructuredFinding:
    """Individual finding with location and confidence"""
    label: str
    confidence: float  # 0.0 - 1.0
    location: Optional[str]  # e.g., "right lower lobe"

@dataclass
class OncoRAXOutput:
    """Structured output from OncoRAX inference"""
    findings_text: str
    impression_text: str
    structured_findings: List[StructuredFinding]
    raw_tool_outputs: Dict[str, Any]

@dataclass
class CritiqueNotes:
    """Output from critique agent"""
    missing_checks: List[str]  # e.g., ["heart size", "pleural effusion"]
    contradictions: List[str]
    uncertainty_notes: List[str]
    questions_to_validate: List[str]

@dataclass
class RetrievedCase:
    """Similar case from retrieval"""
    case_id: str
    similarity_score: float
    findings_text: str
    impression_text: str
    key_differences: List[str]
    why_retrieved: str

@dataclass
class DifferentialItem:
    """Ranked condition in differential"""
    condition: str
    probability: float  # Normalized, sum to ~1.0
    rationale: str  # Top contributing findings
    supporting_findings: List[str]

@dataclass
class DoctorReport:
    """Structured doctor report"""
    preamble: str
    technique: str
    comparison: str  # Retrieved cases summary
    findings: List[str]  # Bulleted with confidence
    impression: str
    differential: List[DifferentialItem]
    recommendations: str
    uncertainty_notes: List[str]

@dataclass
class PatientSummary:
    """Plain language patient summary"""
    what_we_saw: str
    what_it_may_mean: str
    what_happens_next: str
    safety_line: str

@dataclass
class TimelineStep:
    """Single step in multi-turn pipeline"""
    step_name: str  # "inference", "critique", "retrieve", "revise", "report"
    timestamp: datetime
    action_summary: str
    artifacts: Dict[str, Any]

@dataclass
class VisualizationData:
    """Visualization exports for frontend"""
    confidence_band: Dict[str, Any]
    finding_map: Dict[str, Any]
    retrieval_cards: List[Dict[str, Any]]

@dataclass
class ReportOutput:
    """Complete report output"""
    doctor_report: DoctorReport
    patient_summary: PatientSummary
    timeline: List[TimelineStep]
    viz_data: VisualizationData
    doctor_report_markdown: str
    doctor_report_json: Dict[str, Any]
```

---

## Module Specifications

### medagent/pipeline.py

**Purpose:** Multi-turn orchestration loop

**Functions:**

```python
def run_OncoRAX_inference(
    image_path: str,
    agent: Agent,
    tools_dict: Dict[str, BaseTool]
) -> OncoRAXOutput:
    """
    Run OncoRAX agent on CXR image.
    
    Args:
        image_path: Path to CXR image (png/jpg/dicom)
        agent: Initialized OncoRAX agent
        tools_dict: Dictionary of tool instances
    
    Returns:
        OncoRAXOutput with structured findings
    """
    # 1. Load image (handle DICOM if needed)
    # 2. Construct query: "Analyze this chest X-ray. Provide structured findings and impression."
    # 3. Invoke agent.workflow.stream() or .invoke()
    # 4. Parse output into OncoRAXOutput
    # 5. Extract findings_text, impression_text, structured_findings
    # 6. Return OncoRAXOutput

def run_pipeline(
    image_path: str,
    model_dir: Optional[str] = None,
    selected_tools: Optional[List[str]] = None
) -> ReportOutput:
    """
    Run complete multi-turn pipeline.
    
    Steps:
    1. Initialize OncoRAX agent
    2. run_OncoRAX_inference()
    3. critique()
    4. retrieve_similar_cases()
    5. revise()
    6. compute_differential()
    7. compose_doctor_report() + patient_summary() + timeline + viz_data
    
    Returns:
        Complete ReportOutput
    """
```

**Error Handling:**
- If agent initialization fails → return error in ReportOutput
- If inference fails → return partial output with error message
- If retrieval fails → fallback to fixtures
- If any step fails → continue with available data, log warnings

---

### medagent/critique.py

**Purpose:** Critique agent for quality checks

**Functions:**

```python
def critique(
    findings: str,
    impression: str,
    structured_findings: List[StructuredFinding]
) -> CritiqueNotes:
    """
    Critique findings and impression for missing checks, contradictions, uncertainty.
    
    Common checks:
    - Heart size (cardiomegaly)
    - Pleural effusion
    - Pneumothorax
    - Mediastinal shift
    - Costophrenic angles
    - Hilar structures
    
    Returns:
        CritiqueNotes with flags and questions
    """
    # 1. Check for missing common findings (handcrafted rules or LLM)
    # 2. Detect contradictions (e.g., "normal" vs "opacities")
    # 3. Flag uncertainty (low confidence findings)
    # 4. Generate questions to validate
    # 5. Return CritiqueNotes
```

**Implementation Options:**
- **Option A:** Handcrafted rules (fast, deterministic)
- **Option B:** LLM-based critique (more flexible, requires API call)
- **MVP:** Start with Option A, add Option B later

---

### medagent/retrieval.py

**Purpose:** Elasticsearch hybrid retrieval + fallback

**Functions:**

```python
def retrieve_similar_cases(
    findings_text: str,
    structured_findings: List[StructuredFinding],
    top_k: int = 5
) -> List[RetrievedCase]:
    """
    Retrieve similar cases from Elasticsearch or fixtures.
    
    Strategy:
    1. Check if Elastic env vars are set
    2. If yes: hybrid query (BM25 + KNN)
    3. If no: fallback to fixtures JSON
    
    Returns:
        List of RetrievedCase sorted by similarity
    """
    # Elastic path:
    # 1. Generate query embedding (Jina v2)
    # 2. BM25 query on findings_text/impression_text
    # 3. KNN query on embedding_vector
    # 4. Blend scores (weighted: 0.4 BM25 + 0.6 KNN)
    # 5. Return top_k with reasons
    
    # Fallback path:
    # 1. Load medagent/fixtures/radiology_cases.json
    # 2. Lexical overlap (simple word matching)
    # 3. Optional: cosine similarity on cached vectors
    # 4. Return top_k

def generate_embedding(text: str) -> List[float]:
    """
    Generate embedding using Jina v2.
    
    Model: jina-embeddings-v2-base-en
    Dims: 1024
    """
    # Use Jina API or local model
    # Return 1024-dim vector
```

**Elasticsearch Index Mapping:**

```json
{
  "mappings": {
    "properties": {
      "findings_text": {"type": "text"},
      "impression_text": {"type": "text"},
      "structured_findings": {"type": "nested"},
      "embedding_vector": {
        "type": "dense_vector",
        "dims": 1024,
        "index": true,
        "similarity": "cosine"
      }
    }
  }
}
```

---

### medagent/differential.py

**Purpose:** Bayesian differential ranking

**Functions:**

```python
def compute_differential(
    structured_findings: List[StructuredFinding]
) -> List[DifferentialItem]:
    """
    Compute Bayesian-style differential ranking.
    
    Formula: P(c|f) ∝ prior(c) × ∏ likelihood(f_i | c)
    
    Steps:
    1. Define condition priors (small, conservative)
    2. Define likelihoods (finding → condition mappings)
    3. Compute unnormalized scores
    4. Normalize to sum to 1.0
    5. Generate rationale (top contributing findings)
    6. Sort by probability (descending)
    
    Returns:
        List of DifferentialItem sorted by probability
    """
    # Priors (example):
    priors = {
        "Normal": 0.3,
        "Pneumonia": 0.2,
        "Atelectasis": 0.15,
        "Pleural Effusion": 0.1,
        "Pneumothorax": 0.05,
        # ... more conditions
    }
    
    # Likelihoods (example):
    # P(opacity | Pneumonia) = 0.8
    # P(opacity | Atelectasis) = 0.6
    # P(normal_lung | Normal) = 0.9
    # ...
    
    # Compute scores
    scores = {}
    for condition, prior in priors.items():
        score = prior
        for finding in structured_findings:
            likelihood = get_likelihood(finding.label, condition)
            score *= likelihood
        scores[condition] = score
    
    # Normalize
    total = sum(scores.values())
    normalized = {c: s / total for c, s in scores.items()}
    
    # Generate rationale
    # Sort and return
```

**Condition List (MVP):**
- Normal
- Pneumonia
- Atelectasis
- Pleural Effusion
- Pneumothorax
- Cardiomegaly
- Pulmonary Edema
- Mass/Nodule

**Disclaimers:**
- Add to output: "For research/demo purposes only. Not medical advice."
- Include entropy calculation (uncertainty measure)

---

### medagent/report.py

**Purpose:** Doctor + patient report composer

**Functions:**

```python
def compose_doctor_report(
    OncoRAX_output: OncoRAXOutput,
    critique_notes: CritiqueNotes,
    retrieved_cases: List[RetrievedCase],
    revised_impression: str,
    differential: List[DifferentialItem]
) -> DoctorReport:
    """
    Compose structured doctor report.
    
    Sections:
    - Preamble
    - Technique
    - Comparison (retrieved cases)
    - Findings (bulleted with confidence)
    - Impression
    - Differential (table format)
    - Recommendations
    - Uncertainty notes
    """
    # Format each section
    # Return DoctorReport

def compose_patient_summary(
    findings: str,
    impression: str,
    differential: List[DifferentialItem]
) -> PatientSummary:
    """
    Compose plain language patient summary.
    
    Rules:
    - Avoid jargon (define list in code)
    - Short sentences
    - Calm, non-alarmist tone
    - "What we saw" + "what it may mean" + "what happens next"
    - Safety line: "seek clinician advice / urgent symptoms"
    """
    # Convert medical terms to plain language
    # Generate empathetic summary
    # Return PatientSummary

def export_markdown(report: DoctorReport) -> str:
    """Export doctor report as markdown"""
    
def export_json(report: DoctorReport) -> Dict[str, Any]:
    """Export doctor report as JSON"""
```

**Jargon List (for patient summary):**
- "Opacity" → "cloudy area"
- "Effusion" → "fluid buildup"
- "Atelectasis" → "collapsed lung area"
- "Pneumothorax" → "air in chest cavity"
- etc.

---

### medagent/viz.py

**Purpose:** Visualization exports (JSON + optional SVG)

**Functions:**

```python
def generate_visualization_data(
    structured_findings: List[StructuredFinding],
    differential: List[DifferentialItem],
    retrieved_cases: List[RetrievedCase]
) -> VisualizationData:
    """
    Generate visualization data structures.
    
    Components:
    - confidence_band: {score, label, band_segments}
    - finding_map: {regions: [...], confidence_by_region}
    - retrieval_cards: [{case_id, similarity, key_differences, why_retrieved}]
    """
    # Build JSON-ready structures
    # Optional: Generate SVG strings
    # Return VisualizationData
```

**Output Format:**

```python
{
    "confidence_band": {
        "score": 0.85,
        "label": "High Confidence",
        "band_segments": [
            {"range": [0.8, 1.0], "color": "green"},
            {"range": [0.6, 0.8], "color": "yellow"},
            {"range": [0.0, 0.6], "color": "red"}
        ]
    },
    "finding_map": {
        "regions": [
            {"name": "right_lower_lobe", "confidence": 0.9},
            {"name": "left_upper_lobe", "confidence": 0.7}
        ],
        "confidence_by_region": {...}
    },
    "retrieval_cards": [
        {
            "case_id": "case_001",
            "similarity": 0.87,
            "key_differences": ["No effusion in this case"],
            "why_retrieved": "Similar opacity pattern"
        }
    ]
}
```

---

## Scripts

### scripts/run_case.py

**Purpose:** Runnable end-to-end demo

**Usage:**
```bash
python scripts/run_case.py --image demo/chest/normal1.jpg --output report.json
```

**Implementation:**
```python
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--output", default="report.json")
    parser.add_argument("--model-dir", default=None)
    args = parser.parse_args()
    
    # Run pipeline
    output = run_pipeline(
        image_path=args.image,
        model_dir=args.model_dir
    )
    
    # Export JSON
    with open(args.output, "w") as f:
        json.dump(output.doctor_report_json, f, indent=2)
    
    # Print markdown to stdout
    print(output.doctor_report_markdown)
```

---

### scripts/elastic_setup.py

**Purpose:** Create Elasticsearch index mapping

**Usage:**
```bash
python scripts/elastic_setup.py
```

**Implementation:**
```python
from elasticsearch import Elasticsearch

def create_index():
    es = Elasticsearch(
        cloud_id=os.getenv("ELASTIC_CLOUD_ID"),
        api_key=os.getenv("ELASTIC_API_KEY")
    )
    
    index_name = os.getenv("ELASTIC_INDEX_RADIOLOGY", "radiology_cases")
    
    mapping = {
        "mappings": {
            "properties": {
                "findings_text": {"type": "text"},
                "impression_text": {"type": "text"},
                "structured_findings": {"type": "nested"},
                "embedding_vector": {
                    "type": "dense_vector",
                    "dims": 1024,
                    "index": True,
                    "similarity": "cosine"
                }
            }
        }
    }
    
    es.indices.create(index=index_name, body=mapping)
```

---

### scripts/elastic_ingest.py

**Purpose:** Ingest fixtures and generate embeddings

**Usage:**
```bash
python scripts/elastic_ingest.py --fixtures medagent/fixtures/radiology_cases.json
```

**Implementation:**
```python
def ingest_fixtures(fixtures_path: str):
    # 1. Load fixtures JSON
    # 2. For each case:
    #    a. Generate embedding (Jina v2)
    #    b. Index into Elasticsearch
    # 3. Log progress
```

---

## Tests

### tests/test_differential.py

**Test Cases:**
1. Deterministic output for fixed findings
2. Probabilities sum to ~1.0
3. Expected ordering stable
4. Rationale strings are non-empty
5. Disclaimers are present

### tests/test_report.py

**Test Cases:**
1. Doctor report includes all required headings
2. Patient summary avoids jargon list
3. Differential table exists
4. Comparison section exists
5. Markdown and JSON exports are valid

---

## Environment Variables

### Required
- `OPENAI_API_KEY`: OpenAI API key

### Optional
- `OPENAI_BASE_URL`: Custom endpoint
- `OPENAI_MODEL`: Model name (default: "gpt-4o")
- `MODEL_DIR`: Model weights directory
- `ELASTIC_CLOUD_ID`: Elastic Cloud ID
- `ELASTIC_API_KEY`: Elastic API key
- `ELASTIC_INDEX_RADIOLOGY`: Index name (default: "radiology_cases")
- `JINA_API_KEY`: Jina API key
- `ENABLE_HEAVY_TOOLS`: Enable heavy tools (default: "false")

---

## Dependencies

### Core
- `OncoRAX` (existing package)
- `langchain-openai`
- `langgraph`
- `python-dotenv`

### Optional (for Elastic)
- `elasticsearch` (Elasticsearch Python client)
- `jina` (for embeddings)

### Testing
- `pytest`

---

## Error Handling

### Agent Initialization Failures
- Log error, return partial output with error message
- Don't crash entire pipeline

### Inference Failures
- Return partial OncoRAXOutput with error in findings_text
- Continue pipeline with available data

### Retrieval Failures
- Fallback to fixtures automatically
- Log warning, don't fail pipeline

### Differential Computation Failures
- Return empty differential list
- Log error, continue with report

---

## Performance Considerations

### Mac M4 (CPU-only)
- Default toolset is minimal (4 tools)
- Heavy tools disabled by default
- Model loading is lazy (only when needed)

### Caching
- Cache embeddings for fixtures (optional)
- Cache agent initialization (optional, per-session)

---

**Document Status:** ✅ Complete  
**Next Step:** Review PLAN.md for implementation sequence

