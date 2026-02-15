#!/usr/bin/env python3
"""
Preprocess multiplexed tissue imaging CSVs into dense vector embeddings.

Reads mcquant-format CSVs (from Orion-CRC or OncoPathology pipelines), extracts
the 10 common markers, normalises them (arcsinh + z-score), and outputs
JSONL files for Elasticsearch ingest:

  • cell_embeddings.jsonl   — one doc per sampled cell   (cell-level search)
  • tissue_embeddings.jsonl — one doc per patient/sample (tissue-level search)
  • metadata.json           — run metadata (markers, norm params, counts)

Usage:
    python -m vector_search.preprocess \\
        --input-dir ../biomni/orion_crc \\
        --output-dir ./orion_embeddings

    python -m vector_search.preprocess \\
        --csv path/to/single_file.csv \\
        --patient-id my_sample \\
        --output-dir ./my_embeddings
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Allow running as `python preprocess.py` or `python -m vector_search.preprocess`
try:
    from .config import (
        ARCSINH_COFACTOR,
        CELL_SUBSAMPLE_PER_PATIENT,
        CLINICAL_METADATA,
        COMMON_MARKERS,
        MARKER_ORDER,
        MORPHOLOGY_COLS,
        RANDOM_SEED,
        SPATIAL_COLS,
        detect_dataset,
        get_column_mapping,
    )
except ImportError:
    from config import (  # type: ignore[no-redefine]
        ARCSINH_COFACTOR,
        CELL_SUBSAMPLE_PER_PATIENT,
        CLINICAL_METADATA,
        COMMON_MARKERS,
        MARKER_ORDER,
        MORPHOLOGY_COLS,
        RANDOM_SEED,
        SPATIAL_COLS,
        detect_dataset,
        get_column_mapping,
    )

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s")
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Core helpers
# ---------------------------------------------------------------------------

def extract_marker_matrix(
    df: pd.DataFrame,
    dataset_type: str,
) -> pd.DataFrame:
    """Pull the 10 common markers from *df*, renaming to canonical names.

    Returns a DataFrame with columns = MARKER_ORDER and same index as *df*.
    """
    col_map = get_column_mapping(dataset_type)
    # Build rename dict: csv_col -> canonical
    rename = {csv_col: canonical for canonical, csv_col in col_map.items()}

    # Select only the CSV columns that exist
    existing = [c for c in rename if c in df.columns]
    missing = [c for c in rename if c not in df.columns]
    if missing:
        log.warning("Missing columns (will be zero-filled): %s", missing)

    sub = df[existing].rename(columns=rename)

    # Ensure all canonical columns present (zero-fill missing)
    for m in MARKER_ORDER:
        if m not in sub.columns:
            sub[m] = 0.0

    return sub[MARKER_ORDER].astype(np.float64)


def arcsinh_transform(arr: np.ndarray, cofactor: float = ARCSINH_COFACTOR) -> np.ndarray:
    """Apply arcsinh(x / cofactor) — standard CyCIF normalisation."""
    return np.arcsinh(arr / cofactor)


def zscore(arr: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Z-score per column. Returns (normalised, means, stds)."""
    means = np.nanmean(arr, axis=0)
    stds = np.nanstd(arr, axis=0)
    stds[stds == 0] = 1.0  # avoid div-by-zero
    return (arr - means) / stds, means, stds


# ---------------------------------------------------------------------------
# Embedding builders
# ---------------------------------------------------------------------------

def build_cell_embeddings(
    df: pd.DataFrame,
    marker_normed: np.ndarray,
    patient_id: str,
    n_sample: int = CELL_SUBSAMPLE_PER_PATIENT,
    seed: int = RANDOM_SEED,
) -> list[dict]:
    """Create cell-level embedding documents (subsampled).

    Each document:
        patient_id, cell_id, marker_embedding (10-d), spatial, morphology, clinical
    """
    rng = np.random.default_rng(seed)
    n = len(df)
    indices = rng.choice(n, size=min(n_sample, n), replace=False)
    indices.sort()

    clinical = CLINICAL_METADATA.get(patient_id, {"diagnosis": "unknown"})

    docs: list[dict] = []
    for idx in indices:
        row = df.iloc[idx]
        vec = marker_normed[idx].tolist()

        spatial = {}
        for c in SPATIAL_COLS:
            if c in df.columns:
                spatial[c] = float(row[c])

        morph = {}
        for c in MORPHOLOGY_COLS:
            if c in df.columns:
                morph[c] = float(row[c])

        docs.append({
            "patient_id": patient_id,
            "cell_id": int(row.get("CellID", idx)),
            "marker_embedding": vec,
            "spatial": spatial,
            "morphology": morph,
            "clinical": clinical,
        })

    return docs


def build_tissue_embedding(
    marker_normed: np.ndarray,
    patient_id: str,
    total_cells: int,
) -> dict:
    """Create a single tissue-level embedding document.

    The tissue vector is the concatenation (per marker) of:
        [mean, std, q10, q25, median, q75, q90]  → 7 × 10 = 70-dim
    """
    stats: list[float] = []
    marker_summary: dict[str, dict[str, float]] = {}

    for i, marker in enumerate(MARKER_ORDER):
        col = marker_normed[:, i]
        m = float(np.nanmean(col))
        s = float(np.nanstd(col))
        q10, q25, med, q75, q90 = np.nanpercentile(col, [10, 25, 50, 75, 90]).tolist()
        stats.extend([m, s, q10, q25, med, q75, q90])
        marker_summary[marker] = {
            "mean": round(m, 6),
            "std": round(s, 6),
            "q10": round(q10, 6),
            "q25": round(q25, 6),
            "median": round(med, 6),
            "q75": round(q75, 6),
            "q90": round(q90, 6),
        }

    clinical = CLINICAL_METADATA.get(patient_id, {"diagnosis": "unknown"})

    return {
        "patient_id": patient_id,
        "tissue_embedding": [round(v, 6) for v in stats],
        "cell_count": total_cells,
        "marker_summary": marker_summary,
        "clinical": clinical,
    }


# ---------------------------------------------------------------------------
# Process a single CSV
# ---------------------------------------------------------------------------

def process_csv(
    csv_path: Path,
    patient_id: str,
    n_sample: int = CELL_SUBSAMPLE_PER_PATIENT,
) -> tuple[list[dict], dict, dict]:
    """Process one mcquant CSV file.

    Returns
    -------
    cell_docs : list[dict]   — subsampled cell embedding documents
    tissue_doc : dict         — single tissue embedding document
    norm_info : dict          — normalisation parameters for reproducibility
    """
    log.info("Reading %s  (patient=%s) ...", csv_path, patient_id)
    df = pd.read_csv(csv_path)
    log.info("  → %d cells, %d columns", len(df), len(df.columns))

    # Detect dataset type
    ds = detect_dataset(list(df.columns))
    if ds == "unknown":
        log.warning("  Could not auto-detect dataset type; trying orion first, then OncoPathology")
        ds = "orion"  # fallback
    log.info("  Dataset type: %s", ds)

    # Extract & normalise markers
    marker_df = extract_marker_matrix(df, ds)
    raw = marker_df.values
    transformed = arcsinh_transform(raw)
    normed, means, stds = zscore(transformed)
    log.info("  Normalised marker matrix: shape=%s", normed.shape)

    # Build embeddings
    cell_docs = build_cell_embeddings(df, normed, patient_id, n_sample=n_sample)
    tissue_doc = build_tissue_embedding(normed, patient_id, total_cells=len(df))

    norm_info = {
        "patient_id": patient_id,
        "arcsinh_cofactor": ARCSINH_COFACTOR,
        "zscore_means": means.tolist(),
        "zscore_stds": stds.tolist(),
        "total_cells": len(df),
        "sampled_cells": len(cell_docs),
    }

    return cell_docs, tissue_doc, norm_info


# ---------------------------------------------------------------------------
# Batch processing
# ---------------------------------------------------------------------------

def find_csvs_in_dir(input_dir: Path) -> list[tuple[Path, str]]:
    """Scan an Orion-CRC style directory for quantification CSVs.

    Expected layout:
        input_dir/CRC01/P37_...-CRC01.csv
        input_dir/CRC05/P37_...-CRC05.csv

    Returns list of (csv_path, patient_id).
    """
    results: list[tuple[Path, str]] = []
    for subdir in sorted(input_dir.iterdir()):
        if not subdir.is_dir():
            continue
        csvs = [f for f in subdir.glob("*.csv") if f.name != "markers.csv"]
        if csvs:
            patient_id = subdir.name
            results.append((csvs[0], patient_id))
    return results


def run_batch(
    input_dir: Path,
    output_dir: Path,
    n_sample: int = CELL_SUBSAMPLE_PER_PATIENT,
) -> None:
    """Process all CSVs in *input_dir* and write JSONL outputs."""
    pairs = find_csvs_in_dir(input_dir)
    if not pairs:
        log.error("No quantification CSVs found in %s", input_dir)
        sys.exit(1)

    log.info("Found %d patients with CSVs", len(pairs))
    output_dir.mkdir(parents=True, exist_ok=True)

    cell_path = output_dir / "cell_embeddings.jsonl"
    tissue_path = output_dir / "tissue_embeddings.jsonl"
    meta_path = output_dir / "metadata.json"

    all_norm: list[dict] = []
    total_cell_docs = 0

    with open(cell_path, "w") as f_cell, open(tissue_path, "w") as f_tissue:
        for csv_path, patient_id in pairs:
            cell_docs, tissue_doc, norm_info = process_csv(csv_path, patient_id, n_sample)

            for doc in cell_docs:
                f_cell.write(json.dumps(doc) + "\n")
            total_cell_docs += len(cell_docs)

            f_tissue.write(json.dumps(tissue_doc) + "\n")
            all_norm.append(norm_info)

    # Write metadata
    meta = {
        "markers": MARKER_ORDER,
        "marker_descriptions": {k: v["desc"] for k, v in COMMON_MARKERS.items()},
        "embedding_dim_cell": len(MARKER_ORDER),
        "embedding_dim_tissue": len(MARKER_ORDER) * 7,
        "arcsinh_cofactor": ARCSINH_COFACTOR,
        "cell_subsample_per_patient": n_sample,
        "total_cell_docs": total_cell_docs,
        "total_tissue_docs": len(all_norm),
        "patients": all_norm,
    }
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)

    log.info("=" * 60)
    log.info("Done!")
    log.info("  Cell embeddings : %s  (%d docs)", cell_path, total_cell_docs)
    log.info("  Tissue embeddings: %s  (%d docs)", tissue_path, len(all_norm))
    log.info("  Metadata         : %s", meta_path)


def run_single(
    csv_path: Path,
    patient_id: str,
    output_dir: Path,
    n_sample: int = CELL_SUBSAMPLE_PER_PATIENT,
) -> None:
    """Process a single CSV file and write outputs."""
    output_dir.mkdir(parents=True, exist_ok=True)

    cell_docs, tissue_doc, norm_info = process_csv(csv_path, patient_id, n_sample)

    cell_path = output_dir / "cell_embeddings.jsonl"
    tissue_path = output_dir / "tissue_embeddings.jsonl"
    meta_path = output_dir / "metadata.json"

    # Append mode so you can run multiple single files into the same output
    with open(cell_path, "a") as f:
        for doc in cell_docs:
            f.write(json.dumps(doc) + "\n")

    with open(tissue_path, "a") as f:
        f.write(json.dumps(tissue_doc) + "\n")

    meta = {
        "markers": MARKER_ORDER,
        "marker_descriptions": {k: v["desc"] for k, v in COMMON_MARKERS.items()},
        "embedding_dim_cell": len(MARKER_ORDER),
        "embedding_dim_tissue": len(MARKER_ORDER) * 7,
        "arcsinh_cofactor": ARCSINH_COFACTOR,
        "patient": norm_info,
    }
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)

    log.info("=" * 60)
    log.info("Done!  patient=%s", patient_id)
    log.info("  Cell docs written : %d", len(cell_docs))
    log.info("  Tissue doc written: 1")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Preprocess mcquant CSVs into dense vector embeddings for search."
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=None,
        help="Directory containing patient sub-folders with CSVs (batch mode).",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=None,
        help="Path to a single CSV file (single-file mode).",
    )
    parser.add_argument(
        "--patient-id",
        type=str,
        default=None,
        help="Patient ID for single-file mode (required with --csv).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("./orion_embeddings"),
        help="Output directory for JSONL files.",
    )
    parser.add_argument(
        "--n-sample",
        type=int,
        default=CELL_SUBSAMPLE_PER_PATIENT,
        help=f"Cells to subsample per patient (default: {CELL_SUBSAMPLE_PER_PATIENT}).",
    )

    args = parser.parse_args()

    if args.csv:
        pid = args.patient_id or args.csv.stem
        run_single(args.csv, pid, args.output_dir, args.n_sample)
    elif args.input_dir:
        run_batch(args.input_dir, args.output_dir, args.n_sample)
    else:
        parser.error("Provide either --input-dir (batch) or --csv (single file).")


if __name__ == "__main__":
    main()
