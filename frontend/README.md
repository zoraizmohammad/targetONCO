# MedAgent Command Center - Frontend

Production-grade medical multi-agent dashboard frontend built with Next.js, TypeScript, and TailwindCSS.

## Overview

This is a complete frontend implementation of the MedAgent Command Center, a clinical dashboard that orchestrates three specialized medical AI agents:

- **OncoRAX**: X-ray analysis and radiology reporting
- **OncoPathology**: Cell annotation and pathology analysis  
- **RAG Agent**: Historical retrieval and context-aware reasoning

## Tech Stack

- **Framework**: Next.js 14+ (App Router)
- **Language**: TypeScript (strict mode)
- **Styling**: TailwindCSS
- **Components**: Custom components (shadcn/ui style)
- **Charts**: Recharts
- **Animation**: Framer Motion
- **Fonts**: Inter (headings), JetBrains Mono (logs)

## Getting Started

### Prerequisites

- Node.js 18+ 
- npm or yarn

### Installation

```bash
cd frontend
npm install
```

### Development

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

### Build

```bash
npm run build
npm start
```

## Project Structure

```
frontend/
├── app/                    # Next.js App Router
│   ├── layout.tsx          # Root layout with providers
│   ├── page.tsx           # Main dashboard page
│   └── globals.css        # Global styles
├── components/
│   ├── ui/                # Base UI components
│   ├── layout/            # Layout components (Sidebar, Header, Workspace)
│   ├── agent/             # Agent-specific components
│   ├── metrics/           # Metrics and charts
│   └── shared/            # Shared utilities
├── contexts/              # React Context providers
├── lib/
│   ├── mockData.ts        # ALL mocked data (single source)
│   ├── types.ts           # TypeScript type definitions
│   ├── constants.ts       # Design system constants
│   └── utils.ts           # Helper functions
└── docs/                  # Documentation (PRD, SPEC, PLAN)
```

## Key Features

- **Agent Selection**: Switch between OncoRAX, OncoPathology, and RAG agents
- **Case Header**: Patient metadata, risk scores, confidence indicators
- **Agent Reasoning**: Conversational interface with reasoning bubbles
- **Structured Reports**: Expandable medical report sections
- **Live Logs**: Terminal-style agent activity stream
- **Metrics Dashboard**: Accuracy trends, confidence gauges, response times
- **Collaboration Timeline**: Visual agent execution sequence

## Mock Data

All data is mocked and lives in `lib/mockData.ts`. This includes:

- 3 patients
- 2 reports per agent (6 total)
- 10+ reasoning bubbles per agent
- 10+ log entries per agent
- 30-day time-series metrics
- Agent collaboration timelines

## Design System

- **Theme**: Dark clinical (slate-900 background)
- **Accent Colors**: 
  - OncoRAX: Cyan (#06B6D4)
  - OncoPathology: Amber (#F59E0B)
  - RAG: Violet (#8B5CF6)
- **Risk Scores**: Green (LOW), Yellow (MEDIUM), Red (HIGH)
- **Typography**: Inter for UI, JetBrains Mono for logs
- **Spacing**: 8px grid system
- **Border Radius**: 2xl (32px) for cards

## Documentation

See `/docs` for complete specifications:

- `PRD.md`: Product Requirements Document
- `SPEC.md`: Technical Specification
- `PLAN.md`: Implementation Plan

## Development Guidelines

- Follow TypeScript strict mode (no `any` types)
- Use mocked data only (no API calls)
- Maintain medical-grade terminology accuracy
- Keep animations subtle (no bounce effects)
- Ensure AA contrast minimum for accessibility
- Follow 8px grid spacing system

## Deployment

This project is Vercel-ready. Deploy with:

```bash
vercel
```

## License

Proprietary - Internal use only


