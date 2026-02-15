/**
 * Landing page with pipeline selection, file upload, and run trigger.
 *
 * Background shifts per selection:
 *   - Nothing selected → white/light neutral
 *   - OncoRAX           → deep blue (matches OncoRAX tab accent)
 *   - OncoPathology          → deep purple (matches OncoPathology tab accent)
 */

import { useState, useRef, useCallback, useMemo } from "react";
import type { PipelineId } from "../types";

interface Props {
  onEnter: (pipeline: PipelineId, files: File[]) => void;
  onViewPast?: (pipeline: PipelineId) => void;
}

/* ── Per-pipeline color tokens ────────────────────────── */

interface ThemeColors {
  /** Card selected bg */ cardBg: string;
  /** Card selected border */ cardBorder: string;
  /** Card selected shadow */ cardShadow: string;
  /** Icon container bg when selected */ iconBg: string;
  /** Icon color when selected */ iconColor: string;
  /** Check mark color */ checkColor: string;
  /** Accent text (desc, hints) */ textMuted: string;
  /** Accent text softer */ textSoft: string;
  /** Accent text softest */ textSoftest: string;
  /** Upload border */ uploadBorder: string;
  /** Upload border hover */ uploadBorderHover: string;
  /** Upload icon */ uploadIcon: string;
  /** Upload icon hover */ uploadIconHover: string;
  /** File list border */ fileBorder: string;
  /** File icon */ fileIcon: string;
  /** File size dim */ fileDim: string;
  /** Run button active */ runBg: string;
  /** Run button hover */ runBgHover: string;
  /** Run shadow */ runShadow: string;
  /** Run shadow hover */ runShadowHover: string;
  /** Title accent */ titleAccent: string;
  /** Subtitle text */ subtitle: string;
  /** "Select a pipeline" label */ sectionLabel: string;
  /** Tagline */ tagline: string;
  /** Logo bg */ logoBg: string;
  /** Logo border */ logoBorder: string;
  /** Logo icon color */ logoIcon: string;
}

/** Neutral (nothing selected) — white text on dark greyscale */
const NEUTRAL: ThemeColors = {
  cardBg: "bg-white/[0.06]",
  cardBorder: "border-white/10",
  cardShadow: "",
  iconBg: "bg-white/[0.08]",
  iconColor: "text-white/50",
  checkColor: "text-white/70",
  textMuted: "text-white/40",
  textSoft: "text-white/30",
  textSoftest: "text-white/20",
  uploadBorder: "border-white/15",
  uploadBorderHover: "hover:border-white/25",
  uploadIcon: "text-white/30",
  uploadIconHover: "group-hover:text-white/50",
  fileBorder: "border-white/15",
  fileIcon: "text-white/35",
  fileDim: "text-white/25",
  runBg: "bg-gradient-to-r from-gray-500 to-gray-600",
  runBgHover: "hover:from-gray-400 hover:to-gray-500",
  runShadow: "shadow-[0_0_40px_rgba(150,150,170,0.1)]",
  runShadowHover: "hover:shadow-[0_0_60px_rgba(150,150,170,0.2)]",
  titleAccent: "text-gray-400",
  subtitle: "text-white/40",
  sectionLabel: "text-white/30",
  tagline: "text-white/20",
  logoBg: "bg-white/[0.06]",
  logoBorder: "border-white/[0.08]",
  logoIcon: "text-gray-400",
};

/** OncoRAX selected — white text on deep blue */
const OncoRAX: ThemeColors = {
  cardBg: "bg-white/15",
  cardBorder: "border-blue-400/50",
  cardShadow: "shadow-[0_0_30px_rgba(37,99,235,0.2)]",
  iconBg: "bg-blue-500/30",
  iconColor: "text-blue-300",
  checkColor: "text-blue-300",
  textMuted: "text-blue-200/50",
  textSoft: "text-blue-300/40",
  textSoftest: "text-blue-300/30",
  uploadBorder: "border-blue-400/30",
  uploadBorderHover: "hover:border-blue-400/50",
  uploadIcon: "text-blue-300/50",
  uploadIconHover: "group-hover:text-blue-300/80",
  fileBorder: "border-blue-400/30",
  fileIcon: "text-blue-300/50",
  fileDim: "text-blue-300/30",
  runBg: "bg-gradient-to-r from-blue-600 to-blue-500",
  runBgHover: "hover:from-blue-500 hover:to-blue-400",
  runShadow: "shadow-[0_0_40px_rgba(37,99,235,0.3)]",
  runShadowHover: "hover:shadow-[0_0_60px_rgba(37,99,235,0.5)]",
  titleAccent: "text-blue-300",
  subtitle: "text-blue-200/60",
  sectionLabel: "text-blue-200/40",
  tagline: "text-blue-300/30",
  logoBg: "bg-white/10",
  logoBorder: "border-white/10",
  logoIcon: "text-blue-300",
};

/** OncoPathology selected — white text on deep purple */
const OncoPathology: ThemeColors = {
  cardBg: "bg-white/15",
  cardBorder: "border-purple-400/50",
  cardShadow: "shadow-[0_0_30px_rgba(139,92,246,0.2)]",
  iconBg: "bg-purple-500/30",
  iconColor: "text-purple-300",
  checkColor: "text-purple-300",
  textMuted: "text-purple-200/50",
  textSoft: "text-purple-300/40",
  textSoftest: "text-purple-300/30",
  uploadBorder: "border-purple-400/30",
  uploadBorderHover: "hover:border-purple-400/50",
  uploadIcon: "text-purple-300/50",
  uploadIconHover: "group-hover:text-purple-300/80",
  fileBorder: "border-purple-400/30",
  fileIcon: "text-purple-300/50",
  fileDim: "text-purple-300/30",
  runBg: "bg-gradient-to-r from-purple-600 to-violet-500",
  runBgHover: "hover:from-purple-500 hover:to-violet-400",
  runShadow: "shadow-[0_0_40px_rgba(139,92,246,0.3)]",
  runShadowHover: "hover:shadow-[0_0_60px_rgba(139,92,246,0.5)]",
  titleAccent: "text-purple-300",
  subtitle: "text-purple-200/60",
  sectionLabel: "text-purple-200/40",
  tagline: "text-purple-300/30",
  logoBg: "bg-white/10",
  logoBorder: "border-white/10",
  logoIcon: "text-purple-300",
};

const COLOR_MAP: Record<PipelineId, ThemeColors> = {
  OncoRAX: OncoRAX,
  OncoPathology: OncoPathology,
};

const PIPELINES: {
  id: PipelineId;
  label: string;
  short: string;
  desc: string;
  accept: string;
  hint: string;
  icon: string;
}[] = [
  {
    id: "OncoRAX",
    label: "OncoRAX — Radiology Report",
    short: "OncoRAX",
    desc: "Upload a chest X-ray image for automated radiology analysis, report generation, and clinical recommendations.",
    accept: ".png,.jpg,.jpeg",
    hint: "Accepts .jpg / .png X-ray images",
    icon: "M2.036 12.322a1.012 1.012 0 010-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178z M15 12a3 3 0 11-6 0 3 3 0 016 0z",
  },
  {
    id: "OncoPathology",
    label: "OncoPathology — Spatial Proteomics",
    short: "OncoPathology",
    desc: "Upload an OME-TIFF and a markers CSV to run segmentation, quantification, clustering, annotation, and RAG retrieval.",
    accept: ".tif,.tiff,.ome.tif,.ome.tiff,.csv",
    hint: "Requires .ome.tif + markers .csv",
    icon: "M9.75 3.104v5.714a2.25 2.25 0 01-.659 1.591L5 14.5M9.75 3.104c-.251.023-.501.05-.75.082m.75-.082a24.301 24.301 0 014.5 0m0 0v5.714c0 .597.237 1.17.659 1.591L19.8 15.3M14.25 3.104c.251.023.501.05.75.082M19.8 15.3l-1.57.393A9.065 9.065 0 0112 15a9.065 9.065 0 00-6.23.693L5 14.5m14.8.8l1.402 1.402c1.232 1.232.65 3.318-1.067 3.611A48.309 48.309 0 0112 21c-2.773 0-5.491-.235-8.135-.687-1.718-.293-2.3-2.379-1.067-3.61L5 14.5",
  },
];

/** Orb color sets per pipeline */
const ORB_COLORS: Record<PipelineId, [string, string, string]> = {
  OncoRAX: ["#2563eb", "#3b82f6", "#1d4ed8"],
  OncoPathology: ["#7c3aed", "#a855f7", "#6d28d9"],
};
const ORB_NEUTRAL: [string, string, string] = ["#4a4a5a", "#3a3a4a", "#555565"];

export default function LandingPage({ onEnter, onViewPast }: Props) {
  const [selected, setSelected] = useState<PipelineId | null>(null);
  const [hovered, setHovered] = useState<PipelineId | null>(null);
  const [files, setFiles] = useState<File[]>([]);
  const [exiting, setExiting] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  const pipeline = PIPELINES.find((p) => p.id === selected);

  // Visual theme: selected takes priority, then hovered, then neutral
  const activeVisual = selected ?? hovered;
  const t = useMemo(() => (activeVisual ? COLOR_MAP[activeVisual] : NEUTRAL), [activeVisual]);

  const handleFileChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) setFiles(Array.from(e.target.files));
  }, []);

  const handleRun = () => {
    if (!selected) return;
    setExiting(true);
    setTimeout(() => onEnter(selected, files), 350);
  };

  const canRun = selected && files.length > 0;

  // Compute overlay opacities — selected = full, hovered = partial preview
  const OncoRAXOpacity = selected === "OncoRAX" ? 1 : hovered === "OncoRAX" && !selected ? 0.55 : 0;
  const OncoPathologyOpacity = selected === "OncoPathology" ? 1 : hovered === "OncoPathology" && !selected ? 0.55 : 0;
  const heroActive = activeVisual !== null;

  // Orb colors: follow active visual
  const orbColors = activeVisual ? ORB_COLORS[activeVisual] : ORB_NEUTRAL;
  const orbOpacity = activeVisual ? 0.4 : 0.25;

  return (
    <div className={`landing-page ${exiting ? "landing-exit" : "landing-enter"}`}>
      {/* Color overlay layers — opacity-driven for smooth transitions */}
      <div className="landing-bg-layer landing-bg-OncoRAX" style={{ opacity: OncoRAXOpacity }} />
      <div className="landing-bg-layer landing-bg-OncoPathology" style={{ opacity: OncoPathologyOpacity }} />

      {/* Animated background orbs — colors driven by inline styles */}
      <div className="landing-orb landing-orb-1" style={{ background: orbColors[0], opacity: orbOpacity }} />
      <div className="landing-orb landing-orb-2" style={{ background: orbColors[1], opacity: orbOpacity }} />
      <div className="landing-orb landing-orb-3" style={{ background: orbColors[2], opacity: orbOpacity * 0.6 }} />

      {/* Hero images — brighter when a pipeline is active */}
      <div className="landing-hero-img landing-hero-left landing-fade-up" style={{ animationDelay: "0.1s" }}>
        <img src="/images/_20240913_cpub_cgc_header.jpg" alt="" draggable={false} style={{ opacity: heroActive ? 0.45 : 0.3 }} />
      </div>
      <div className="landing-hero-img landing-hero-right landing-fade-up" style={{ animationDelay: "0.3s" }}>
        <img src="/images/4C1319AD-C5D9-4E7A-8B414265EDBC8C4C_source.webp" alt="" draggable={false} style={{ opacity: heroActive ? 0.45 : 0.3 }} />
      </div>

      {/* Content */}
      <div className="relative z-10 flex flex-col items-center gap-6 px-6 text-center max-w-2xl">
        {/* Brand */}
        <div className="landing-fade-up" style={{ animationDelay: "0.2s" }}>
          <div className={`w-14 h-14 mx-auto mb-3 rounded-2xl ${t.logoBg} backdrop-blur-sm border ${t.logoBorder} flex items-center justify-center transition-colors duration-500`}>
            {/* Crosshair / precision target icon */}
            <svg className={`w-7 h-7 ${t.logoIcon} transition-colors duration-500`} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
              {/* Outer ring */}
              <circle cx="12" cy="12" r="9" strokeLinecap="round" />
              {/* Inner ring */}
              <circle cx="12" cy="12" r="4.5" strokeLinecap="round" />
              {/* Center dot */}
              <circle cx="12" cy="12" r="1.5" fill="currentColor" stroke="none" />
              {/* Crosshair lines */}
              <path strokeLinecap="round" d="M12 2v4M12 18v4M2 12h4M18 12h4" />
            </svg>
          </div>
        </div>

        {/* Title */}
        <div className="landing-fade-up" style={{ animationDelay: "0.35s" }}>
          <h1 className="text-5xl md:text-6xl font-bold tracking-tight transition-colors duration-500 text-white">
            target<span className={`${t.titleAccent} transition-colors duration-500`}>ONCO</span>
          </h1>
          <p className={`mt-3 text-base max-w-md mx-auto leading-relaxed transition-colors duration-500 ${t.subtitle}`}>
            AI-powered precision oncology analysis
          </p>
        </div>

        {/* Pipeline selection cards */}
        <div className="landing-fade-up w-full" style={{ animationDelay: "0.5s" }}>
          <p className={`text-sm mb-4 tracking-wide uppercase transition-colors duration-500 ${t.sectionLabel}`}>
            Select a pipeline
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full">
            {PIPELINES.map((p) => {
              const isThis = selected === p.id;
              const isHov = hovered === p.id && !selected;
              const highlight = isThis || isHov;
              const ct = COLOR_MAP[p.id]; // this card's accent colors
              return (
                <button
                  key={p.id}
                  onClick={() => { setSelected(p.id); setFiles([]); }}
                  onMouseEnter={() => setHovered(p.id)}
                  onMouseLeave={() => setHovered(null)}
                  className={`group relative text-left rounded-2xl border p-5 transition-all duration-300 backdrop-blur-sm ${
                    highlight
                      ? `${ct.cardBg} ${ct.cardBorder} ${ct.cardShadow}`
                      : "bg-white/5 border-white/10 hover:bg-white/10 hover:border-white/20"
                  }`}
                >
                  <div className="flex items-center gap-3 mb-2">
                    <div className={`w-9 h-9 rounded-xl flex items-center justify-center transition-colors duration-300 ${
                      highlight ? ct.iconBg : "bg-white/10"
                    }`}>
                      <svg className={`w-4.5 h-4.5 transition-colors duration-300 ${highlight ? ct.iconColor : "text-white/60"}`} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                        <path strokeLinecap="round" strokeLinejoin="round" d={p.icon} />
                      </svg>
                    </div>
                    <span className="text-sm font-semibold transition-colors duration-300 text-white">{p.short}</span>
                    {isThis && (
                      <svg className={`w-4 h-4 ${ct.checkColor} ml-auto`} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M9 12.75L11.25 15 15 9.75M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                      </svg>
                    )}
                  </div>
                  <p className={`text-xs leading-relaxed transition-colors duration-300 ${highlight ? ct.textMuted : "text-white/40"}`}>{p.desc}</p>
                  <p className={`text-[10px] mt-2 font-mono transition-colors duration-300 ${highlight ? ct.textSoftest : "text-white/25"}`}>{p.hint}</p>
                </button>
              );
            })}
          </div>
        </div>

        {/* View past analyses — visible only before selecting a pipeline */}
        {onViewPast && !selected && (
          <div className="landing-fade-up" style={{ animationDelay: "0.8s" }}>
            <button
              onClick={() => {
                setExiting(true);
                setTimeout(() => onViewPast(selected ?? "OncoRAX"), 350);
              }}
              className="flex items-center gap-2 mx-auto px-4 py-2 rounded-xl border border-white/10 hover:border-white/25 bg-white/[0.04] hover:bg-white/[0.08] text-white/40 hover:text-white/70 text-xs transition-all duration-200"
            >
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 6v6h4.5m4.5 0a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              View past analyses
              <svg className="w-3 h-3 opacity-50" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3" />
              </svg>
            </button>
          </div>
        )}

        {/* File upload + Run */}
        {selected && pipeline && (
          <div className="landing-fade-up w-full" style={{ animationDelay: "0.1s" }}>
            <input
              ref={fileRef}
              type="file"
              accept={pipeline.accept}
              multiple
              onChange={handleFileChange}
              className="hidden"
            />

            {files.length === 0 ? (
              <button
                onClick={() => fileRef.current?.click()}
                className={`w-full rounded-2xl border-2 border-dashed ${t.uploadBorder} ${t.uploadBorderHover} bg-white/5 hover:bg-white/10 p-8 transition-all group`}
              >
                <svg className={`w-8 h-8 mx-auto ${t.uploadIcon} ${t.uploadIconHover} transition-colors mb-3`} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5" />
                </svg>
                <p className={`text-sm ${t.textMuted}`}>Click to upload files</p>
                <p className={`text-[11px] ${t.textSoftest} mt-1 font-mono`}>{pipeline.hint}</p>
              </button>
            ) : (
              <div className={`rounded-2xl border ${t.fileBorder} bg-white/5 p-4 space-y-2`}>
                <div className="flex items-center justify-between mb-1">
                  <span className={`text-xs ${t.textMuted}`}>{files.length} file{files.length > 1 ? "s" : ""} selected</span>
                  <button
                    onClick={() => { setFiles([]); if (fileRef.current) fileRef.current.value = ""; }}
                    className={`text-[10px] ${t.textSoft} hover:opacity-100 transition-colors`}
                  >
                    Clear
                  </button>
                </div>
                {files.map((f, i) => (
                  <div key={i} className="flex items-center gap-2 text-xs text-white/70 bg-white/5 rounded-lg px-3 py-2">
                    <svg className={`w-3.5 h-3.5 ${t.fileIcon} shrink-0`} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
                    </svg>
                    <span className="truncate">{f.name}</span>
                    <span className={`${t.fileDim} ml-auto shrink-0`}>{(f.size / 1024 / 1024).toFixed(1)} MB</span>
                  </div>
                ))}
              </div>
            )}

            {/* Run button */}
            <button
              onClick={handleRun}
              disabled={!canRun}
              className={`mt-4 w-full py-4 rounded-2xl text-lg font-semibold transition-all duration-300 ${
                canRun
                  ? `${t.runBg} ${t.runBgHover} text-white ${t.runShadow} ${t.runShadowHover} hover:scale-[1.02] active:scale-100`
                  : "bg-white/5 text-white/20 cursor-not-allowed"
              }`}
            >
              <span className="flex items-center justify-center gap-2">
                Run {pipeline.short} Pipeline
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3" />
                </svg>
              </span>
            </button>
          </div>
        )}

        {/* Tagline */}
        <div className="landing-fade-up" style={{ animationDelay: "0.9s" }}>
          <p className={`text-sm tracking-wide mt-2 transition-colors duration-500 ${t.tagline}`}>
            Multiplex tissue imaging &middot; Spatial analysis &middot; Clinical insights
          </p>
        </div>
      </div>

      {/* AI Disclaimer — fine print */}
      <div className="absolute bottom-4 left-0 right-0 flex justify-center landing-fade-up" style={{ animationDelay: "1.1s" }}>
        <p className="text-[10px] text-white/25 max-w-lg text-center leading-relaxed px-6">
          AI-powered research tool. All outputs are generated by artificial intelligence and do not constitute medical advice, diagnosis, or treatment. Consult a qualified healthcare professional before making clinical decisions.
        </p>
      </div>
    </div>
  );
}
