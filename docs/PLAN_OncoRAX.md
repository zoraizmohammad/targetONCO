# Implementation Plan: OncoRAX Report Pipeline

## Build Order & Milestones

This document defines the exact sequence for implementing the OncoRAX Report Pipeline. **Follow this order strictly.** Each milestone must meet its Definition of Done before proceeding.

---

## Milestone 1: Documentation

### Step 1.1: Create Documentation Files

**Tasks:**
1. Create `docs/PRD_OncoRAX.md` (Product Requirements)
2. Create `docs/SPEC_OncoRAX.md` (Technical Specification)
3. Create `docs/PLAN_OncoRAX.md` (this file)

**Files Created:**
- `docs/PRD_OncoRAX.md`
- `docs/SPEC_OncoRAX.md`
- `docs/PLAN_OncoRAX.md`

**Definition of Done:**
- [ ] All three documentation files exist
- [ ] PRD defines user journeys and acceptance criteria
- [ ] SPEC defines technical architecture and module specs
- [ ] PLAN defines build order and milestones

**Commit Message:**
```
docs: add PRD/SPEC/PLAN for OncoRAX report pipeline
```

**Estimated Time:** 1 hour

---

## Milestone 2: Wrapper Skeleton + Types + Run Script

### Step 2.1: Create medagent Package Structure

**Tasks:**
1. Create `backend/xray/OncoRAX/medagent/` directory
2. Create `medagent/__init__.py`
3. Create `medagent/types.py` with all dataclasses
4. Create placeholder modules:
   - `medagent/pipeline.py`
   - `medagent/critique.py`
   - `medagent/retrieval.py`
   - `medagent/differential.py`
   - `medagent/report.py`
   - `medagent/viz.py`

**Files Created:**
- `medagent/__init__.py`
- `medagent/types.py`
- `medagent/pipeline.py` (skeleton)
- `medagent/critique.py` (skeleton)
- `medagent/retrieval.py` (skeleton)
- `medagent/differential.py` (skeleton)
- `medagent/report.py` (skeleton)
- `medagent/viz.py` (skeleton)

**Definition of Done:**
- [ ] All modules import without errors
- [ ] Types are defined per SPEC.md
- [ ] No `any` types
- [ ] TypeScript-style strict typing

**Estimated Time:** 30 minutes

---

### Step 2.2: Create Fixtures Data

**Tasks:**
1. Create `medagent/fixtures/` directory
2. Create `medagent/fixtures/radiology_cases.json`
3. Populate with 20-50 realistic cases (no PHI)
4. Include: findings_text, impression_text, structured_findings

**Files Created:**
- `medagent/fixtures/radiology_cases.json`

**Definition of Done:**
- [ ] JSON is valid
- [ ] Cases are clinically believable
- [ ] No PHI (patient identifiers)
- [ ] At least 20 cases

**Estimated Time:** 30 minutes

---

### Step 2.3: Create run_case.py Script

**Tasks:**
1. Create `scripts/run_case.py`
2. Implement argument parsing (--image, --output, --model-dir)
3. Implement basic pipeline skeleton:
   - Initialize OncoRAX agent
   - Run inference (placeholder)
   - Generate report (placeholder)
   - Export JSON

**Files Created:**
- `scripts/run_case.py`

**Definition of Done:**
- [ ] Script runs without errors (even with placeholders)
- [ ] Argument parsing works
- [ ] Can initialize OncoRAX agent (with env vars)
- [ ] Exports JSON (even if empty)

**Estimated Time:** 45 minutes

**Commit Message:**
```
feat: add medagent wrapper skeleton and runnable case script
```

---

## Milestone 3: Differential Ranker + Tests

### Step 3.1: Implement Bayesian Differential Ranking

**Tasks:**
1. Implement `medagent/differential.py`:
   - Define condition priors (small, conservative)
   - Define likelihoods (finding → condition mappings)
   - Implement scoring: P(c|f) ∝ prior(c) × ∏ likelihood(f_i | c)
   - Normalize to sum to 1.0
   - Generate rationale strings
   - Add disclaimers

**Files Modified:**
- `medagent/differential.py`

**Definition of Done:**
- [ ] Probabilities sum to ~1.0 (within 0.01 tolerance)
- [ ] Output is deterministic for fixed findings
- [ ] Rationale strings are informative
- [ ] Disclaimers are present
- [ ] At least 8 conditions supported

**Estimated Time:** 2 hours

---

### Step 3.2: Create Differential Tests

**Tasks:**
1. Create `tests/test_differential.py`
2. Test cases:
   - Deterministic output for fixed findings
   - Probabilities sum to ~1.0
   - Expected ordering stable
   - Rationale strings are non-empty
   - Disclaimers are present

**Files Created:**
- `tests/test_differential.py`

**Definition of Done:**
- [ ] All tests pass
- [ ] Tests are deterministic
- [ ] Edge cases handled (empty findings, etc.)

**Estimated Time:** 1 hour

**Commit Message:**
```
feat: add Bayesian differential ranking with tests
```

---

## Milestone 4: Report Composer + Tests + Viz Exports

### Step 4.1: Implement Report Composer

**Tasks:**
1. Implement `medagent/report.py`:
   - `compose_doctor_report()`: All sections (Preamble, Technique, Comparison, Findings, Impression, Differential, Recommendations, Uncertainty)
   - `compose_patient_summary()`: Plain language, jargon-free
   - `export_markdown()`: Markdown formatting
   - `export_json()`: JSON serialization

**Files Modified:**
- `medagent/report.py`

**Definition of Done:**
- [ ] Doctor report includes all required sections
- [ ] Patient summary avoids jargon list
- [ ] Differential displayed as table (condition, probability, supporting findings)
- [ ] Comparison section cites retrieved cases
- [ ] Markdown and JSON exports are valid

**Estimated Time:** 2 hours

---

### Step 4.2: Implement Visualization Exports

**Tasks:**
1. Implement `medagent/viz.py`:
   - `generate_visualization_data()`: confidence_band, finding_map, retrieval_cards
   - JSON-ready structures
   - Optional SVG generation (if time permits)

**Files Modified:**
- `medagent/viz.py`

**Definition of Done:**
- [ ] All visualization data structures are JSON-serializable
- [ ] Data is frontend-ready (no Python-specific types)
- [ ] confidence_band, finding_map, retrieval_cards all present

**Estimated Time:** 1 hour

---

### Step 4.3: Create Report Tests

**Tasks:**
1. Create `tests/test_report.py`
2. Test cases:
   - Doctor report includes all required headings
   - Patient summary avoids jargon list
   - Differential table exists
   - Comparison section exists
   - Markdown and JSON exports are valid

**Files Created:**
- `tests/test_report.py`

**Definition of Done:**
- [ ] All tests pass
- [ ] Edge cases handled (empty data, etc.)

**Estimated Time:** 1 hour

**Commit Message:**
```
feat: add clinical report composer + visualization exports with tests
```

---

## Milestone 5: Multi-Turn Pipeline

### Step 5.1: Implement OncoRAX Inference Wrapper

**Tasks:**
1. Implement `run_OncoRAX_inference()` in `medagent/pipeline.py`:
   - Load image (handle DICOM if needed)
   - Initialize OncoRAX agent with selected tools
   - Construct query for structured CXR read
   - Invoke agent.workflow.stream() or .invoke()
   - Parse output into OncoRAXOutput
   - Extract findings_text, impression_text, structured_findings

**Files Modified:**
- `medagent/pipeline.py`

**Definition of Done:**
- [ ] Can run inference on sample CXR (demo/chest/normal1.jpg)
- [ ] Output is parsed into OncoRAXOutput
- [ ] Structured findings are extracted
- [ ] Handles errors gracefully

**Estimated Time:** 2 hours

---

### Step 5.2: Implement Critique Module

**Tasks:**
1. Implement `medagent/critique.py`:
   - `critique()`: Check for missing common checks, contradictions, uncertainty
   - Handcrafted rules (MVP) or LLM-based (optional)
   - Return CritiqueNotes

**Files Modified:**
- `medagent/critique.py`

**Definition of Done:**
- [ ] Flags missing checks (heart size, effusion, pneumothorax, etc.)
- [ ] Detects contradictions
- [ ] Flags uncertainty
- [ ] Returns CritiqueNotes

**Estimated Time:** 1.5 hours

---

### Step 5.3: Implement Retrieval Module (Fallback Only)

**Tasks:**
1. Implement `medagent/retrieval.py` (fallback path first):
   - `retrieve_similar_cases()`: Load fixtures JSON
   - Lexical overlap (simple word matching)
   - Optional: cosine similarity on cached vectors
   - Return top_k RetrievedCase

**Files Modified:**
- `medagent/retrieval.py`

**Definition of Done:**
- [ ] Loads fixtures JSON
- [ ] Performs lexical overlap matching
- [ ] Returns top_k cases with similarity scores
- [ ] Handles missing fixtures gracefully

**Estimated Time:** 1 hour

---

### Step 5.4: Implement Revise Module

**Tasks:**
1. Implement `revise()` function in `medagent/pipeline.py`:
   - Update impression with critique notes
   - Add comparison insights from retrieved cases
   - Ensure cautious medical language ("suggestive of", "consider", "correlate clinically")

**Files Modified:**
- `medagent/pipeline.py`

**Definition of Done:**
- [ ] Impression updated with critique notes
- [ ] Comparison insights added
- [ ] Medical language is cautious
- [ ] Returns revised impression

**Estimated Time:** 1 hour

---

### Step 5.5: Integrate Multi-Turn Pipeline

**Tasks:**
1. Implement `run_pipeline()` in `medagent/pipeline.py`:
   - Orchestrate all steps: infer → critique → retrieve → revise → differential → report
   - Build timeline with timestamps
   - Handle errors gracefully (continue with available data)
   - Return complete ReportOutput

**Files Modified:**
- `medagent/pipeline.py`

**Definition of Done:**
- [ ] Pipeline runs end-to-end
- [ ] Timeline captures all steps
- [ ] Errors don't crash pipeline
- [ ] Returns complete ReportOutput

**Estimated Time:** 2 hours

---

### Step 5.6: Update run_case.py

**Tasks:**
1. Update `scripts/run_case.py`:
   - Call `run_pipeline()`
   - Export JSON and markdown
   - Print timeline to stdout

**Files Modified:**
- `scripts/run_case.py`

**Definition of Done:**
- [ ] Script runs end-to-end on sample CXR
- [ ] Exports JSON and markdown
- [ ] Timeline printed to stdout
- [ ] No errors

**Estimated Time:** 30 minutes

**Commit Message:**
```
feat: add multi-turn OncoRAX pipeline with critique and retrieval timeline
```

---

## Milestone 6: Elasticsearch Integration

### Step 6.1: Create Elasticsearch Setup Script

**Tasks:**
1. Create `scripts/elastic_setup.py`:
   - Connect to Elasticsearch (env vars)
   - Create index mapping (BM25 + dense_vector)
   - Handle errors gracefully

**Files Created:**
- `scripts/elastic_setup.py`

**Definition of Done:**
- [ ] Script creates index successfully
- [ ] Mapping includes BM25 and dense_vector fields
- [ ] Handles missing env vars gracefully

**Estimated Time:** 1 hour

---

### Step 6.2: Create Elasticsearch Ingest Script

**Tasks:**
1. Create `scripts/elastic_ingest.py`:
   - Load fixtures JSON
   - Generate embeddings (Jina v2)
   - Index docs into Elasticsearch
   - Log progress

**Files Created:**
- `scripts/elastic_ingest.py`

**Definition of Done:**
- [ ] Script ingests all fixtures
- [ ] Embeddings generated (Jina v2)
- [ ] Docs indexed successfully
- [ ] Progress logged

**Estimated Time:** 1.5 hours

---

### Step 6.3: Implement Elasticsearch Retrieval

**Tasks:**
1. Update `medagent/retrieval.py`:
   - Add Elasticsearch path to `retrieve_similar_cases()`
   - Implement hybrid query (BM25 + KNN)
   - Blend scores (weighted combination)
   - Fallback to fixtures if Elastic unavailable

**Files Modified:**
- `medagent/retrieval.py`

**Definition of Done:**
- [ ] Hybrid query works (BM25 + KNN)
   - Score blending produces reasonable results
   - Fallback works when Elastic unavailable
   - Returns top_k with similarity scores

**Estimated Time:** 2 hours

**Commit Message:**
```
feat: add Elasticsearch hybrid retrieval (BM25+vector) with setup/ingest scripts
```

---

## Milestone 7: Final Integration & Documentation

### Step 7.1: End-to-End Testing

**Tasks:**
1. Test `scripts/run_case.py` on sample CXR:
   - `demo/chest/normal1.jpg`
   - `demo/chest/pneumonia1.jpg`
2. Verify all outputs:
   - Doctor report (markdown + JSON)
   - Patient summary
   - Timeline
   - Visualization data
3. Fix any bugs

**Definition of Done:**
- [ ] Script runs on at least 2 sample CXRs
- [ ] All outputs are valid
- [ ] No errors or warnings
- [ ] Report quality is clinically believable

**Estimated Time:** 1 hour

---

### Step 7.2: Update Documentation

**Tasks:**
1. Update `docs/SPEC_OncoRAX.md`:
   - Add usage instructions for `scripts/run_case.py`
   - Document required env vars
   - Document optional Elastic + Jina setup
   - Add troubleshooting notes:
     - MODEL_DIR usage
     - CPU-only tool selection
     - Common HF download issues
     - Dependency constraints

**Files Modified:**
- `docs/SPEC_OncoRAX.md`

**Definition of Done:**
- [ ] Usage instructions are clear
- [ ] Env vars documented
- [ ] Troubleshooting notes added
- [ ] Examples provided

**Estimated Time:** 30 minutes

---

### Step 7.3: Final Code Review

**Tasks:**
1. Review all code:
   - No `any` types
   - Error handling is graceful
   - Documentation strings present
   - Type hints are complete
2. Run all tests
3. Fix any issues

**Definition of Done:**
- [ ] All tests pass
- [ ] No `any` types
- [ ] Error handling is graceful
- [ ] Code is clean and organized

**Estimated Time:** 1 hour

---

## Definition of Done (Overall)

The project is complete when:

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
11. ✅ `docs/SPEC_OncoRAX.md` updated with usage instructions

---

## Estimated Total Time

**Documentation:** 1 hour  
**Wrapper Skeleton:** 1.5 hours  
**Differential Ranker:** 3 hours  
**Report Composer:** 4 hours  
**Multi-Turn Pipeline:** 7.5 hours  
**Elasticsearch Integration:** 4.5 hours  
**Final Integration:** 2.5 hours  

**Total:** ~24 hours

---

## Risk Mitigation

### Potential Issues

1. **OncoRAX Agent Initialization:** If agent fails to initialize, return error in output, don't crash
2. **Tool Loading:** Some tools may fail on Mac M4, handle gracefully
3. **Elasticsearch Unavailable:** Fallback to fixtures is critical
4. **Embedding Generation:** Jina API may be slow, add timeout/retry

### Contingency Plans

- If OncoRAX agent fails: Return partial output with error message
- If tools fail: Use minimal toolset, log warnings
- If Elasticsearch fails: Always fallback to fixtures
- If embedding generation fails: Skip vector search, use BM25 only

---

**Document Status:** ✅ Complete  
**Next Step:** Begin implementation starting with Milestone 1

