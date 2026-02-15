# Implementation Plan: MedAgent Command Center

## Build Order & Milestones

This document defines the exact sequence for implementing the MedAgent Command Center frontend. **Follow this order strictly.** Each milestone must meet its Definition of Done before proceeding.

---

## Milestone 0: Project Setup

### Step 0.1: Initialize Next.js Project

**Tasks:**
1. Create Next.js app with TypeScript
2. Install dependencies:
   - `next@latest`
   - `react@latest`
   - `react-dom@latest`
   - `typescript`
   - `tailwindcss`
   - `@radix-ui/*` (for shadcn/ui)
   - `recharts`
   - `framer-motion`
   - `clsx` (for className utilities)
   - `lucide-react` (for icons)
3. Configure TailwindCSS
4. Set up shadcn/ui
5. Configure fonts (Inter, JetBrains Mono)

**Files Created:**
- `package.json`
- `tsconfig.json`
- `tailwind.config.ts`
- `next.config.js`
- `components.json` (shadcn/ui config)

**Definition of Done:**
- [ ] `npm run dev` starts without errors
- [ ] TailwindCSS classes work
- [ ] shadcn/ui CLI installed and configured
- [ ] Fonts load correctly
- [ ] TypeScript strict mode enabled

**Estimated Time:** 30 minutes

---

## Milestone 1: Foundation & Mock Data

### Step 1.1: Create Type Definitions

**Tasks:**
1. Create `lib/types.ts`
2. Define all TypeScript interfaces:
   - `AgentType`
   - `Patient`
   - `Report`
   - `ReasoningBubble`
   - `LogEntry`
   - `Metrics`
   - `TimelineNode`

**Files Created:**
- `lib/types.ts`

**Definition of Done:**
- [ ] All types defined per SPEC.md schema
- [ ] No `any` types
- [ ] Types exported properly
- [ ] TypeScript compiles without errors

**Estimated Time:** 15 minutes

---

### Step 1.2: Create Mock Data

**Tasks:**
1. Create `lib/mockData.ts`
2. Implement realistic mock data:
   - 3 patients (John D., Maria L., Robert T.)
   - 2 radiology reports (OncoRAX)
   - 2 pathology reports (OncoPathology)
   - 2 retrieval summaries (RAG)
   - 10+ reasoning bubbles per agent
   - 10+ log entries per agent
   - Time-series metrics (30 days)
   - Timeline data per agent

**Files Created:**
- `lib/mockData.ts`

**Definition of Done:**
- [ ] All data types match `lib/types.ts`
- [ ] Data is clinically believable
- [ ] Medical terminology is accurate
- [ ] All agents have complete data sets
- [ ] Data exports are type-safe

**Acceptance Criteria:**
- [ ] Patient names, ages, scan types are realistic
- [ ] Reports use proper medical report structure
- [ ] Reasoning bubbles contain believable analysis steps
- [ ] Logs have timestamps and agent prefixes
- [ ] Metrics have realistic trends

**Estimated Time:** 45 minutes

---

### Step 1.3: Create Design System Constants

**Tasks:**
1. Create `lib/constants.ts`
2. Define color palette
3. Define typography scale
4. Define spacing system
5. Define agent configurations

**Files Created:**
- `lib/constants.ts`

**Definition of Done:**
- [ ] All design tokens exported
- [ ] Agent accent colors defined
- [ ] Risk score colors defined
- [ ] Constants are type-safe

**Estimated Time:** 15 minutes

---

### Step 1.4: Create Utility Functions

**Tasks:**
1. Create `lib/utils.ts`
2. Implement helper functions:
   - Date formatting (medical format)
   - Confidence formatting (percentage/decimal)
   - Color utilities
   - Data transformation helpers

**Files Created:**
- `lib/utils.ts`

**Definition of Done:**
- [ ] Utility functions are pure (no side effects)
- [ ] Functions are typed
- [ ] Date formatting matches medical standards

**Estimated Time:** 20 minutes

---

## Milestone 2: Core Layout

### Step 2.1: Create Root Layout

**Tasks:**
1. Create `app/layout.tsx`
2. Set up font imports (Inter, JetBrains Mono)
3. Create context providers:
   - `AgentContext`
   - `ReportContext`
   - `LogsContext`
4. Apply global styles
5. Set dark theme background

**Files Created:**
- `app/layout.tsx`
- `app/globals.css`
- `contexts/AgentContext.tsx` (or inline in layout)
- `contexts/ReportContext.tsx`
- `contexts/LogsContext.tsx`

**Definition of Done:**
- [ ] Layout renders without errors
- [ ] Fonts load correctly
- [ ] Context providers wrap app
- [ ] Dark theme background applied
- [ ] No layout shift on load

**Estimated Time:** 30 minutes

---

### Step 2.2: Create Main Page Structure

**Tasks:**
1. Create `app/page.tsx`
2. Set up grid layout:
   - Sidebar (left, fixed width)
   - Main content area (right, flexible)
3. Placeholder components for:
   - Sidebar
   - CaseHeader
   - MainWorkspace

**Files Created:**
- `app/page.tsx`

**Definition of Done:**
- [ ] Page renders with correct layout
- [ ] Grid is responsive
- [ ] Placeholder components exist
- [ ] No console errors

**Estimated Time:** 20 minutes

---

## Milestone 3: Sidebar & Header

### Step 3.1: Build Agent Selector Sidebar

**Tasks:**
1. Create `components/layout/Sidebar.tsx`
2. Implement agent list:
   - OncoRAX (Cyan accent)
   - OncoPathology (Amber accent)
   - RAG (Violet accent)
3. Add active state highlighting
4. Implement click handlers
5. Add keyboard navigation
6. Add minimal icons (lucide-react or SVG)

**Files Created:**
- `components/layout/Sidebar.tsx`

**Definition of Done:**
- [ ] Three agents listed
- [ ] Active agent highlighted with accent color
- [ ] Clicking agent updates context
- [ ] Keyboard navigation works (Tab, Enter)
- [ ] Smooth transition on agent switch (fade)
- [ ] Professional appearance (no playful styling)

**Acceptance Criteria:**
- [ ] Active state uses agent accent color
- [ ] Hover state is subtle
- [ ] Focus ring is visible
- [ ] Icons are minimal and professional

**Estimated Time:** 45 minutes

---

### Step 3.2: Build Case Header

**Tasks:**
1. Create `components/layout/CaseHeader.tsx`
2. Display patient metadata:
   - Name
   - Age
   - Scan Type
3. Create `RiskScoreBadge` component
4. Display confidence level
5. Display timestamp (formatted)
6. Style with medical-grade appearance

**Files Created:**
- `components/layout/CaseHeader.tsx`
- `components/shared/RiskScoreBadge.tsx`

**Definition of Done:**
- [ ] All metadata displayed
- [ ] Risk score badge uses color coding (Green/Yellow/Red)
- [ ] Confidence formatted as percentage
- [ ] Timestamp in medical format
- [ ] Responsive layout
- [ ] AA contrast minimum

**Acceptance Criteria:**
- [ ] Risk score colors: LOW=green, MEDIUM=yellow, HIGH=red
- [ ] Confidence shows as "89%" or "0.89"
- [ ] Timestamp format: "2024-01-15 08:30"
- [ ] Header doesn't break on narrow screens

**Estimated Time:** 40 minutes

---

## Milestone 4: Main Workspace - Left Panel

### Step 4.1: Create Agent Chat Component

**Tasks:**
1. Create `components/agent/AgentChat.tsx`
2. Set up scrollable container
3. Add summary toggle (Doctor/Patient)
4. Create placeholder for reasoning bubbles
5. Add user input field (disabled for MVP)

**Files Created:**
- `components/agent/AgentChat.tsx`

**Definition of Done:**
- [ ] Container is scrollable
- [ ] Toggle switches between doctor/patient mode
- [ ] Toggle state persists per agent
- [ ] User input field exists (disabled)
- [ ] Layout is responsive

**Estimated Time:** 30 minutes

---

### Step 4.2: Create Reasoning Bubble Component

**Tasks:**
1. Create `components/agent/ReasoningBubble.tsx`
2. Style bubble with agent accent color
3. Add timestamp display
4. Add fade-in animation (Framer Motion)
5. Support doctor/patient text variants

**Files Created:**
- `components/agent/ReasoningBubble.tsx`

**Definition of Done:**
- [ ] Bubble uses agent accent color
- [ ] Timestamp displayed
- [ ] Fade-in animation works
- [ ] Text switches based on summary mode
- [ ] Medical terminology is accurate

**Acceptance Criteria:**
- [ ] Doctor summary: Clinical, technical language
- [ ] Patient summary: Plain language, empathetic
- [ ] Animation is subtle (no bounce)
- [ ] Bubble layout is clean

**Estimated Time:** 40 minutes

---

### Step 4.3: Integrate Reasoning Bubbles

**Tasks:**
1. Connect `AgentChat` to mock data
2. Map reasoning bubbles to `ReasoningBubble` components
3. Add stagger animation (sequential appearance)
4. Implement scroll-to-bottom on new bubbles
5. Handle empty state

**Files Modified:**
- `components/agent/AgentChat.tsx`

**Definition of Done:**
- [ ] Bubbles render from mock data
- [ ] Stagger animation works (50ms delay)
- [ ] Scroll behavior is smooth
- [ ] Empty state shows "No reasoning available"
- [ ] Bubbles update when agent changes

**Estimated Time:** 30 minutes

---

## Milestone 5: Main Workspace - Right Panel

### Step 5.1: Create Agent Report Component

**Tasks:**
1. Create `components/agent/AgentReport.tsx`
2. Set up report container
3. Create placeholder sections:
   - Findings
   - Impression
   - Differential
   - Recommendations
4. Add image overlay placeholder

**Files Created:**
- `components/agent/AgentReport.tsx`

**Definition of Done:**
- [ ] Container renders
- [ ] All sections exist (not yet expandable)
- [ ] Image placeholder shows "Image overlay"
- [ ] Layout is structured

**Estimated Time:** 25 minutes

---

### Step 5.2: Create Report Section Component

**Tasks:**
1. Create `components/agent/ReportSection.tsx`
2. Implement expandable/collapsible behavior
3. Add confidence indicator
4. Add height animation (Framer Motion)
5. Style with medical report formatting

**Files Created:**
- `components/agent/ReportSection.tsx`

**Definition of Done:**
- [ ] Section expands/collapses on click
- [ ] Height animation is smooth (200ms)
- [ ] Confidence indicator displays
- [ ] Medical formatting applied
- [ ] Keyboard accessible (Enter/Space)

**Acceptance Criteria:**
- [ ] Animation is smooth, no jank
- [ ] Confidence shows as icon + percentage
- [ ] Text uses proper medical report structure
- [ ] Sections are independent (one can be expanded, others collapsed)

**Estimated Time:** 45 minutes

---

### Step 5.3: Integrate Report Data

**Tasks:**
1. Connect `AgentReport` to mock data
2. Map report sections to data
3. Display confidence per section
4. Handle empty/partial data states
5. Update report when agent changes

**Files Modified:**
- `components/agent/AgentReport.tsx`

**Definition of Done:**
- [ ] Report displays from mock data
- [ ] All sections populated
- [ ] Confidence indicators show correct values
- [ ] Empty state handled ("Report pending")
- [ ] Report updates on agent switch

**Estimated Time:** 30 minutes

---

## Milestone 6: Main Workspace - Bottom Panel

### Step 6.1: Create Agent Logs Component

**Tasks:**
1. Create `components/agent/AgentLogs.tsx`
2. Set up terminal-style container
3. Apply monospace font (JetBrains Mono)
4. Style with dark terminal aesthetic
5. Add auto-scroll toggle

**Files Created:**
- `components/agent/AgentLogs.tsx`

**Definition of Done:**
- [ ] Container styled as terminal
- [ ] Monospace font applied
- [ ] Dark background with subtle contrast
- [ ] Auto-scroll toggle exists
- [ ] Layout is scrollable

**Estimated Time:** 25 minutes

---

### Step 6.2: Create Log Entry Component

**Tasks:**
1. Create `components/agent/LogEntry.tsx`
2. Display timestamp
3. Display agent prefix (OncoRAX:, OncoPathology:, RAG:)
4. Display log message
5. Add fade-in + slide-up animation
6. Color-code by agent

**Files Created:**
- `components/agent/LogEntry.tsx`

**Definition of Done:**
- [ ] Log entry renders correctly
- [ ] Timestamp formatted
- [ ] Agent prefix uses accent color
- [ ] Animation is subtle (fade + slide)
- [ ] Text wraps appropriately

**Estimated Time:** 30 minutes

---

### Step 6.3: Implement Log Streaming

**Tasks:**
1. Create `hooks/useMockLogs.ts`
2. Implement setInterval logic
3. Simulate log streaming (1-3 second delays)
4. Add logs to context
5. Integrate with `AgentLogs` component
6. Implement auto-scroll logic

**Files Created:**
- `hooks/useMockLogs.ts`

**Files Modified:**
- `components/agent/AgentLogs.tsx`

**Definition of Done:**
- [ ] Logs stream in sequence
- [ ] Timing is randomized (1-3 seconds)
- [ ] Auto-scroll works (enabled by default)
- [ ] Auto-scroll can be disabled
- [ ] Logs update when agent changes
- [ ] Empty state shows "Waiting for agent activity..."

**Acceptance Criteria:**
- [ ] Logs feel realistic (not too fast/slow)
- [ ] Animation is smooth (60fps)
- [ ] Auto-scroll doesn't jump
- [ ] Logs are medical and believable

**Estimated Time:** 45 minutes

---

## Milestone 7: Metrics Panel

### Step 7.1: Create Metrics Panel Container

**Tasks:**
1. Create `components/metrics/MetricsPanel.tsx`
2. Set up responsive grid layout
3. Create placeholders for three charts:
   - Accuracy Chart
   - Confidence Gauge
   - Response Time Chart

**Files Created:**
- `components/metrics/MetricsPanel.tsx`

**Definition of Done:**
- [ ] Container renders
- [ ] Grid layout is responsive
- [ ] Placeholders exist for all charts
- [ ] Layout doesn't break on resize

**Estimated Time:** 20 minutes

---

### Step 7.2: Create Accuracy Chart

**Tasks:**
1. Create `components/metrics/AccuracyChart.tsx`
2. Use Recharts LineChart
3. Display 30-day accuracy trend
4. Use agent accent color
5. Add axis labels and tooltip

**Files Created:**
- `components/metrics/AccuracyChart.tsx`

**Definition of Done:**
- [ ] Chart renders with Recharts
- [ ] Data from mock metrics
- [ ] Line uses agent accent color
- [ ] Tooltip shows on hover
- [ ] Chart is responsive

**Acceptance Criteria:**
- [ ] Chart updates when agent changes
- [ ] Data is realistic (80-95% range)
- [ ] Labels are clear
- [ ] No console errors from Recharts

**Estimated Time:** 40 minutes

---

### Step 7.3: Create Confidence Gauge

**Tasks:**
1. Create `components/metrics/ConfidenceGauge.tsx`
2. Use Recharts RadialBar or custom gauge
3. Display retrieval confidence score
4. Color-code (green/yellow/red based on value)
5. Show percentage

**Files Created:**
- `components/metrics/ConfidenceGauge.tsx`

**Definition of Done:**
- [ ] Gauge renders
- [ ] Confidence score displayed
- [ ] Color coding works (green >0.8, yellow 0.6-0.8, red <0.6)
- [ ] Percentage formatted correctly
- [ ] Updates when agent changes

**Estimated Time:** 40 minutes

---

### Step 7.4: Create Response Time Chart

**Tasks:**
1. Create `components/metrics/ResponseTimeChart.tsx`
2. Use Recharts BarChart or LineChart
3. Display response time data
4. Format as milliseconds
5. Use agent accent color

**Files Created:**
- `components/metrics/ResponseTimeChart.tsx`

**Definition of Done:**
- [ ] Chart renders
- [ ] Data from mock metrics
- [ ] Time formatted as "XXX ms"
- [ ] Chart uses agent accent color
- [ ] Responsive layout

**Estimated Time:** 35 minutes

---

## Milestone 8: Agent Collaboration Timeline

### Step 8.1: Create Timeline Component

**Tasks:**
1. Create `components/agent/AgentTimeline.tsx`
2. Set up horizontal timeline layout
3. Create timeline node component
4. Style with agent accent colors
5. Add status indicators (pending/active/completed)

**Files Created:**
- `components/agent/AgentTimeline.tsx`
- `components/agent/TimelineNode.tsx`

**Definition of Done:**
- [ ] Timeline renders horizontally
- [ ] Nodes display agent names
- [ ] Status indicators work
- [ ] Agent accent colors applied
- [ ] Layout is responsive

**Estimated Time:** 40 minutes

---

### Step 8.2: Add Timeline Animations

**Tasks:**
1. Implement sequential node appearance
2. Add animated transitions between agents
3. Show causal sequencing (arrows/connectors)
4. Animate status changes

**Files Modified:**
- `components/agent/AgentTimeline.tsx`
- `components/agent/TimelineNode.tsx`

**Definition of Done:**
- [ ] Nodes appear sequentially (100ms delay)
- [ ] Transitions are smooth (no bounce)
- [ ] Connectors show agent sequence
- [ ] Status changes animate
- [ ] Timeline updates when agent changes

**Acceptance Criteria:**
- [ ] Animation is subtle and professional
- [ ] Sequence is clear (OncoRAX → RAG → OncoPathology)
- [ ] No jank or stuttering

**Estimated Time:** 45 minutes

---

## Milestone 9: Integration & Polish

### Step 9.1: Integrate All Components

**Tasks:**
1. Ensure all components connect to mock data
2. Verify agent switching updates all panels
3. Test state persistence
4. Fix any data flow issues

**Files Modified:**
- All component files

**Definition of Done:**
- [ ] Agent switch updates: Report, Logs, Metrics, Timeline
- [ ] Summary toggle persists per agent
- [ ] All data flows correctly
- [ ] No broken references

**Estimated Time:** 30 minutes

---

### Step 9.2: Add Framer Motion Polish

**Tasks:**
1. Review all animations
2. Ensure consistency (fade durations, delays)
3. Add page transition (fade in on load)
4. Polish hover states
5. Remove any bounce/elastic effects

**Files Modified:**
- All animated components

**Definition of Done:**
- [ ] All animations are subtle (no bounce)
- [ ] Durations are consistent (200-300ms)
- [ ] Page loads with fade-in
- [ ] Hover states are professional
- [ ] No performance issues (60fps)

**Estimated Time:** 45 minutes

---

### Step 9.3: Final UI Refinement

**Tasks:**
1. Review spacing (8px grid)
2. Verify color contrast (AA minimum)
3. Check typography hierarchy
4. Ensure consistent border radius
5. Review responsive breakpoints
6. Fix any visual inconsistencies

**Files Modified:**
- All component files
- `app/globals.css`

**Definition of Done:**
- [ ] Spacing is consistent (8px grid)
- [ ] All text meets AA contrast
- [ ] Typography hierarchy is clear
- [ ] Border radius is consistent (2xl for cards)
- [ ] Responsive design works
- [ ] UI feels premium and medical-grade

**Acceptance Criteria:**
- [ ] No visual inconsistencies
- [ ] Colors match design system
- [ ] Text is readable
- [ ] Layout doesn't break on resize
- [ ] Overall feel is professional, not prototype-like

**Estimated Time:** 60 minutes

---

### Step 9.4: Error Handling & Edge Cases

**Tasks:**
1. Implement empty states for all components
2. Handle missing data gracefully
3. Add error boundaries (if needed)
4. Test edge cases:
   - No patient data
   - Empty report
   - No logs
   - Invalid risk score
   - Missing confidence

**Files Created/Modified:**
- `components/shared/EmptyState.tsx`
- `components/shared/ErrorState.tsx`
- All component files

**Definition of Done:**
- [ ] All empty states implemented
- [ ] Error states handled gracefully
- [ ] No crashes on invalid data
- [ ] Edge cases tested and working

**Estimated Time:** 40 minutes

---

### Step 9.5: Accessibility Audit

**Tasks:**
1. Add ARIA labels where needed
2. Ensure keyboard navigation works
3. Verify focus rings are visible
4. Test with screen reader (if possible)
5. Check color contrast with tool

**Files Modified:**
- All component files

**Definition of Done:**
- [ ] ARIA labels added
- [ ] Keyboard navigation works
- [ ] Focus rings are visible
- [ ] Color contrast meets AA
- [ ] Semantic HTML used

**Estimated Time:** 30 minutes

---

## Milestone 10: Final Validation

### Step 10.1: Code Quality Check

**Tasks:**
1. Run TypeScript compiler (no errors)
2. Check for `any` types (remove if found)
3. Verify all imports are used
4. Remove console.logs (keep console.error if needed)
5. Review component structure

**Definition of Done:**
- [ ] TypeScript strict mode: no errors
- [ ] No `any` types
- [ ] No unused imports
- [ ] Code is clean and organized

**Estimated Time:** 20 minutes

---

### Step 10.2: Acceptance Criteria Verification

**Tasks:**
1. Review PRD.md acceptance criteria
2. Test each feature manually
3. Verify all checkboxes are met
4. Document any deviations (if any)

**Definition of Done:**
- [ ] All PRD acceptance criteria met
- [ ] Features work as specified
- [ ] No critical bugs
- [ ] UI matches design requirements

**Estimated Time:** 30 minutes

---

### Step 10.3: Performance Check

**Tasks:**
1. Test initial load time (< 2s)
2. Test agent switch time (< 300ms)
3. Check log streaming performance (60fps)
4. Verify chart rendering (< 500ms)
5. Check bundle size (if possible)

**Definition of Done:**
- [ ] Performance targets met
- [ ] No jank or stuttering
- [ ] Smooth animations
- [ ] Fast interactions

**Estimated Time:** 20 minutes

---

## Agent Execution Script for Cursor

Use this script to guide implementation in Cursor:

```
Step 1: Create mock data (lib/mockData.ts)
  → 3 patients, 2 reports per agent, 10+ reasoning bubbles, 10+ logs, metrics, timelines

Step 2: Create layout (app/layout.tsx, app/page.tsx)
  → Root layout with fonts, contexts, dark theme
  → Main page with grid layout

Step 3: Build sidebar (components/layout/Sidebar.tsx)
  → Agent selector with active state, keyboard nav, icons

Step 4: Build header (components/layout/CaseHeader.tsx)
  → Patient metadata, risk score badge, confidence, timestamp

Step 5: Build chat panel (components/agent/AgentChat.tsx, ReasoningBubble.tsx)
  → Conversational interface, reasoning bubbles, summary toggle

Step 6: Build report panel (components/agent/AgentReport.tsx, ReportSection.tsx)
  → Structured report, expandable sections, confidence indicators

Step 7: Build logs (components/agent/AgentLogs.tsx, LogEntry.tsx, hooks/useMockLogs.ts)
  → Terminal-style log stream, auto-scroll, streaming simulation

Step 8: Build metrics (components/metrics/*)
  → Accuracy chart, confidence gauge, response time chart

Step 9: Add motion polish (Framer Motion)
  → Fade animations, stagger effects, smooth transitions

Step 10: Final UI refinement
  → Spacing, contrast, typography, responsive design, edge cases
```

---

## Definition of Done (Overall)

The project is complete when:

1. ✅ All three documentation files exist (PRD, SPEC, PLAN)
2. ✅ Next.js project initialized with all dependencies
3. ✅ Mock data structure created with realistic clinical data
4. ✅ All five major features implemented:
   - Sidebar navigation
   - Case header
   - Main workspace (3 panels)
   - Metrics panel
   - Agent collaboration timeline
5. ✅ Dark clinical theme applied consistently
6. ✅ All edge cases handled gracefully
7. ✅ Accessibility requirements met (AA contrast, keyboard nav)
8. ✅ No console errors or warnings
9. ✅ TypeScript strict mode: no errors
10. ✅ UI feels production-grade, not prototype-like
11. ✅ All PRD acceptance criteria met
12. ✅ Performance targets met
13. ✅ Code is clean and organized

---

## Estimated Total Time

**Foundation:** 2 hours  
**Core Layout:** 1.5 hours  
**Sidebar & Header:** 1.5 hours  
**Left Panel:** 2 hours  
**Right Panel:** 2 hours  
**Bottom Panel:** 2 hours  
**Metrics:** 2.5 hours  
**Timeline:** 1.5 hours  
**Integration & Polish:** 4 hours  
**Final Validation:** 1.5 hours  

**Total:** ~20 hours

---

## Risk Mitigation

### Potential Issues

1. **Recharts Performance:** If charts are slow, optimize imports (import specific charts only)
2. **Framer Motion Bundle Size:** Use `framer-motion` efficiently, avoid heavy animations
3. **Mock Data Complexity:** Keep data structure simple, use TypeScript for safety
4. **State Management:** Start with Context, migrate to Zustand if needed later

### Contingency Plans

- If shadcn/ui setup is complex, use basic Radix UI components directly
- If Recharts is problematic, use simple SVG charts
- If animations cause performance issues, reduce animation complexity

---

**Document Status:** ✅ Complete  
**Next Step:** Begin implementation starting with Milestone 0


