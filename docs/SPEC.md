# Technical Specification: MedAgent Command Center

## Frontend Architecture

### Technology Stack

**Core Framework:**
- Next.js 14+ (App Router)
- React 18+
- TypeScript 5+ (strict mode)

**Styling:**
- TailwindCSS 3+
- shadcn/ui components
- CSS Modules (if needed for complex animations)

**Data Visualization:**
- Recharts 2+ (line charts, bar charts, gauges)

**Animation:**
- Framer Motion 10+ (subtle fades only)

**Fonts:**
- Inter (Google Fonts) - headings and body
- JetBrains Mono (Google Fonts) - logs and monospace

**Build & Deployment:**
- Vercel-ready configuration
- TypeScript strict mode
- ESLint + Prettier (optional but recommended)

---

## Folder Structure

```
frontend/
├── app/                          # Next.js App Router
│   ├── layout.tsx                # Root layout with providers
│   ├── page.tsx                  # Main dashboard page
│   └── globals.css               # Global styles + Tailwind
│
├── components/                    # React components
│   ├── ui/                       # shadcn/ui components
│   │   ├── button.tsx
│   │   ├── card.tsx
│   │   ├── badge.tsx
│   │   ├── toggle.tsx
│   │   └── ...
│   │
│   ├── layout/                   # Layout components
│   │   ├── Sidebar.tsx           # Agent selector sidebar
│   │   ├── CaseHeader.tsx        # Patient metadata header
│   │   └── MainWorkspace.tsx     # Three-panel workspace
│   │
│   ├── agent/                    # Agent-specific components
│   │   ├── AgentChat.tsx         # Left panel: conversational interface
│   │   ├── AgentReport.tsx       # Right panel: structured report
│   │   ├── AgentLogs.tsx         # Bottom panel: log stream
│   │   ├── AgentTimeline.tsx     # Collaboration timeline
│   │   └── ReasoningBubble.tsx   # Individual reasoning message
│   │
│   ├── metrics/                  # Metrics components
│   │   ├── MetricsPanel.tsx      # Main metrics container
│   │   ├── AccuracyChart.tsx     # Agent accuracy trend
│   │   ├── ConfidenceGauge.tsx   # Retrieval confidence
│   │   └── ResponseTimeChart.tsx # Response time visualization
│   │
│   └── shared/                   # Shared utilities
│       ├── LoadingState.tsx      # Loading placeholder
│       ├── EmptyState.tsx        # Empty state component
│       └── ErrorState.tsx        # Error state component
│
├── lib/                          # Utilities and data
│   ├── mockData.ts               # ALL mocked data (single source)
│   ├── types.ts                  # TypeScript type definitions
│   ├── utils.ts                  # Helper functions
│   └── constants.ts              # Design system constants
│
├── hooks/                        # Custom React hooks
│   ├── useAgent.ts               # Agent selection logic
│   ├── useMockLogs.ts            # Log streaming simulation
│   └── useReport.ts              # Report data management
│
├── styles/                       # Additional styles (if needed)
│   └── animations.css            # Custom animation keyframes
│
├── public/                       # Static assets
│   └── (empty for MVP)
│
├── docs/                         # Documentation
│   ├── PRD.md
│   ├── SPEC.md
│   └── PLAN.md
│
├── package.json
├── tsconfig.json
├── tailwind.config.ts
├── next.config.js
└── README.md
```

---

## Component Tree

```
App (page.tsx)
├── RootLayout
│   ├── Sidebar
│   │   ├── AgentSelector
│   │   │   ├── AgentItem (OncoRAX)
│   │   │   ├── AgentItem (OncoPathology)
│   │   │   └── AgentItem (RAG)
│   │   └── (minimal icons)
│   │
│   ├── CaseHeader
│   │   ├── PatientInfo
│   │   ├── RiskScoreBadge
│   │   ├── ConfidenceIndicator
│   │   └── Timestamp
│   │
│   └── MainWorkspace
│       ├── LeftPanel (AgentChat)
│       │   ├── SummaryToggle (Doctor/Patient)
│       │   ├── ReasoningBubble[]
│       │   └── UserInput (disabled for MVP)
│       │
│       ├── RightPanel (AgentReport)
│       │   ├── ReportSection (Findings)
│       │   ├── ReportSection (Impression)
│       │   ├── ReportSection (Differential)
│       │   ├── ReportSection (Recommendations)
│       │   ├── ImageOverlayPlaceholder
│       │   └── ConfidenceIndicator[]
│       │
│       ├── BottomPanel (AgentLogs)
│       │   ├── LogEntry[]
│       │   └── AutoScrollToggle
│       │
│       ├── MetricsPanel
│       │   ├── AccuracyChart
│       │   ├── ConfidenceGauge
│       │   └── ResponseTimeChart
│       │
│       └── AgentTimeline
│           ├── TimelineNode (OncoRAX)
│           ├── TimelineNode (OncoPathology)
│           └── TimelineNode (RAG)
```

---

## State Management Approach

### Strategy: React Context + useState (No Redux/Zustand)

**Rationale:**
- MVP scope is manageable with Context
- No complex state synchronization needed
- Simpler mental model for team
- Can migrate to Zustand later if needed

### Context Providers

```typescript
// Context structure
AgentContext
  - selectedAgent: 'OncoRAX' | 'OncoPathology' | 'rag'
  - setSelectedAgent: (agent) => void

ReportContext
  - currentReport: Report | null
  - summaryMode: 'doctor' | 'patient'
  - setSummaryMode: (mode) => void

LogsContext
  - logs: LogEntry[]
  - addLog: (log) => void
  - clearLogs: () => void
```

### Local State (useState)

- Component-specific UI state (expanded/collapsed sections)
- Animation states (Framer Motion handles internally)
- Form inputs (if any)

---

## Mock Data Schema

### Type Definitions (lib/types.ts)

```typescript
// Agent types
type AgentType = 'OncoRAX' | 'OncoPathology' | 'rag';

// Patient data
interface Patient {
  id: string;
  name: string;
  age: number;
  scanType: string;
  riskScore: 'LOW' | 'MEDIUM' | 'HIGH';
  timestamp: string; // ISO 8601
  confidence: number; // 0.00 - 1.00
}

// Report data
interface Report {
  id: string;
  agent: AgentType;
  findings: string;
  impression: string;
  differential: string[];
  recommendations: string;
  confidence: {
    findings: number;
    impression: number;
    differential: number;
    recommendations: number;
  };
  doctorSummary: string;
  patientSummary: string;
}

// Reasoning bubble
interface ReasoningBubble {
  id: string;
  agent: AgentType;
  message: string;
  timestamp: string;
  type: 'analysis' | 'retrieval' | 'annotation' | 'reasoning';
}

// Log entry
interface LogEntry {
  id: string;
  agent: AgentType;
  message: string;
  timestamp: string;
  level: 'info' | 'warning' | 'error';
}

// Metrics
interface Metrics {
  agent: AgentType;
  accuracy: {
    date: string;
    value: number;
  }[];
  retrievalConfidence: number;
  responseTime: {
    date: string;
    value: number; // milliseconds
  }[];
}

// Timeline
interface TimelineNode {
  agent: AgentType;
  timestamp: string;
  status: 'pending' | 'active' | 'completed';
  output?: string;
}
```

### Mock Data Structure (lib/mockData.ts)

```typescript
export const mockPatients: Patient[] = [
  {
    id: 'p1',
    name: 'John D.',
    age: 67,
    scanType: 'Chest X-Ray',
    riskScore: 'HIGH',
    timestamp: '2024-01-15T08:30:00Z',
    confidence: 0.89
  },
  // ... 2 more patients
];

export const mockReports: Record<AgentType, Report[]> = {
  OncoRAX: [/* 2 radiology reports */],
  OncoPathology: [/* 2 pathology reports */],
  rag: [/* 2 retrieval summaries */]
};

export const mockReasoning: Record<AgentType, ReasoningBubble[]> = {
  OncoRAX: [/* 5-10 reasoning bubbles */],
  OncoPathology: [/* 5-10 reasoning bubbles */],
  rag: [/* 5-10 reasoning bubbles */]
};

export const mockLogs: Record<AgentType, LogEntry[]> = {
  OncoRAX: [/* 10+ log entries */],
  OncoPathology: [/* 10+ log entries */],
  rag: [/* 10+ log entries */]
};

export const mockMetrics: Record<AgentType, Metrics> = {
  OncoRAX: {/* accuracy, confidence, responseTime */},
  OncoPathology: {/* accuracy, confidence, responseTime */},
  rag: {/* accuracy, confidence, responseTime */}
};

export const mockTimelines: Record<AgentType, TimelineNode[]> = {
  OncoRAX: [/* timeline nodes */],
  OncoPathology: [/* timeline nodes */],
  rag: [/* timeline nodes */]
};
```

---

## UI State Machine Design

### Agent Selection State

```
Initial State: 'OncoRAX'
  ↓
User clicks 'OncoPathology'
  ↓
Transition: fade out OncoRAX → fade in OncoPathology (300ms)
  ↓
State: 'OncoPathology'
  ↓
Update: Report, Logs, Metrics, Timeline
```

### Summary Toggle State

```
Initial: 'doctor'
  ↓
User toggles
  ↓
Transition: fade (200ms)
  ↓
State: 'patient'
  ↓
Update: Reasoning bubbles text
```

### Report Section State

```
Initial: All collapsed
  ↓
User clicks "Findings"
  ↓
Transition: height animation (200ms)
  ↓
State: Findings expanded
  ↓
Other sections remain independent
```

### Log Stream State

```
Initial: Empty array
  ↓
Component mounts
  ↓
Simulate log streaming (setInterval)
  ↓
Add log every 1-3 seconds (randomized)
  ↓
Auto-scroll enabled by default
  ↓
User can disable auto-scroll
```

---

## Animation Strategy

### Framer Motion Principles

**Allowed Animations:**
- `fadeIn`: opacity 0 → 1 (200-300ms)
- `slideUp`: translateY(10px) → 0 (200ms)
- `stagger`: Sequential appearance (50ms delay)

**Forbidden Animations:**
- Bounce effects
- Elastic transitions
- Rotations
- Scale animations (except subtle hover: 1.0 → 1.02)

### Animation Patterns

```typescript
// Fade in
const fadeIn = {
  initial: { opacity: 0 },
  animate: { opacity: 1 },
  transition: { duration: 0.3 }
};

// Stagger children
const staggerContainer = {
  initial: { opacity: 0 },
  animate: { opacity: 1 },
  transition: { staggerChildren: 0.05 }
};

// Slide up
const slideUp = {
  initial: { opacity: 0, y: 10 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.2 }
};
```

### Component-Specific Animations

- **Sidebar:** Fade in on mount
- **Agent Switch:** Fade out old → fade in new (300ms)
- **Reasoning Bubbles:** Stagger fade-in (50ms delay)
- **Log Entries:** Slide up + fade (200ms)
- **Report Sections:** Height animation on expand
- **Timeline:** Sequential node appearance (100ms delay)

---

## Design System Constraints

### Color Palette

```typescript
// Backgrounds
const backgrounds = {
  primary: '#0F172A',    // slate-900
  secondary: '#1E293B',  // slate-800
  card: '#1E293B',       // slate-800
  hover: '#334155',      // slate-700
};

// Agent Accents
const accents = {
  OncoRAX: '#06B6D4',     // cyan-500
  OncoPathology: '#F59E0B',    // amber-500
  rag: '#8B5CF6',        // violet-500
};

// Text
const text = {
  primary: '#F1F5F9',    // slate-100
  secondary: '#CBD5E1',  // slate-300
  muted: '#94A3B8',      // slate-400
};

// Risk Scores
const risk = {
  low: '#10B981',        // emerald-500
  medium: '#F59E0B',     // amber-500
  high: '#EF4444',       // red-500
};
```

### Typography Scale

```typescript
const typography = {
  h1: 'text-3xl font-semibold',      // 30px
  h2: 'text-2xl font-semibold',      // 24px
  h3: 'text-xl font-medium',          // 20px
  body: 'text-base',                  // 16px
  small: 'text-sm',                   // 14px
  mono: 'font-mono text-sm',          // JetBrains Mono
};
```

### Spacing System

```typescript
// 8px grid system
const spacing = {
  xs: '0.5rem',   // 8px
  sm: '1rem',     // 16px
  md: '1.5rem',   // 24px
  lg: '2rem',     // 32px
  xl: '3rem',     // 48px
};
```

### Border Radius

```typescript
const radius = {
  sm: '0.5rem',   // 8px
  md: '1rem',     // 16px
  lg: '1.5rem',   // 24px
  xl: '2rem',     // 32px (2xl)
};
```

### Shadows

```typescript
const shadows = {
  sm: 'shadow-sm',      // Subtle
  md: 'shadow-md',      // Medium
  lg: 'shadow-lg',      // Large (use sparingly)
  // NO glow effects
};
```

---

## File-Level Breakdown

### app/layout.tsx
- Root HTML structure
- Font imports (Inter, JetBrains Mono)
- Context providers
- Global styles

### app/page.tsx
- Main dashboard page
- Composes: Sidebar, CaseHeader, MainWorkspace
- Agent context consumption

### components/layout/Sidebar.tsx
- Agent selector list
- Active state highlighting
- Keyboard navigation
- Agent icons (minimal SVG or emoji)

### components/layout/CaseHeader.tsx
- Patient metadata display
- Risk score badge
- Confidence indicator
- Timestamp formatting

### components/layout/MainWorkspace.tsx
- Three-panel grid layout
- Responsive breakpoints
- Panel sizing logic

### components/agent/AgentChat.tsx
- Reasoning bubble container
- Summary toggle (Doctor/Patient)
- Scrollable conversation area
- User input field (disabled)

### components/agent/ReasoningBubble.tsx
- Individual message bubble
- Agent-specific styling (accent color)
- Timestamp display
- Fade-in animation

### components/agent/AgentReport.tsx
- Report section container
- Expandable sections
- Confidence indicators
- Image overlay placeholder

### components/agent/AgentLogs.tsx
- Log stream container
- Auto-scroll logic
- Monospace font styling
- Terminal aesthetic

### components/agent/AgentTimeline.tsx
- Horizontal timeline layout
- Agent node components
- Animated transitions
- Sequence visualization

### components/metrics/MetricsPanel.tsx
- Chart container
- Responsive grid
- Agent-specific data binding

### components/metrics/AccuracyChart.tsx
- Recharts LineChart
- 30-day trend data
- Agent accent color

### components/metrics/ConfidenceGauge.tsx
- Recharts RadialBar or custom gauge
- Confidence score display
- Color coding (green/yellow/red)

### components/metrics/ResponseTimeChart.tsx
- Recharts BarChart or LineChart
- Response time data
- Millisecond formatting

### lib/mockData.ts
- **SINGLE SOURCE OF TRUTH** for all mocked data
- Realistic clinical data
- Type-safe exports

### lib/types.ts
- TypeScript interfaces
- Type exports
- Type guards (if needed)

### lib/utils.ts
- Helper functions
- Date formatting
- Data transformation
- Color utilities

### lib/constants.ts
- Design system constants
- Agent configurations
- Color mappings

### hooks/useAgent.ts
- Agent selection logic
- Current agent state
- Agent data getters

### hooks/useMockLogs.ts
- Log streaming simulation
- setInterval logic
- Auto-scroll management

### hooks/useReport.ts
- Report data management
- Summary mode toggle
- Report section expansion

---

## Performance Considerations

### Code Splitting
- Next.js automatic code splitting (App Router)
- Dynamic imports for heavy components (if needed)

### Optimization
- React.memo for expensive components
- useMemo for computed values
- useCallback for event handlers
- Virtual scrolling for large log lists (future)

### Bundle Size
- Tree-shaking enabled
- No unused dependencies
- Optimize Recharts imports (import specific charts)

---

## Accessibility Requirements

### Semantic HTML
- Use `<nav>` for sidebar
- Use `<main>` for workspace
- Use `<header>` for case header
- Use `<section>` for panels
- Use `<article>` for reports

### ARIA Labels
- Agent selector: `aria-label="Select agent"`
- Toggle: `aria-label="Toggle summary mode"`
- Report sections: `aria-expanded`, `aria-controls`
- Logs: `aria-live="polite"`

### Keyboard Navigation
- Tab order: Sidebar → Header → Workspace
- Enter/Space: Activate buttons, toggles
- Arrow keys: Navigate agent list (future enhancement)

### Focus Management
- Visible focus rings (Tailwind focus:ring)
- Focus trap in modals (if any)
- Focus restoration on agent switch

---

## Testing Strategy (Future)

*Note: Not in MVP scope, but design for testability.*

- Component unit tests (React Testing Library)
- Integration tests for agent switching
- Visual regression tests (Playwright)
- Accessibility tests (axe-core)

---

## Deployment Configuration

### Vercel Configuration

```json
// vercel.json (if needed)
{
  "buildCommand": "npm run build",
  "outputDirectory": ".next",
  "framework": "nextjs"
}
```

### Environment Variables

*None required for MVP (all mocked data)*

### Build Optimization

- Next.js Image optimization (if images added later)
- Font optimization (next/font)
- CSS optimization (Tailwind purge)

---

**Document Status:** ✅ Complete  
**Next Step:** Review PLAN.md for implementation sequence


