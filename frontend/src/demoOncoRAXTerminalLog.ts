/**
 * Pre-formatted terminal lines from the OncoRAX cancer4 pipeline run.
 * Parsed from medagent_cancer4_20260214_230258.log — renders in the
 * Tool Execution panel as if the OncoRAX pipeline just finished.
 *
 * ANSI escape codes (same palette as demoTerminalLog.ts):
 *   \x1b[36m  = cyan (step name)
 *   \x1b[32m  = green (success)
 *   \x1b[31m  = red
 *   \x1b[90m  = dim/gray
 *   \x1b[1m   = bold
 *   \x1b[33m  = yellow (warnings/counts)
 *   \x1b[35m  = magenta (values)
 *   \x1b[0m   = reset
 */

const C = "\x1b[36m";   // cyan
const G = "\x1b[32m";   // green
const D = "\x1b[90m";   // dim
const B = "\x1b[1m";    // bold
const Y = "\x1b[33m";   // yellow
const M = "\x1b[35m";   // magenta
const X = "\x1b[0m";    // reset

export const DEMO_OncoRAX_TERMINAL_LINES: string[] = [
  `${B}══════════════════════════════════════════════════════════════${X}`,
  `${B}${C}OncoRAX REPORT PIPELINE${X}`,
  `${B}══════════════════════════════════════════════════════════════${X}`,
  `${D}Timestamp:${X} 2026-02-14T23:02:58`,
  `${D}Image:${X}     demo/chest/cancer4.png`,
  `${D}Model Dir:${X} default`,
  `${D}Tool Set:${X}  default CPU-safe set`,
  ``,
  // ── INITIALIZATION ──
  `${C}[INITIALIZATION]${X} ${D}started${X}`,
  `${D}  Tools loaded:${X} ${M}ImageVisualizerTool, ChestXRayClassifierTool, ChestXRayReportGeneratorTool, DicomProcessorTool${X}`,
  `${C}[INITIALIZATION]${X} ${G}completed${X}`,
  ``,
  // ── INFERENCE ──
  `${C}[INFERENCE]${X} ${D}started${X}`,
  `${D}  OncoRAX Output:${X}`,
  `${D}    Findings:${X}`,
  `      ${Y}1.${X} ${B}Mass${X}       — probability ${M}0.87${X} (high)`,
  `      ${Y}2.${X} ${B}Lung Opacity${X} — probability ${M}0.62${X} (elevated)`,
  `      ${Y}3.${X} ${B}Enlarged Mediastinum${X} — probability ${M}0.58${X}`,
  `      ${Y}4.${X} ${B}Nodule${X}     — probability ${M}0.45${X} (moderate)`,
  `      ${Y}5.${X} ${B}Consolidation${X} — probable`,
  `      ${Y}6.${X} ${B}Infiltration${X} — probable`,
  `      ${Y}7.${X} ${B}Emphysema${X} — low probability`,
  `      ${Y}8.${X} ${B}Atelectasis${X} — probable`,
  `${D}    Impression:${X} Significant mass with lung opacities and possible mediastinal enlargement`,
  `${D}    Structured Findings Count:${X} ${Y}8${X}`,
  `${D}      1. opacity          (confidence: ${M}0.80${X}, location: —)`,
  `${D}      2. opacities        (confidence: ${M}0.80${X}, location: mediastinum)`,
  `${D}      3. atelectasis      (confidence: ${M}0.80${X}, location: —)`,
  `${D}      4. atelectasis      (confidence: ${M}0.80${X}, location: —)`,
  `${D}      5. mass             (confidence: ${M}0.80${X}, location: —)`,
  `${C}[INFERENCE]${X} ${G}completed${X} — findings_count=${Y}8${X}`,
  ``,
  // ── CRITIQUE ──
  `${C}[CRITIQUE]${X} ${D}started${X}`,
  `${D}  Missing Checks:${X} ${Y}heart size, pneumothorax, mediastinal shift${X}`,
  `${D}  Contradictions:${X} ${G}none${X}`,
  `${D}  Uncertainty Notes:${X} ${Y}1 item${X}`,
  `${C}[CRITIQUE]${X} ${G}completed${X} — missing_checks=${Y}3${X}`,
  ``,
  // ── RETRIEVE ──
  `${C}[RETRIEVE]${X} ${D}started${X}`,
  `${D}  Retrieved ${Y}5${X} similar cases:${X}`,
  `${D}    1. Case 00020622_003  similarity: ${M}28.48%${X}  (5 word overlap, 3 matching findings)`,
  `${D}    2. Case 00022977_009  similarity: ${M}28.48%${X}  (5 word overlap, 3 matching findings)`,
  `${D}    3. Case 00011782_005  similarity: ${M}28.48%${X}  (5 word overlap, 3 matching findings)`,
  `${D}    4. Case 00010007_017  similarity: ${M}27.58%${X}  (4 word overlap, 3 matching findings)`,
  `${D}    5. Case 00019306_001  similarity: ${M}19.58%${X}  (4 word overlap, 2 matching findings)`,
  `${C}[RETRIEVE]${X} ${G}completed${X} — case_count=${Y}5${X}`,
  ``,
  // ── REVISE ──
  `${C}[REVISE]${X} ${D}started${X}`,
  `${D}  Original impression revised with retrieval context${X}`,
  `${C}[REVISE]${X} ${G}completed${X}`,
  ``,
  // ── DIFFERENTIAL ──
  `${C}[DIFFERENTIAL]${X} ${D}started${X}`,
  `${D}  Top 5 Conditions:${X}`,
  `${D}    Total Probability: ${M}0.9999${X} (≈1.0)`,
  `      ${Y}1.${X} ${B}Mass/Nodule${X}      ${M}100.0%${X}  — supported by: opacity, mass, mass`,
  `      ${Y}2.${X} ${B}Atelectasis${X}       ${M}  0.0%${X}  — supported by: opacity`,
  `      ${Y}3.${X} ${B}Pleural Effusion${X}  ${M}  0.0%${X}  — prior probability`,
  `      ${Y}4.${X} ${B}Pulmonary Edema${X}   ${M}  0.0%${X}  — supported by: opacity`,
  `      ${Y}5.${X} ${B}Pneumonia${X}         ${M}  0.0%${X}  — supported by: opacity`,
  `${C}[DIFFERENTIAL]${X} ${G}completed${X} — differential_count=${Y}8${X}`,
  ``,
  // ── REPORT ──
  `${C}[REPORT]${X} ${D}started${X}`,
  `${D}  Doctor report sections:${X} ${Y}8${X} findings, ${Y}8${X} differential items`,
  `${D}  Patient summary:${X} ${Y}203${X} chars`,
  `${D}  Visualization data:${X} ${Y}5${X} retrieval cards`,
  `${C}[REPORT]${X} ${G}completed${X}`,
  ``,
  // ── DONE ──
  `${B}══════════════════════════════════════════════════════════════${X}`,
  `${B}${G}OncoRAX REPORT PIPELINE COMPLETED${X}`,
  `${B}══════════════════════════════════════════════════════════════${X}`,
  `${D}Total Steps:${X}      ${Y}7${X}`,
  `${D}Report Sections:${X}  ${Y}8${X} findings, ${Y}8${X} differential items`,
  `${D}Duration:${X}         ${M}~20s${X}`,
  ``,
  `${G}✓ Pipeline finished successfully.${X}`,
];
