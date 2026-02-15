# Product Requirements Document: OncoRAX Report Pipeline

## Product Overview

**Product Name:** OncoRAX Report + Differential + Retrieval Subsystem  
**Version:** 1.0.0  
**Date:** 2024

### One-Liner
A production-grade OncoRAX wrapper that produces structured clinical reports with Bayesian differential ranking, multi-turn agent reasoning, and Elasticsearch-powered case retrieval.

### Vision
Extend the real bowang-lab/OncoRAX codebase into a complete report generation system that can be integrated into the Next.js dashboard. This must use REAL OncoRAX (no fake pipelines) and produce clinically structured outputs suitable for both doctor and patient consumption.

### Core Value Proposition
- **Real OncoRAX Integration:** Uses actual OncoRAX agent and tools, not mocked pipelines
- **Structured Clinical Reports:** Doctor and patient-facing summaries from same analysis
- **Bayesian Differential Ranking:** Novel scoring system for condition probabilities
- **Multi-Turn Agent Loop:** Critique → Retrieve → Revise workflow (Greylock-style)
- **Elasticsearch Retrieval:** Real hybrid search (BM25 + vector) with fallback to fixtures

---

## Target Users

### Primary Users

1. **Radiologist**
   - Needs: Structured CXR reports with differential diagnosis
   - Pain Point: Time-consuming manual report writing
   - Success Metric: Accurate findings extraction, ranked differentials

2. **Clinical Researcher**
   - Needs: Similar case retrieval for research and comparison
   - Pain Point: Fragmented case databases
   - Success Metric: Relevant case retrieval, actionable insights

### Secondary Users

- **Medical Residents:** Learning tool for understanding differential diagnosis
- **Hospital Administrators:** Audit trail of AI reasoning

---

## User Journeys

### Journey 1: Radiologist Running CXR Analysis

**Actor:** Dr. Sarah Chen, Radiologist  
**Context:** Morning rounds, urgent chest X-ray review

**Steps:**
1. Runs `scripts/run_case.py` with CXR image path
2. OncoRAX agent initializes with minimal toolset (CPU-safe)
3. Multi-turn pipeline executes:
   - Inference: OncoRAX analyzes image → structured findings
   - Critique: Flags missing checks (heart size, effusion, pneumothorax)
   - Retrieve: Elasticsearch finds 5 similar cases (or falls back to fixtures)
   - Revise: Impression updated with comparison insights
   - Differential: Bayesian ranking produces top 3 conditions with probabilities
4. Report generated:
   - Doctor report (markdown + JSON): Structured findings, impression, differential table
   - Patient summary: Plain language, non-alarming
   - Timeline: Multi-turn trace with timestamps
   - Visualizations: Confidence bands, finding maps (JSON + optional SVG)
5. Reviews report in terminal/JSON output
6. Integrates findings into clinical workflow

**Acceptance Criteria:**
- [ ] Script runs end-to-end on sample CXR (demo/chest/normal1.jpg)
- [ ] Report includes all required sections (Technique, Comparison, Findings, Impression, Differential, Recommendations)
- [ ] Differential probabilities sum to ~1.0
- [ ] Patient summary avoids jargon
- [ ] Timeline shows all pipeline steps
- [ ] JSON output is valid and structured

---

## Feature Breakdown (MVP)

### 1. OncoRAX Wrapper Layer (medagent/)

**Description:** Python package that wraps OncoRAX agent with structured I/O

**Components:**
- `pipeline.py`: Multi-turn orchestration loop
- `critique.py`: Critique agent for quality checks
- `retrieval.py`: Elasticsearch hybrid retrieval + fallback
- `differential.py`: Bayesian differential ranking
- `report.py`: Doctor + patient report composer
- `types.py`: Structured dataclasses/schemas
- `viz.py`: Visualization exports (data + optional SVG)

**Acceptance Criteria:**
- [ ] All modules import without errors
- [ ] Types are strict (no `any`)
- [ ] Functions are well-documented
- [ ] Error handling is graceful

---

### 2. Multi-Turn Agent Pipeline

**Description:** Orchestrates inference → critique → retrieve → revise → report

**Steps:**
1. `run_OncoRAX_inference(image_path)`: Initialize agent, run CXR analysis
2. `critique(findings, impression)`: Flag missing checks, contradictions
3. `retrieve_similar_cases(findings_text)`: Elasticsearch or fixtures fallback
4. `revise(impression, critique_notes, retrieved_cases)`: Update impression with insights
5. `compute_differential(structured_findings)`: Bayesian ranking
6. `compose_doctor_report + patient_summary + timeline + viz_data`: Final output

**Acceptance Criteria:**
- [ ] Pipeline runs end-to-end without errors
- [ ] Each step produces structured output
- [ ] Timeline captures all steps with timestamps
- [ ] Errors in one step don't crash entire pipeline

---

### 3. Bayesian Differential Ranking

**Description:** Novel scoring system: P(c|f) ∝ prior(c) × ∏ likelihood(f_i | c)

**Components:**
- Handcrafted priors (small, conservative)
- Handcrafted likelihoods (finding → condition mappings)
- Normalization to sum to 1.0
- Rationale strings (top contributing findings)
- Entropy calculation
- Disclaimers ("For research/demo purposes only")

**Acceptance Criteria:**
- [ ] Probabilities sum to ~1.0 (within 0.01 tolerance)
- [ ] Output is deterministic for fixed findings
- [ ] Rationale strings are informative
- [ ] Disclaimers are present

---

### 4. Report Composition

**Description:** Generates doctor report (markdown + JSON) and patient summary

**Doctor Report Sections:**
- Preamble: "Generated by OncoRAX Agent + retrieval comparison + calibrated uncertainty. Not medical advice."
- Technique
- Comparison (retrieved similar cases)
- Findings (bulleted with confidence)
- Impression (top 1–3)
- Differential (ranked conditions + normalized probabilities + rationale)
- Recommendations (generic, cautious)
- Uncertainty notes

**Patient Summary:**
- Plain language
- Minimal jargon
- Calm, non-alarming tone
- "What we saw" + "what it may mean" + "what happens next"
- Safety line: "seek clinician advice / urgent symptoms"

**Acceptance Criteria:**
- [ ] Doctor report includes all sections
- [ ] Patient summary avoids jargon list
- [ ] Differential displayed as table (condition, probability, supporting findings)
- [ ] Comparison section cites retrieved cases (similarity score, why retrieved, key differences)
- [ ] Both markdown and JSON outputs are valid

---

### 5. Visualization Exports

**Description:** JSON-ready structures + optional SVG for frontend

**Components:**
- `confidence_band`: {score, label, band_segments}
- `finding_map`: {regions: [...], confidence_by_region}
- `retrieval_cards`: [{case_id, similarity, key_differences, why_retrieved}]

**Acceptance Criteria:**
- [ ] All visualization data structures are JSON-serializable
- [ ] Optional SVG generation works (if implemented)
- [ ] Data is frontend-ready (no Python-specific types)

---

### 6. Elasticsearch Integration

**Description:** Real hybrid retrieval (BM25 + vector) behind env vars

**Components:**
- `scripts/elastic_setup.py`: Create index mapping
- `scripts/elastic_ingest.py`: Ingest fixtures + generate embeddings
- `medagent/retrieval.py`: Hybrid query function

**Index Mapping:**
- `findings_text`, `impression_text` as text (BM25)
- `structured_findings` as nested
- `embedding_vector` as dense_vector (dims=1024, cosine)

**Query Strategy:**
- BM25 match on findings_text/impression_text
- KNN on embedding_vector
- Blend scores (weighted combination)
- Return top_k with reasons

**Fallback:**
- If Elastic env vars missing → load `medagent/fixtures/radiology_cases.json`
- Perform lexical overlap + simple cosine on cached vectors

**Acceptance Criteria:**
- [ ] Setup script creates index successfully
- [ ] Ingest script generates embeddings and indexes docs
- [ ] Retrieval returns top_k cases with similarity scores
- [ ] Fallback works when Elastic is unavailable
- [ ] Hybrid scoring produces reasonable results

---

## Technical Constraints

### Hardware: Mac M4 (Apple Silicon)

- **CPU-only:** No CUDA support
- **Default toolset:** Minimal and reliable on CPU
- **Heavy tools:** Disabled by default (LLaVA-Med, grounding, segmentation, VQA)
- **Env var:** `ENABLE_HEAVY_TOOLS=false` by default

### Default Selected Tools (Mac M4 Safe)

```python
default_selected_tools = [
    "ImageVisualizerTool",
    "ChestXRayClassifierTool",
    "ChestXRayReportGeneratorTool",
    "DicomProcessorTool"
]
```

### Model Directory

- Configurable via `MODEL_DIR` env var
- Safe default: `~/OncoRAX-models` or `/model-weights`
- Must handle missing models gracefully

---

## Environment Variables

### Required (for real OncoRAX backbone LLM)

- `OPENAI_API_KEY`: OpenAI API key

### Optional Provider Overrides

- `OPENAI_BASE_URL`: Custom OpenAI-compatible endpoint
- `OPENAI_MODEL`: Model name (default: "gpt-4o")

### Model Weights

- `MODEL_DIR`: Absolute path to model weights directory

### Elastic (for real retrieval)

- `ELASTIC_CLOUD_ID`: Elastic Cloud deployment ID
- `ELASTIC_API_KEY`: Elastic API key
- `ELASTIC_INDEX_RADIOLOGY`: Index name (default: "radiology_cases")

### Embeddings (Jina v2)

- `JINA_API_KEY`: Jina API key for embeddings

**Security Rules:**
- Never hardcode API keys into code or docs
- Read secrets only from environment variables
- Ensure `.env` is in `.gitignore` and never committed
- Never log full key values to stdout

---

## Output Files

### Required

- `docs/PRD.md` (this file)
- `docs/SPEC.md`: Technical specification
- `docs/PLAN.md`: Implementation plan with milestones

### Optional

- `docs/DECISIONS.md`: Tradeoffs + open questions

---

## Definition of Done

The MVP is complete when:

1. ✅ All three documentation files exist (PRD, SPEC, PLAN)
2. ✅ `medagent/` wrapper package created with all modules
3. ✅ `scripts/run_case.py` runs end-to-end on sample CXR
4. ✅ Report includes all required sections (doctor + patient)
5. ✅ Differential ranking produces normalized probabilities
6. ✅ Timeline captures multi-turn pipeline steps
7. ✅ Visualization exports are JSON-ready
8. ✅ Elasticsearch integration works (or falls back gracefully)
9. ✅ Tests pass (`test_differential.py`, `test_report.py`)
10. ✅ All commits made per milestone plan
11. ✅ `docs/SPEC.md` updated with usage instructions

---

## Out of Scope (MVP)

- Real-time WebSocket streaming
- Database persistence
- User authentication
- Multi-image batch processing
- DICOM metadata extraction (beyond basic processing)
- Real image rendering (only JSON data structures)
- Mobile/CLI interface (Python scripts only)

---

**Document Status:** ✅ Complete  
**Next Step:** Review SPEC.md for technical architecture

