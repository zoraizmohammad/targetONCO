"""
OpenAI-powered chat agent for targetONCO.

Loaded with full analysis context (terminal log, pipeline outputs, insights)
and equipped with web-search tool calling for supplementary medical/scientific
context. Streams responses back as SSE-compatible chunks.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import AsyncIterator, Optional

from dotenv import load_dotenv
from openai import AsyncOpenAI

# ---------------------------------------------------------------------------
# Environment
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# Load .env from report_demo/ (user's location) or project root
for env_path in [PROJECT_ROOT / "report_demo" / ".env", PROJECT_ROOT / ".env"]:
    if env_path.exists():
        load_dotenv(env_path)
        break

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

_client: Optional[AsyncOpenAI] = None


def get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        if not OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY not set — add it to .env")
        _client = AsyncOpenAI(api_key=OPENAI_API_KEY)
    return _client


# ---------------------------------------------------------------------------
# Analysis context — loaded once at import time
# ---------------------------------------------------------------------------

def _load_text(rel_path: str) -> str:
    p = PROJECT_ROOT / rel_path
    return p.read_text() if p.exists() else ""


def _load_json(rel_path: str) -> dict:
    p = PROJECT_ROOT / rel_path
    if p.exists():
        return json.loads(p.read_text())
    return {}


ANALYSIS_CONTEXT_MD = _load_text("report_demo/data/analysis_context.md")
ANALYSIS_SUMMARY_MD = _load_text(
    "report_demo/outputs/MCMicro/one_core_demo/analysis/ANALYSIS_SUMMARY.md"
)
PIPELINE_SUMMARY = _load_json(
    "report_demo/outputs/MCMicro/one_core_demo/PIPELINE_SUMMARY.json"
)
CLUSTERING_SUMMARY = _load_json(
    "report_demo/outputs/MCMicro/one_core_demo/clustering/1_cell_clustering_summary.json"
)
COMPREHENSIVE_REPORT = _load_json(
    "report_demo/outputs/MCMicro/one_core_demo/analysis/1_comprehensive_analysis_report.json"
)

# ---------------------------------------------------------------------------
# MedRAX context — loaded once at import time
# ---------------------------------------------------------------------------

MEDRAX_REPORT = _load_json("backend/xray/MedRAX/reports/cancer4_full_report.json")
MEDRAX_LOG = _load_text("backend/xray/MedRAX/logs/medagent_cancer4_20260214_230258.log")

# Inline insights (mirrors the DoctorInsightsPanel static data)
INSIGHTS_BLOCK = """
## Clinical Insights (from pipeline analysis)

### Cell Populations (3,520 cells total)
| Population | Count | % | Markers | Flag |
|---|---|---|---|---|
| Stromal / Other | 2,391 | 67.9% | Low marker expression overall | — |
| Epithelial | 623 | 17.7% | ECAD+, KERATIN+ | possible carcinoma |
| Macrophages / Monocytes | 506 | 14.4% | CD14+, CD163+, CD11B+ | immune infiltrate |

### Biomarker Flags
- **ECAD** (moderate): Elevated in Cluster 1 (epithelial) — suggests EMT potential
- **CD163** (high): Strong expression in macrophage population — M2-polarized, immunosuppressive
- **CD14** (high): Co-expressed with CD163 in 14.4% — TAM signature
- **FDX1** (moderate): Variable across clusters — cuproptosis pathway, emerging therapeutic target
- **SMA** (low): Focal stromal expression — CAF activity
- **CD45** (moderate): Low overall — limited pan-leukocyte presence

### Spatial Findings
- **Immune Compartmentalization**: Macrophages cluster peripherally around epithelial nests — immune exclusion pattern
- **Stromal Dominance**: 67.9% stromal content, fibroblastic/mesenchymal — desmoplastic reaction possible
- **Epithelial Clustering**: ECAD+ cells form tight clusters — consistent with adenocarcinoma morphology

### Clinical Recommendations
1. [HIGH] IHC confirmation of adenocarcinoma with CK20/CDX2 panel
2. [HIGH] Evaluate PD-L1 expression on TAMs — checkpoint inhibitor candidate
3. [MODERATE] MSI/MMR testing given immune exclusion pattern
4. [MODERATE] FDX1 → copper metabolism workup if cuproptosis-targeting therapy considered
5. [LOW] SMA+ CAF population → potential TGF-β pathway involvement

### Tissue Classification
- Type: Mixed Tumor Type
- Confidence: Moderate
- Pattern: Consistent with stromal-rich adenocarcinoma or desmoplastic carcinoma
"""

TERMINAL_LOG_SUMMARY = """
## Pipeline Execution Log (Summary)
- Model: claude-sonnet-4-20250514
- Pipeline: MCMicro → Single-Core Spatial Proteomics
- Input: 1.ome.tif (19 markers, ~600 MB)
- Steps completed:
  1. Probability Maps (UnMICST) — nuclei + contour maps generated
  2. Cell Segmentation (S3segmenter) — 3,520 cells segmented, QC masks produced
  3. Marker Quantification (mcquant) — 19 markers × 3,520 cells → quantification matrix
  4. Cell Clustering (K-means + PCA) — 3 clusters, silhouette=0.311
  5. Annotation & Analysis — cell types assigned, spatial analysis + biomarker analysis
  6. Final Organization — summary dashboard, comprehensive report
- Total execution: ~15 minutes on 16 GB M1 MacBook Air
"""


# ---------------------------------------------------------------------------
# System prompt builder
# ---------------------------------------------------------------------------

def build_system_prompt(view_mode: str = "doctor") -> str:
    """Build the full system prompt with all analysis context."""

    role_instructions = (
        "You are speaking with a **clinician**. Use precise medical terminology. "
        "Reference specific markers, expression levels, cell populations, and cite "
        "exact numbers from the data. Provide clinical interpretations and actionable "
        "recommendations."
        if view_mode == "doctor"
        else
        "You are speaking with a **patient**. Use simple, reassuring language. "
        "Avoid jargon — explain medical terms when you must use them. Be empathetic "
        "and always remind the patient to discuss findings with their care team."
    )

    pipeline_json = json.dumps(PIPELINE_SUMMARY, indent=2) if PIPELINE_SUMMARY else "N/A"
    clustering_json = json.dumps(CLUSTERING_SUMMARY, indent=2) if CLUSTERING_SUMMARY else "N/A"
    comprehensive_json = (
        json.dumps(COMPREHENSIVE_REPORT, indent=2)[:6000]
        if COMPREHENSIVE_REPORT
        else "N/A"
    )

    return f"""You are **targetONCO**, an AI assistant specialized in spatial proteomics analysis and oncology.

You have access to the complete results of an MCMicro spatial proteomics pipeline that processed a tissue sample (1.ome.tif) with 19 protein markers and 3,520 individual cells.

{role_instructions}

## Response Guidelines
1. Reference specific data from the analysis when answering — use exact numbers.
2. When you use web_search for additional context, **always cite your sources** using markdown links: [Source title](url).
3. If a question is outside the analysis data, use web_search to find relevant medical/scientific context.
4. Keep responses focused and well-structured with markdown formatting.
5. When citing web sources, include a "**Sources**" section at the end.
6. If you're not sure about something, say so — don't fabricate data.

---

{ANALYSIS_CONTEXT_MD}

---

{INSIGHTS_BLOCK}

---

{TERMINAL_LOG_SUMMARY}

---

## Pipeline Summary (JSON)
```json
{pipeline_json}
```

## Clustering Summary (JSON)
```json
{clustering_json}
```

## Comprehensive Analysis Report (JSON, truncated)
```json
{comprehensive_json}
```

---

{ANALYSIS_SUMMARY_MD}
"""


# ---------------------------------------------------------------------------
# MedRAX system prompt builder
# ---------------------------------------------------------------------------

def build_medrax_system_prompt(view_mode: str = "doctor") -> str:
    """Build a system prompt with the full MedRAX analysis context."""

    role_instructions = (
        "You are speaking with a **clinician**. Use precise medical/radiological terminology. "
        "Reference specific findings, confidence levels, differential probabilities, and cite "
        "exact data from the report. Provide clinical interpretations and actionable recommendations."
        if view_mode == "doctor"
        else
        "You are speaking with a **patient**. Use simple, reassuring language. "
        "Avoid jargon — explain medical terms when you must use them. Be empathetic "
        "and always remind the patient to discuss findings with their care team."
    )

    # Extract key sections from the report
    doctor_report = MEDRAX_REPORT.get("doctor_report", {})
    patient_summary = MEDRAX_REPORT.get("patient_summary", {})
    viz_data = MEDRAX_REPORT.get("viz_data", {})
    timeline = MEDRAX_REPORT.get("timeline", [])
    doctor_md = MEDRAX_REPORT.get("doctor_report_markdown", "")

    # Retrieval cards for comparison context
    retrieval_cards = viz_data.get("retrieval_cards", [])
    retrieval_text = ""
    for card in retrieval_cards:
        retrieval_text += (
            f"- Case {card['case_id']}: {card['similarity']:.1%} similar, "
            f"differences: {'; '.join(card['key_differences'])}\n"
        )

    # Differential diagnosis
    differential = doctor_report.get("differential", [])
    diff_text = ""
    for d in differential:
        prob_pct = f"{d['probability'] * 100:.2f}%"
        supporting = ", ".join(d.get("supporting_findings", [])) or "prior probability"
        diff_text += f"- {d['condition']}: {prob_pct} (supported by: {supporting})\n"

    # Finding statistics
    finding_stats = viz_data.get("finding_statistics", {})
    finding_counts = finding_stats.get("finding_counts", {})
    finding_counts_text = ", ".join(f"{k}: {v}" for k, v in finding_counts.items())

    # Pipeline timeline
    timeline_text = ""
    for step in timeline:
        timeline_text += f"- [{step['step_name'].upper()}] {step['action_summary']}\n"

    report_json = json.dumps(MEDRAX_REPORT, indent=2)[:8000]

    return f"""You are **targetONCO**, an AI assistant specialized in radiology analysis and oncology.

You have access to the complete results of a MedRAX radiology pipeline that analyzed a chest X-ray (cancer4.png) using automated classification, report generation, critique, retrieval-augmented comparison, and differential diagnosis.

{role_instructions}

## Response Guidelines
1. Reference specific data from the analysis when answering — use exact numbers and confidence levels.
2. When you use web_search for additional context, **always cite your sources** using markdown links: [Source title](url).
3. If a question is outside the analysis data, use web_search to find relevant medical/scientific context.
4. Keep responses focused and well-structured with markdown formatting.
5. When citing web sources, include a "**Sources**" section at the end.
6. If you're not sure about something, say so — don't fabricate data.
7. IMPORTANT: Always note that this is for research/demo purposes only and is not medical advice.

---

## Doctor Report (Markdown)
{doctor_md}

---

## Impression
{doctor_report.get('impression', 'N/A')}

## Technique
{doctor_report.get('technique', 'N/A')}

## Recommendations
{doctor_report.get('recommendations', 'N/A')}

## Uncertainty Notes
{chr(10).join('- ' + n for n in doctor_report.get('uncertainty_notes', []))}

---

## Differential Diagnosis
{diff_text}

---

## Retrieved Similar Cases
{retrieval_text}

---

## Finding Statistics
- Total findings: {finding_stats.get('total_findings', 'N/A')}
- Unique findings: {finding_stats.get('unique_findings', 'N/A')}
- Finding counts: {finding_counts_text}
- Mean confidence: {finding_stats.get('mean_confidence', 'N/A')}

---

## Patient Summary
- What we saw: {patient_summary.get('what_we_saw', 'N/A')}
- What it may mean: {patient_summary.get('what_it_may_mean', 'N/A')}
- What happens next: {patient_summary.get('what_happens_next', 'N/A')}

---

## Pipeline Timeline
{timeline_text}

---

## Pipeline Log (Summary)
The MedRAX pipeline completed in ~20 seconds with 7 steps:
INITIALIZATION → INFERENCE (8 findings) → CRITIQUE (3 missing checks) → RETRIEVE (5 cases) → REVISE → DIFFERENTIAL (8 conditions) → REPORT

---

## Visualization Descriptions
The following visualizations were produced:
1. **Annotated X-Ray** (annotated_xray_cancer4.png): X-ray with annotated finding regions
2. **Confidence Distribution** (confidence_dist_cancer4.png): Bar chart of finding confidence scores
3. **Differential Chart** (differential_chart_cancer4.png): Visual comparison of differential probabilities
4. **Finding Statistics** (finding_stats_cancer4.png): Summary statistics of all findings
5. **Regional Heatmap** (regional_heatmap_cancer4.png): Anatomical region confidence heatmap

---

## Full Report JSON (truncated)
```json
{report_json}
```
"""


# ---------------------------------------------------------------------------
# Web search tool
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": (
                "Search the web for current medical/scientific information. "
                "Use when the user asks about general medical concepts, latest research, "
                "treatment options, drug mechanisms, or anything not fully covered by "
                "the analysis data. Always cite the sources you find."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query — be specific and scientific",
                    }
                },
                "required": ["query"],
            },
        },
    }
]


async def _web_search(query: str) -> str:
    """Execute a web search using DuckDuckGo."""
    try:
        from duckduckgo_search import DDGS

        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))

        if not results:
            return "No results found for this query."

        formatted = []
        for r in results:
            formatted.append(
                f"**{r['title']}**\n{r['body']}\nURL: {r['href']}"
            )
        return "\n\n---\n\n".join(formatted)
    except Exception as e:
        return f"Web search encountered an error: {e}"


# ---------------------------------------------------------------------------
# Streaming chat
# ---------------------------------------------------------------------------

async def stream_chat(
    messages: list[dict],
    view_mode: str = "doctor",
    pipeline: str = "mcmicro",
) -> AsyncIterator[dict]:
    """
    Stream a chat response from OpenAI with tool-calling support.

    Yields dicts:
      {"type": "text",      "content": "..."}      — text chunk
      {"type": "searching", "query": "..."}         — web search in progress
      {"type": "sources",   "sources": [...]}       — cited sources (if any)
      {"type": "done"}                              — stream finished
      {"type": "error",     "message": "..."}       — error
    """
    client = get_client()
    if pipeline == "medrax":
        system_prompt = build_medrax_system_prompt(view_mode)
    else:
        system_prompt = build_system_prompt(view_mode)

    # Build OpenAI messages array
    api_messages: list[dict] = [{"role": "system", "content": system_prompt}]
    for m in messages:
        api_messages.append({"role": m["role"], "content": m["content"]})

    # Multi-turn loop: model may call tools, then we feed results back
    max_rounds = 4  # prevent infinite tool loops

    for _ in range(max_rounds):
        stream = await client.chat.completions.create(
            model=MODEL,
            messages=api_messages,
            tools=TOOLS,
            stream=True,
            temperature=0.3,
            max_tokens=4096,
        )

        full_text = ""
        tool_calls: dict[int, dict] = {}

        async for chunk in stream:
            choice = chunk.choices[0]
            delta = choice.delta

            # Text content
            if delta.content:
                full_text += delta.content
                yield {"type": "text", "content": delta.content}

            # Tool call accumulation (streamed in chunks)
            if delta.tool_calls:
                for tc in delta.tool_calls:
                    idx = tc.index
                    if idx not in tool_calls:
                        tool_calls[idx] = {
                            "id": tc.id or "",
                            "type": "function",
                            "function": {"name": "", "arguments": ""},
                        }
                    if tc.id:
                        tool_calls[idx]["id"] = tc.id
                    if tc.function:
                        if tc.function.name:
                            tool_calls[idx]["function"]["name"] = tc.function.name
                        if tc.function.arguments:
                            tool_calls[idx]["function"]["arguments"] += tc.function.arguments

        # No tool calls → we're done
        if not tool_calls:
            break

        # Execute tool calls and append results
        assistant_msg: dict = {"role": "assistant"}
        if full_text:
            assistant_msg["content"] = full_text
        assistant_msg["tool_calls"] = [
            tool_calls[k] for k in sorted(tool_calls.keys())
        ]
        api_messages.append(assistant_msg)

        for tc in sorted(tool_calls.keys()):
            call = tool_calls[tc]
            fn_name = call["function"]["name"]
            fn_args = json.loads(call["function"]["arguments"])

            if fn_name == "web_search":
                query = fn_args.get("query", "")
                yield {"type": "searching", "query": query}
                result = await _web_search(query)
                api_messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call["id"],
                        "content": result,
                    }
                )
            else:
                api_messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call["id"],
                        "content": f"Unknown tool: {fn_name}",
                    }
                )

        # Loop continues → model will produce final text with citations

    yield {"type": "done"}
