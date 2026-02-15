/**
 * Landing page with pipeline selection, file upload, and run trigger.
 *
 * Flow: hero screen -> select pipeline card -> upload files -> Run Pipeline
 * On run, transitions out and calls `onEnter` with the selected pipeline ID.
 */

import { useState, useRef, useCallback } from "react";
import type { PipelineId } from "../types";

interface Props {
  onEnter: (pipeline: PipelineId) => void;
}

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
    id: "medrax",
    label: "MedRAX — Radiology Report",
    short: "MedRAX",
    desc: "Upload a chest X-ray image for automated radiology analysis, report generation, and clinical recommendations.",
    accept: ".png,.jpg,.jpeg",
    hint: "Accepts .jpg / .png X-ray images",
    icon: "M2.036 12.322a1.012 1.012 0 010-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178z M15 12a3 3 0 11-6 0 3 3 0 016 0z",
  },
  {
    id: "mcmicro",
    label: "MCMicro — Spatial Proteomics",
    short: "MCMicro",
    desc: "Upload an OME-TIFF and a markers CSV to run segmentation, quantification, clustering, annotation, and RAG retrieval.",
    accept: ".tif,.tiff,.ome.tif,.ome.tiff,.csv",
    hint: "Requires .ome.tif + markers .csv",
    icon: "M9.75 3.104v5.714a2.25 2.25 0 01-.659 1.591L5 14.5M9.75 3.104c-.251.023-.501.05-.75.082m.75-.082a24.301 24.301 0 014.5 0m0 0v5.714c0 .597.237 1.17.659 1.591L19.8 15.3M14.25 3.104c.251.023.501.05.75.082M19.8 15.3l-1.57.393A9.065 9.065 0 0112 15a9.065 9.065 0 00-6.23.693L5 14.5m14.8.8l1.402 1.402c1.232 1.232.65 3.318-1.067 3.611A48.309 48.309 0 0112 21c-2.773 0-5.491-.235-8.135-.687-1.718-.293-2.3-2.379-1.067-3.61L5 14.5",
  },
];

export default function LandingPage({ onEnter }: Props) {
  const [selected, setSelected] = useState<PipelineId | null>(null);
  const [files, setFiles] = useState<File[]>([]);
  const [exiting, setExiting] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  const pipeline = PIPELINES.find((p) => p.id === selected);

  const handleFileChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) setFiles(Array.from(e.target.files));
  }, []);

  const handleRun = () => {
    if (!selected) return;
    setExiting(true);
    setTimeout(() => onEnter(selected), 700);
  };

  const canRun = selected && files.length > 0;

  return (
    <div className={`landing-page ${exiting ? "landing-exit" : "landing-enter"}`}>
      {/* Animated background orbs */}
      <div className="landing-orb landing-orb-1" />
      <div className="landing-orb landing-orb-2" />
      <div className="landing-orb landing-orb-3" />

      {/* Hero images */}
      <div className="landing-hero-img landing-hero-left landing-fade-up" style={{ animationDelay: "0.1s" }}>
        <img src="/images/_20240913_cpub_cgc_header.jpg" alt="" draggable={false} />
      </div>
      <div className="landing-hero-img landing-hero-right landing-fade-up" style={{ animationDelay: "0.3s" }}>
        <img src="/images/4C1319AD-C5D9-4E7A-8B414265EDBC8C4C_source.webp" alt="" draggable={false} />
      </div>

      {/* Content */}
      <div className="relative z-10 flex flex-col items-center gap-6 px-6 text-center max-w-2xl">
        {/* Brand */}
        <div className="landing-fade-up" style={{ animationDelay: "0.2s" }}>
          <div className="w-14 h-14 mx-auto mb-3 rounded-2xl bg-white/10 backdrop-blur-sm border border-white/10 flex items-center justify-center">
            <svg className="w-7 h-7 text-purple-300" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M9.75 3.104v5.714a2.25 2.25 0 01-.659 1.591L5 14.5M9.75 3.104c-.251.023-.501.05-.75.082m.75-.082a24.301 24.301 0 014.5 0m0 0v5.714c0 .597.237 1.17.659 1.591L19.8 15.3M14.25 3.104c.251.023.501.05.75.082M19.8 15.3l-1.57.393A9.065 9.065 0 0112 15a9.065 9.065 0 00-6.23.693L5 14.5m14.8.8l1.402 1.402c1.232 1.232.65 3.318-1.067 3.611A48.309 48.309 0 0112 21c-2.773 0-5.491-.235-8.135-.687-1.718-.293-2.3-2.379-1.067-3.61L5 14.5" />
            </svg>
          </div>
        </div>

        {/* Title */}
        <div className="landing-fade-up" style={{ animationDelay: "0.35s" }}>
          <h1 className="text-5xl md:text-6xl font-bold tracking-tight text-white">
            target<span className="text-purple-300">ONCO</span>
          </h1>
          <p className="mt-3 text-base text-purple-200/60 max-w-md mx-auto leading-relaxed">
            AI-powered precision oncology analysis
          </p>
        </div>

        {/* Pipeline selection cards */}
        <div className="landing-fade-up w-full" style={{ animationDelay: "0.5s" }}>
          <p className="text-sm text-purple-200/40 mb-4 tracking-wide uppercase">Select a pipeline</p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full">
            {PIPELINES.map((p) => (
              <button
                key={p.id}
                onClick={() => { setSelected(p.id); setFiles([]); }}
                className={`group relative text-left rounded-2xl border p-5 transition-all duration-300 backdrop-blur-sm ${
                  selected === p.id
                    ? "bg-white/15 border-purple-400/50 shadow-[0_0_30px_rgba(139,92,246,0.2)]"
                    : "bg-white/5 border-white/10 hover:bg-white/10 hover:border-white/20"
                }`}
              >
                <div className="flex items-center gap-3 mb-2">
                  <div className={`w-9 h-9 rounded-xl flex items-center justify-center transition-colors ${
                    selected === p.id ? "bg-purple-500/30" : "bg-white/10"
                  }`}>
                    <svg className={`w-4.5 h-4.5 ${selected === p.id ? "text-purple-300" : "text-white/60"}`} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                      <path strokeLinecap="round" strokeLinejoin="round" d={p.icon} />
                    </svg>
                  </div>
                  <span className="text-sm font-semibold text-white">{p.short}</span>
                  {selected === p.id && (
                    <svg className="w-4 h-4 text-purple-300 ml-auto" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M9 12.75L11.25 15 15 9.75M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                  )}
                </div>
                <p className="text-xs text-purple-200/50 leading-relaxed">{p.desc}</p>
                <p className="text-[10px] text-purple-300/40 mt-2 font-mono">{p.hint}</p>
              </button>
            ))}
          </div>
        </div>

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
                className="w-full rounded-2xl border-2 border-dashed border-purple-400/30 hover:border-purple-400/50 bg-white/5 hover:bg-white/10 p-8 transition-all group"
              >
                <svg className="w-8 h-8 mx-auto text-purple-300/50 group-hover:text-purple-300/80 transition-colors mb-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5" />
                </svg>
                <p className="text-sm text-purple-200/60">Click to upload files</p>
                <p className="text-[11px] text-purple-300/30 mt-1 font-mono">{pipeline.hint}</p>
              </button>
            ) : (
              <div className="rounded-2xl border border-purple-400/30 bg-white/5 p-4 space-y-2">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs text-purple-200/60">{files.length} file{files.length > 1 ? "s" : ""} selected</span>
                  <button
                    onClick={() => { setFiles([]); if (fileRef.current) fileRef.current.value = ""; }}
                    className="text-[10px] text-purple-300/50 hover:text-purple-300 transition-colors"
                  >
                    Clear
                  </button>
                </div>
                {files.map((f, i) => (
                  <div key={i} className="flex items-center gap-2 text-xs text-purple-200/70 bg-white/5 rounded-lg px-3 py-2">
                    <svg className="w-3.5 h-3.5 text-purple-300/50 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
                    </svg>
                    <span className="truncate">{f.name}</span>
                    <span className="text-purple-300/30 ml-auto shrink-0">{(f.size / 1024 / 1024).toFixed(1)} MB</span>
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
                  ? "bg-gradient-to-r from-purple-600 to-violet-500 hover:from-purple-500 hover:to-violet-400 text-white shadow-[0_0_40px_rgba(139,92,246,0.3)] hover:shadow-[0_0_60px_rgba(139,92,246,0.5)] hover:scale-[1.02] active:scale-100"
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
          <p className="text-sm text-purple-300/30 tracking-wide mt-2">
            Multiplex tissue imaging &middot; Spatial analysis &middot; Clinical insights
          </p>
        </div>
      </div>
    </div>
  );
}
