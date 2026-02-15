# Product Requirements Document: MedAgent Command Center

## Product Overview

**Product Name:** MedAgent Command Center  
**Version:** 1.0.0  
**Date:** 2024

### One-Liner
A multi-agent medical AI dashboard that orchestrates radiology analysis, cellular annotation, and longitudinal RAG retrieval into a unified clinical interface.

### Vision
Create a production-grade clinical dashboard that feels like a real hospital system—restrained, professional, and trustworthy. This is not a prototype or demo; it must demonstrate the sophistication expected in Stanford radiology command centers.

### Core Value Proposition
- **Unified Orchestration:** Single interface for three specialized medical AI agents
- **Clinical-Grade UX:** Premium, minimal, medical-professional design language
- **Transparent Reasoning:** Live visibility into agent collaboration and decision-making
- **Dual-Mode Reporting:** Separate doctor and patient-facing summaries from the same analysis

---

## Target Users

### Primary Users

1. **Radiologist**
   - Needs: Fast, accurate X-ray analysis with structured reports
   - Pain Point: Time-consuming manual review of imaging studies
   - Success Metric: Reduced time-to-diagnosis, confidence in AI findings

2. **Pathologist**
   - Needs: Cell-level annotation and pathology summaries
   - Pain Point: Manual cell counting and classification
   - Success Metric: Accurate cellular analysis, reproducible results

3. **Clinical Researcher**
   - Needs: Historical context and longitudinal patient data retrieval
   - Pain Point: Fragmented patient history across systems
   - Success Metric: Comprehensive patient context, relevant historical comparisons

### Secondary Users

- **Medical Residents:** Learning tool for understanding AI-assisted diagnosis
- **Hospital Administrators:** Audit and compliance tracking

---

## User Journeys

### Journey 1: Radiologist Analyzing Chest X-Ray

**Actor:** Dr. Sarah Chen, Radiologist  
**Context:** Morning rounds, urgent chest X-ray review

**Steps:**
1. Opens MedAgent Command Center
2. Selects **OncoRAX** agent from sidebar
3. Views case header: Patient "John D.", Age 67, Chest X-Ray, Risk Score: HIGH
4. OncoRAX processes image → reasoning bubbles appear in left panel
5. Toggles to **Doctor Summary** view
6. Reviews structured report in right panel:
   - Findings: "Bilateral lower lobe opacities, consistent with pneumonia"
   - Impression: "Acute bacterial pneumonia, recommend antibiotics"
   - Differential: "Pneumonia vs. Atelectasis vs. Pleural effusion"
7. Checks agent collaboration timeline: OncoRAX → RAG (historical comparison) → Final report
8. Reviews live logs: "OncoRAX: Detecting opacities... RAG: Retrieving similar cases..."
9. Confirms diagnosis and proceeds to patient care

**Acceptance Criteria:**
- [ ] Agent selector clearly shows OncoRAX as active
- [ ] Case header displays all required patient metadata
- [ ] Reasoning bubbles appear sequentially with realistic medical terminology
- [ ] Doctor summary toggle works and shows clinical-grade language
- [ ] Report sections are expandable and contain structured findings
- [ ] Timeline shows clear agent sequence
- [ ] Logs stream in real-time (mocked) with medical accuracy

**Pain Points Addressed:**
- Reduces cognitive load with structured presentation
- Provides transparency into AI reasoning
- Enables quick confidence assessment

---

### Journey 2: Pathologist Reviewing Cell Annotation

**Actor:** Dr. Michael Park, Pathologist  
**Context:** Afternoon lab review, cell cluster analysis

**Steps:**
1. Opens dashboard
2. Selects **OncoPathology** agent
3. Views case: Patient "Maria L.", Age 45, Pathology Study
4. OncoPathology begins cell annotation → logs show: "Annotating cell clusters... Classifying cell types..."
5. Reviews pathology summary in right panel:
   - Findings: "1,247 cells annotated, 3 distinct clusters identified"
   - Impression: "Benign cell morphology, no malignant features"
   - Recommendations: "Routine follow-up in 6 months"
6. Checks metrics panel: Agent accuracy: 94.2%, Confidence: 0.89
7. Reviews collaboration timeline: OncoPathology → RAG (historical pathology data)
8. Exports report for clinical records

**Acceptance Criteria:**
- [ ] OncoPathology agent interface shows cell annotation progress
- [ ] Pathology summary uses appropriate medical terminology
- [ ] Metrics display realistic accuracy and confidence scores
- [ ] Timeline shows OncoPathology → RAG collaboration
- [ ] All data appears clinically believable

**Pain Points Addressed:**
- Automated cell counting reduces manual labor
- Structured pathology reports improve documentation
- Historical context aids in pattern recognition

---

### Journey 3: Researcher Retrieving Longitudinal Context

**Actor:** Dr. James Wilson, Clinical Researcher  
**Context:** Research study, patient history analysis

**Steps:**
1. Opens dashboard
2. Selects **RAG Agent**
3. Views case: Patient "Robert T.", Age 52, Longitudinal Study
4. RAG agent retrieves historical data → logs: "RAG: Embedding query... Retrieving 12 similar cases..."
5. Reviews retrieved context in right panel:
   - Historical comparisons: "Similar presentation in 3 previous cases"
   - Longitudinal trends: "Progressive improvement over 6 months"
   - Context-aware reasoning: "Based on patient history, recommend..."
6. Checks retrieval confidence: 0.87
7. Reviews agent collaboration: RAG → OncoRAX (cross-referencing imaging)
8. Uses insights for research publication

**Acceptance Criteria:**
- [ ] RAG agent interface shows retrieval progress
- [ ] Historical context is presented clearly
- [ ] Retrieval confidence is displayed prominently
- [ ] Collaboration with other agents is visible
- [ ] Data feels realistic and research-grade

**Pain Points Addressed:**
- Aggregates fragmented patient history
- Provides evidence-based context
- Enables longitudinal analysis

---

## Feature Breakdown (MVP)

### 1. Sidebar Navigation

**Description:** Agent selector with active state highlighting

**Components:**
- OncoRAX (X-ray analysis)
- OncoPathology (Cell annotation)
- RAG Agent (Historical retrieval)

**Acceptance Criteria:**
- [ ] Three agents listed with minimal icons
- [ ] Active agent highlighted with accent color (Cyan/Amber/Violet)
- [ ] Clicking agent switches main workspace
- [ ] Smooth transition animation (fade, no bounce)
- [ ] Keyboard navigable (Tab, Enter)
- [ ] Professional, medical-grade appearance

**Edge Cases:**
- No agent selected → default to OncoRAX
- Rapid clicking → debounced transitions

---

### 2. Case Header

**Description:** Patient metadata and case information bar

**Components:**
- Patient Name (mocked)
- Age
- Scan Type / Study Type
- Risk Score badge (LOW/MEDIUM/HIGH)
- Timestamp
- Confidence level (0.00-1.00)

**Acceptance Criteria:**
- [ ] All metadata displayed clearly
- [ ] Risk score uses color coding (Green/Yellow/Red)
- [ ] Confidence displayed as percentage or decimal
- [ ] Timestamp in medical format (YYYY-MM-DD HH:MM)
- [ ] Responsive layout (doesn't break on narrow screens)
- [ ] AA contrast minimum for accessibility

**Edge Cases:**
- Missing patient data → show "Unknown Patient"
- Invalid risk score → default to "UNKNOWN" (gray)
- Confidence null → show "N/A"

---

### 3. Main Workspace Layout

#### 3.1 Left Panel: Conversational Agent Interface

**Description:** Agent reasoning bubbles and user input

**Components:**
- Agent reasoning bubbles (sequential appearance)
- User input field (disabled for MVP, placeholder for future)
- Toggle: Doctor Summary / Patient Summary

**Acceptance Criteria:**
- [ ] Reasoning bubbles appear with fade-in animation
- [ ] Medical terminology is accurate and believable
- [ ] Toggle switches between doctor/patient language
- [ ] Doctor summary: Clinical, technical
- [ ] Patient summary: Plain language, empathetic
- [ ] Scrollable conversation history
- [ ] Monospace font for technical details

**Edge Cases:**
- Empty conversation → show "No reasoning available"
- Very long reasoning → truncate with "Show more"
- Toggle state persists per agent

#### 3.2 Right Panel: Structured Report View

**Description:** Expandable medical report sections

**Components:**
- Findings (expandable)
- Impression (expandable)
- Differential (expandable)
- Recommendations (expandable)
- Visual overlay placeholder (for imaging)
- Confidence indicators per section

**Acceptance Criteria:**
- [ ] All sections expandable/collapsible
- [ ] Sections use medical report formatting
- [ ] Confidence indicators visible (icon + percentage)
- [ ] Visual placeholder shows "Image overlay" (no real images)
- [ ] Report data matches selected agent
- [ ] Print-friendly layout (future consideration)

**Edge Cases:**
- Empty report → show "Report pending"
- Partial data → show available sections only
- Conflicting agent results → highlight conflict with warning

#### 3.3 Bottom Panel: Live Agent Stream

**Description:** Terminal-style log stream

**Components:**
- Monospace font log entries
- Timestamp per entry
- Agent prefix (OncoRAX:, OncoPathology:, RAG:)
- Subtle animation (fade-in, no bounce)
- Auto-scroll to latest

**Acceptance Criteria:**
- [ ] Logs stream in sequence (mocked timing)
- [ ] Each log has timestamp and agent prefix
- [ ] Monospace font (JetBrains Mono)
- [ ] Auto-scroll enabled (can be disabled)
- [ ] Logs feel realistic and medical
- [ ] Dark terminal aesthetic

**Edge Cases:**
- No logs → show "Waiting for agent activity..."
- Very long log → word-wrap appropriately
- Rapid log stream → smooth rendering (no jank)

---

### 4. Metrics Panel

**Description:** Agent performance and confidence visualizations

**Components:**
- Agent accuracy trend (line chart, Recharts)
- Retrieval confidence score (gauge or number)
- Response time chart (bar/line chart)

**Acceptance Criteria:**
- [ ] Charts use Recharts library
- [ ] Data is mocked but realistic
- [ ] Charts update when agent changes
- [ ] Color scheme matches agent accent colors
- [ ] Responsive chart sizing
- [ ] Accessible chart labels

**Edge Cases:**
- No data → show "No metrics available"
- Invalid data → graceful degradation

---

### 5. Agent Collaboration Timeline

**Description:** Visual sequence of agent interactions

**Components:**
- Horizontal timeline
- Agent nodes (OncoRAX, OncoPathology, RAG)
- Animated transitions between agents
- Causal sequencing indicators

**Acceptance Criteria:**
- [ ] Timeline shows agent sequence clearly
- [ ] Animated transitions (subtle, no bounce)
- [ ] Agent nodes use accent colors
- [ ] Sequence updates based on selected agent
- [ ] Responsive layout

**Edge Cases:**
- Single agent → show solo node
- No collaboration → show "No collaboration data"

---

## UX Principles

### Visual Tone
- **Dark Clinical Theme:** Deep slate/navy background (#0F172A, #1E293B)
- **Accent Colors:**
  - OncoRAX → Cyan (#06B6D4)
  - OncoPathology → Amber (#F59E0B)
  - RAG → Violet (#8B5CF6)
- **No Excessive Gradients:** Subtle gradients only, no neon
- **No Glow Effects:** Soft shadows only
- **Rounded Cards:** 2xl border radius
- **Professional Typography:** Inter (headings), JetBrains Mono (logs)

### Interaction Principles
- **Subtle Animations:** Framer Motion fades only, no bounce
- **Smooth Transitions:** 200-300ms duration
- **Professional Hover States:** Subtle opacity/scale changes
- **Keyboard Navigation:** Full keyboard support
- **Clear Focus Rings:** Visible but not distracting

### Information Architecture
- **Progressive Disclosure:** Expandable sections, not overwhelming
- **Clear Hierarchy:** Visual weight matches importance
- **Consistent Spacing:** 8px grid system
- **Minimal Cognitive Load:** One primary action per view

---

## Edge Cases

### Empty States
- **No Patient Data:** Show "No case selected" with helpful message
- **No Report:** Show "Report pending" with loading state (mocked)
- **No Logs:** Show "Waiting for agent activity..."

### Error States
- **Failed Analysis:** Show error message with retry option (mocked)
- **Conflicting Results:** Highlight conflict, show both results
- **Invalid Data:** Graceful degradation, show available data only

### Performance Edge Cases
- **Slow Rendering:** Optimize with React.memo, useTransition
- **Large Log Stream:** Virtual scrolling for 1000+ logs
- **Rapid Agent Switching:** Debounce transitions

---

## Non-Functional Requirements

### Performance
- **Initial Load:** < 2s (mocked data, no API calls)
- **Agent Switch:** < 300ms transition
- **Log Streaming:** 60fps smooth animation
- **Chart Rendering:** < 500ms for initial render

### Accessibility
- **WCAG AA Contrast:** All text meets minimum contrast
- **Keyboard Navigation:** Full keyboard support
- **Screen Reader:** Semantic HTML, ARIA labels
- **Focus Management:** Clear focus indicators

### Browser Support
- **Modern Browsers:** Chrome, Firefox, Safari, Edge (latest 2 versions)
- **No IE11 Support:** Modern JavaScript only

### Code Quality
- **TypeScript:** Strict mode, no `any` types
- **Component Structure:** Reusable, composable components
- **Mock Data:** Realistic, clinically believable
- **Documentation:** Inline comments for complex logic

---

## What Makes This Feel Real

### Clinical Authenticity
1. **Medical Terminology:** Accurate, believable language
2. **Report Structure:** Follows real medical report formats
3. **Timestamps:** Medical-grade date/time formatting
4. **Risk Scores:** Realistic clinical risk assessment language

### Professional Polish
1. **No Placeholder Text:** All text is intentional and meaningful
2. **Consistent Spacing:** 8px grid system throughout
3. **Subtle Animations:** Professional, not playful
4. **Error Handling:** Graceful degradation, not crashes

### System-Like Behavior
1. **State Persistence:** Agent selection, toggle states persist
2. **Realistic Timing:** Logs appear with believable delays
3. **Data Consistency:** Mock data tells coherent stories
4. **Audit Trail:** Logs provide clear agent activity history

---

## Success Metrics (Future)

*Note: For MVP, these are design considerations, not implemented features.*

- **Time to Diagnosis:** Reduced by X%
- **User Confidence:** Measured via surveys
- **Error Rate:** Tracked via audit logs
- **Adoption Rate:** Usage analytics

---

## Out of Scope (MVP)

- Backend API integration
- Authentication/authorization
- Real-time WebSocket connections
- Database persistence
- User management
- Export functionality (PDF, etc.)
- Real image rendering
- Multi-language support
- Mobile responsive (desktop-first)

---

## Definition of Done

The MVP is complete when:

1. ✅ All three documentation files exist (PRD, SPEC, PLAN)
2. ✅ Next.js project initialized with required dependencies
3. ✅ Mock data structure created with realistic clinical data
4. ✅ All five major features implemented per acceptance criteria
5. ✅ Dark clinical theme applied consistently
6. ✅ All edge cases handled gracefully
7. ✅ Accessibility requirements met (AA contrast, keyboard nav)
8. ✅ No console errors or warnings
9. ✅ Code is TypeScript strict mode compliant
10. ✅ UI feels production-grade, not prototype-like

---

## Appendix: Mock Data Requirements

### Patients (3 minimum)
- Patient 1: John D., Age 67, Chest X-Ray, HIGH risk
- Patient 2: Maria L., Age 45, Pathology Study, MEDIUM risk
- Patient 3: Robert T., Age 52, Longitudinal Study, LOW risk

### Reports (2 radiology, 2 pathology)
- Radiology Report 1: Pneumonia findings
- Radiology Report 2: Normal chest X-ray
- Pathology Report 1: Benign cell morphology
- Pathology Report 2: Malignant features detected

### Log Entries (10+ per agent)
- OncoRAX: "Detecting opacities...", "Analyzing lung fields...", etc.
- OncoPathology: "Annotating cell clusters...", "Classifying cell types...", etc.
- RAG: "Embedding query...", "Retrieving historical cases...", etc.

### Time-Series Metrics
- Agent accuracy: 30-day trend (mocked)
- Retrieval confidence: Daily scores
- Response time: Per-request timing data

---

**Document Status:** ✅ Complete  
**Next Step:** Review SPEC.md for technical architecture


