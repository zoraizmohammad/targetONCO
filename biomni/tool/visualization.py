"""
3D Cell Point Cloud Visualization.

Generates interactive 3D visualizations from single-cell quantification
or clustering data. Output is a self-contained HTML file using Three.js
that opens in any modern browser — no server, no Docker, no GPU required.

Typical input: mcquant quantification CSV or clustered CSV from scimap.
"""

# Columns that are spatial/morphological metadata, not markers
METADATA_COLUMNS = {
    'CellID', 'cellLabel', 'X_centroid', 'Y_centroid', 'centroidX', 'centroidY',
    'Area', 'MajorAxisLength', 'MinorAxisLength', 'Eccentricity', 'Solidity',
    'Extent', 'Orientation', 'identifier', 'imageid', 'cluster', 'phenotype',
    'Annotation', 'cellSize',
}

# Marker name patterns that are less interesting for auto-selecting z-axis
# (DNA stains and background channels)
LESS_INTERESTING_PATTERNS = ['DNA_', 'background', 'AF488', 'AF555', 'AF647']


def generate_3d_cell_visualization(
    csv_path: str,
    output_path: str = "./visualization/cells_3d.html",
    z_column: str | None = None,
    color_column: str | None = None,
    size_column: str = "Area",
    title: str = "Target-ONCO 3D Cell Atlas",
    point_size: float = 4.0,
    z_scale: float = 0.3,
) -> str:
    """Generate an interactive 3D cell point cloud visualization.

    Creates a self-contained HTML file with Three.js that renders every cell
    as a glowing sphere positioned at its spatial coordinates (x, y) with a
    chosen marker intensity as the z-axis (height). Supports coloring by
    cluster, phenotype, or any marker intensity.

    Parameters
    ----------
    csv_path : str
        Path to the single-cell CSV file. Accepts mcquant output (with
        X_centroid, Y_centroid columns) or clustered CSV (with additional
        'cluster' or 'phenotype' column). All numeric columns not in the
        metadata set are treated as marker channels.
    output_path : str, optional
        Path for the output HTML file. Parent directories are created
        automatically. Default: "./visualization/cells_3d.html"
    z_column : str or None, optional
        Marker column to use for the z-axis (cell height). If None, the
        marker with the highest coefficient of variation is auto-selected
        (excluding DNA/background channels). Default: None
    color_column : str or None, optional
        Column to use for point coloring. If None, uses 'cluster' (if
        present), then 'phenotype', then falls back to the z-axis marker
        with a continuous colormap. Default: None
    size_column : str, optional
        Column for point size scaling. Default: "Area"
    title : str, optional
        Title displayed in the visualization header.
        Default: "Target-ONCO 3D Cell Atlas"
    point_size : float, optional
        Base point size multiplier. Default: 4.0
    z_scale : float, optional
        Z-axis exaggeration factor (0 = flat, 1 = maximum). Adjustable
        interactively via slider. Default: 0.3

    Returns
    -------
    str
        Research log summarizing the visualization process, including
        file location, detected markers, and usage instructions.

    Examples
    --------
    >>> # From mcquant quantification output
    >>> log = generate_3d_cell_visualization(
    ...     csv_path='quantification/cells.csv',
    ...     output_path='./viz/cells_3d.html',
    ... )

    >>> # From clustered CSV with specific z-axis
    >>> log = generate_3d_cell_visualization(
    ...     csv_path='clustering/clustered_cells.csv',
    ...     z_column='CD8A',
    ...     title='CD8+ T Cell Landscape',
    ... )

    Notes
    -----
    - The output HTML is fully self-contained (loads Three.js from CDN)
    - Handles 100,000+ cells smoothly in modern browsers
    - Interactive controls: z-axis marker, color mode, z-scale, point size,
      auto-rotate, hover tooltips
    - Works with both quantification-only CSVs and clustered CSVs
    """
    import json
    import os
    from datetime import datetime

    import numpy as np
    import pandas as pd

    log = []
    log.append("# 3D Cell Point Cloud Visualization")
    log.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # ── Read and validate CSV ──
    csv_path = os.path.abspath(csv_path)
    if not os.path.exists(csv_path):
        log.append(f"✗ Error: CSV file not found: {csv_path}")
        return "\n".join(log)

    df = pd.read_csv(csv_path)
    df = df.fillna(0)  # Replace NaN with 0 for JSON serialization
    n_cells = len(df)
    log.append(f"Loaded {n_cells:,} cells from {os.path.basename(csv_path)}")
    log.append(f"Columns ({len(df.columns)}): {', '.join(df.columns[:10].tolist())}...")

    # ── Detect coordinate columns ──
    if 'X_centroid' in df.columns and 'Y_centroid' in df.columns:
        x_col, y_col = 'X_centroid', 'Y_centroid'
    elif 'centroidX' in df.columns and 'centroidY' in df.columns:
        x_col, y_col = 'centroidX', 'centroidY'
    else:
        log.append("✗ Error: No centroid columns found.")
        log.append("  Expected: X_centroid/Y_centroid or centroidX/centroidY")
        return "\n".join(log)
    log.append(f"Coordinate columns: {x_col}, {y_col}")

    # ── Detect cell ID column ──
    if 'CellID' in df.columns:
        id_col = 'CellID'
    elif 'cellLabel' in df.columns:
        id_col = 'cellLabel'
    else:
        id_col = None

    # ── Detect size column ──
    if size_column not in df.columns:
        if 'Area' in df.columns:
            size_column = 'Area'
        elif 'cellSize' in df.columns:
            size_column = 'cellSize'
        else:
            size_column = None

    # ── Identify marker columns ──
    non_marker = METADATA_COLUMNS | {x_col, y_col}
    marker_cols = [c for c in df.columns if c not in non_marker]
    log.append(f"Marker columns: {len(marker_cols)}")

    if not marker_cols:
        log.append("✗ Error: No marker columns found in CSV.")
        return "\n".join(log)

    # Interesting markers (exclude DNA stains and backgrounds)
    interesting_markers = [
        m for m in marker_cols
        if not any(pat in m for pat in LESS_INTERESTING_PATTERNS)
    ]
    if not interesting_markers:
        interesting_markers = marker_cols

    log.append(
        f"Interesting markers ({len(interesting_markers)}): "
        f"{', '.join(interesting_markers[:8])}"
        f"{'...' if len(interesting_markers) > 8 else ''}"
    )

    # ── Auto-select z column (highest coefficient of variation) ──
    if z_column is None or z_column not in df.columns:
        cvs = {}
        for m in interesting_markers:
            mean_val = df[m].mean()
            if mean_val > 0:
                cvs[m] = float(df[m].std() / mean_val)
        if cvs:
            z_column = max(cvs, key=cvs.get)
        else:
            z_column = marker_cols[0]
    log.append(f"Z-axis marker: {z_column}")

    # ── Auto-select color column ──
    has_clusters = 'cluster' in df.columns
    has_phenotype = 'phenotype' in df.columns

    if color_column is None:
        if has_clusters:
            color_column = 'cluster'
        elif has_phenotype:
            color_column = 'phenotype'
        else:
            color_column = z_column
    log.append(f"Color by: {color_column}")

    # ── Build data dict for JSON injection ──
    data = {
        'x': df[x_col].round(2).tolist(),
        'y': df[y_col].round(2).tolist(),
        'cellId': df[id_col].tolist() if id_col else list(range(n_cells)),
        'area': df[size_column].round(1).tolist() if size_column else [1.0] * n_cells,
        'maxArea': float(df[size_column].max()) if size_column else 1.0,
        'markers': {},
        'cluster': None,
        'clusterLabels': None,
        'phenotype': None,
        'phenotypeLabels': None,
    }

    # Embed marker data (round to 1 decimal for compactness)
    for m in marker_cols:
        data['markers'][m] = df[m].round(1).tolist()

    # Embed cluster info
    unique_clusters = []
    if has_clusters:
        cluster_vals = df['cluster'].astype(str).tolist()
        unique_clusters = sorted(set(cluster_vals), key=str)
        cluster_map = {c: i for i, c in enumerate(unique_clusters)}
        data['cluster'] = [cluster_map[c] for c in cluster_vals]
        data['clusterLabels'] = unique_clusters
        log.append(f"Clusters detected: {len(unique_clusters)}")

    unique_phenos = []
    if has_phenotype:
        pheno_vals = df['phenotype'].astype(str).tolist()
        unique_phenos = sorted(set(pheno_vals), key=str)
        pheno_map = {p: i for i, p in enumerate(unique_phenos)}
        data['phenotype'] = [pheno_map[p] for p in pheno_vals]
        data['phenotypeLabels'] = unique_phenos
        log.append(f"Phenotypes detected: {len(unique_phenos)}")

    data_json = json.dumps(data, separators=(',', ':'))
    markers_json = json.dumps(marker_cols)

    # ── Build dropdown HTML ──
    z_options_parts = []
    for m in marker_cols:
        sel = ' selected' if m == z_column else ''
        z_options_parts.append(f'<option value="{m}"{sel}>{m}</option>')
    z_options_html = '\n'.join(z_options_parts)

    color_options_parts = []
    if has_clusters:
        color_options_parts.append(
            '<option value="__cluster__" selected>Cluster</option>'
        )
    if has_phenotype:
        sel_p = '' if has_clusters else ' selected'
        color_options_parts.append(
            f'<option value="__phenotype__"{sel_p}>Phenotype</option>'
        )
    for m in marker_cols:
        sel_m = (
            ''
            if (has_clusters or has_phenotype)
            else (' selected' if m == color_column else '')
        )
        color_options_parts.append(f'<option value="{m}"{sel_m}>{m}</option>')
    color_options_html = '\n'.join(color_options_parts)

    # Stats line
    stats_parts = [f"{n_cells:,} cells", f"{len(marker_cols)} markers"]
    if has_clusters:
        stats_parts.append(f"{len(unique_clusters)} clusters")
    if has_phenotype:
        stats_parts.append(f"{len(unique_phenos)} phenotypes")
    stats_html = " &middot; ".join(stats_parts)

    # ── Assemble HTML ──
    html = _get_html_template()
    html = html.replace('BIOMNI_DATA_INJECT', data_json)
    html = html.replace('BIOMNI_MARKERS_INJECT', markers_json)
    html = html.replace('BIOMNI_HAS_CLUSTERS_INJECT', 'true' if has_clusters else 'false')
    html = html.replace('BIOMNI_HAS_PHENOTYPE_INJECT', 'true' if has_phenotype else 'false')
    html = html.replace('BIOMNI_TITLE_INJECT', title)
    html = html.replace('BIOMNI_STATS_INJECT', stats_html)
    html = html.replace('BIOMNI_Z_OPTIONS_INJECT', z_options_html)
    html = html.replace('BIOMNI_COLOR_OPTIONS_INJECT', color_options_html)
    html = html.replace('BIOMNI_Z_SCALE_INJECT', str(z_scale))
    html = html.replace('BIOMNI_POINT_SIZE_INJECT', str(point_size))

    # ── Write output ──
    output_path = os.path.abspath(output_path)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        f.write(html)

    file_size_kb = os.path.getsize(output_path) / 1024
    log.append(f"\n## Output")
    log.append(f"✓ Generated 3D visualization: {output_path}")
    log.append(f"  File size: {file_size_kb:.1f} KB")

    log.append(f"\n## How to View")
    log.append(f"Open in browser:")
    log.append(f"  open {output_path}")

    log.append(f"\n## Interactive Controls")
    log.append(f"  - Z-Axis Marker: choose which marker controls cell height")
    log.append(f"  - Color By: color cells by cluster, phenotype, or marker")
    log.append(f"  - Z Scale: adjust height exaggeration (0=flat, 1=max)")
    log.append(f"  - Point Size: adjust cell sizes")
    log.append(f"  - Auto Rotate: gentle orbit animation")
    log.append(f"  - Mouse: drag=orbit, scroll=zoom, hover=tooltip")

    log.append(f"\n## Conclusion")
    log.append(f"3D visualization generated successfully with {n_cells:,} cells.")

    return "\n".join(log)


def _get_html_template() -> str:
    """Return the self-contained HTML template for the 3D visualization."""
    return '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>BIOMNI_TITLE_INJECT</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    background: #080818;
    overflow: hidden;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    color: #ccd;
  }

  #canvas-container { width: 100vw; height: 100vh; }

  /* ── Top-left info ── */
  #info {
    position: fixed; top: 20px; left: 24px; z-index: 10;
    pointer-events: none;
  }
  #info h1 {
    font-size: 22px; font-weight: 700; letter-spacing: -0.5px;
    color: #fff;
    text-shadow: 0 2px 20px rgba(78, 205, 196, 0.3);
  }
  #info .stats {
    font-size: 13px; color: #6b7f99; margin-top: 6px; line-height: 1.7;
  }

  /* ── Right control panel ── */
  #controls {
    position: fixed; top: 20px; right: 20px; z-index: 10;
    background: rgba(12, 16, 30, 0.88);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 18px;
    width: 230px;
  }
  #controls label {
    display: block; font-size: 10px; text-transform: uppercase;
    letter-spacing: 0.8px; color: #5c7090; font-weight: 600;
    margin-bottom: 5px; margin-top: 14px;
  }
  #controls label:first-child { margin-top: 0; }
  #controls select {
    width: 100%; background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.10); color: #dde;
    padding: 7px 10px; border-radius: 8px; font-size: 13px;
    outline: none; cursor: pointer;
    transition: border-color 0.2s;
  }
  #controls select:hover { border-color: rgba(78,205,196,0.4); }
  #controls select:focus { border-color: rgba(78,205,196,0.6); }

  #controls input[type="range"] {
    width: 100%; -webkit-appearance: none; appearance: none;
    height: 4px; background: rgba(255,255,255,0.12);
    border-radius: 2px; outline: none; margin-top: 2px;
  }
  #controls input[type="range"]::-webkit-slider-thumb {
    -webkit-appearance: none; appearance: none;
    width: 16px; height: 16px; background: #4ecdc4;
    border-radius: 50%; cursor: pointer;
    box-shadow: 0 0 8px rgba(78, 205, 196, 0.5);
    transition: transform 0.15s;
  }
  #controls input[type="range"]::-webkit-slider-thumb:hover {
    transform: scale(1.15);
  }
  .range-row { display: flex; align-items: center; gap: 8px; }
  .range-val {
    font-size: 12px; color: #4ecdc4; min-width: 32px; text-align: right;
    font-variant-numeric: tabular-nums;
  }

  /* ── Toggle ── */
  .toggle-row {
    display: flex; align-items: center; gap: 10px; margin-top: 16px;
  }
  .toggle {
    position: relative; width: 38px; height: 22px;
    background: rgba(255,255,255,0.12); border-radius: 11px;
    cursor: pointer; transition: background 0.25s; flex-shrink: 0;
  }
  .toggle.active { background: #4ecdc4; }
  .toggle .knob {
    position: absolute; top: 3px; left: 3px;
    width: 16px; height: 16px; background: #fff;
    border-radius: 50%; transition: left 0.25s;
  }
  .toggle.active .knob { left: 19px; }
  .toggle-label { font-size: 12px; color: #8899aa; }

  /* ── Tooltip ── */
  #tooltip {
    position: fixed; display: none; z-index: 20;
    background: rgba(8, 12, 25, 0.94);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid rgba(78, 205, 196, 0.25);
    border-radius: 10px;
    padding: 12px 16px;
    color: #c8d4e0;
    font-size: 12px;
    pointer-events: none;
    max-width: 300px;
    line-height: 1.6;
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
  }
  #tooltip .tt-header {
    font-weight: 700; color: #4ecdc4; margin-bottom: 4px; font-size: 13px;
  }
  #tooltip .tt-row { display: flex; justify-content: space-between; gap: 16px; }
  #tooltip .tt-label { color: #7088a0; }
  #tooltip .tt-value { color: #e0e8f0; font-variant-numeric: tabular-nums; }

  /* ── Legend ── */
  #legend {
    position: fixed; bottom: 24px; left: 24px; z-index: 10;
    font-size: 11px; color: #5c7090; pointer-events: none;
  }
  #legend .legend-title { margin-bottom: 6px; font-weight: 600; letter-spacing: 0.5px; }
  .gradient-bar {
    width: 160px; height: 10px; border-radius: 5px; margin-top: 4px;
    background: linear-gradient(90deg, #30123b, #433eb8, #1f96bf, #5ec962, #e9b615, #7a0403);
  }
  .gradient-labels {
    display: flex; justify-content: space-between; width: 160px;
    font-size: 10px; margin-top: 2px; color: #5c7090;
  }
  .cluster-legend { display: flex; flex-wrap: wrap; gap: 6px 12px; max-width: 400px; }
  .cluster-item { display: flex; align-items: center; gap: 5px; }
  .cluster-dot {
    width: 9px; height: 9px; border-radius: 50%; flex-shrink: 0;
    box-shadow: 0 0 6px currentColor;
  }

  /* ── Branding ── */
  #branding {
    position: fixed; bottom: 24px; right: 24px; z-index: 10;
    font-size: 11px; color: #2a3550; pointer-events: none;
    letter-spacing: 1px;
  }
</style>
</head>
<body>

<div id="canvas-container"></div>

<div id="info">
  <h1>BIOMNI_TITLE_INJECT</h1>
  <div class="stats">BIOMNI_STATS_INJECT</div>
</div>

<div id="controls">
  <label>Z-Axis Marker</label>
  <select id="z-select">
BIOMNI_Z_OPTIONS_INJECT
  </select>

  <label>Color By</label>
  <select id="color-select">
BIOMNI_COLOR_OPTIONS_INJECT
  </select>

  <label>Z Scale</label>
  <div class="range-row">
    <input type="range" id="z-scale" min="0" max="1" step="0.01" value="BIOMNI_Z_SCALE_INJECT">
    <span class="range-val" id="z-scale-val">BIOMNI_Z_SCALE_INJECT</span>
  </div>

  <label>Point Size</label>
  <div class="range-row">
    <input type="range" id="point-size" min="0.5" max="30" step="0.5" value="BIOMNI_POINT_SIZE_INJECT">
    <span class="range-val" id="point-size-val">BIOMNI_POINT_SIZE_INJECT</span>
  </div>

  <div class="toggle-row">
    <div class="toggle active" id="rotate-toggle">
      <div class="knob"></div>
    </div>
    <span class="toggle-label">Auto Rotate</span>
  </div>
</div>

<div id="tooltip"></div>
<div id="legend"></div>
<div id="branding">TARGET-ONCO</div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.162.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.162.0/examples/jsm/"
  }
}
</script>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ════════════════════════════════════════════════════
//  DATA
// ════════════════════════════════════════════════════
const DATA = BIOMNI_DATA_INJECT;
const MARKERS = BIOMNI_MARKERS_INJECT;
const HAS_CLUSTERS = BIOMNI_HAS_CLUSTERS_INJECT;
const HAS_PHENOTYPE = BIOMNI_HAS_PHENOTYPE_INJECT;
const N = DATA.x.length;

// ════════════════════════════════════════════════════
//  COLOR PALETTES
// ════════════════════════════════════════════════════
const PALETTE = [
  [1.00, 0.42, 0.42], [0.31, 0.80, 0.77], [0.27, 0.72, 0.82],
  [0.59, 0.81, 0.71], [1.00, 0.92, 0.65], [0.87, 0.63, 0.87],
  [0.60, 0.85, 0.78], [0.97, 0.86, 0.44], [0.73, 0.56, 0.81],
  [0.52, 0.76, 0.91], [0.97, 0.77, 0.44], [0.51, 0.88, 0.67],
  [0.95, 0.58, 0.54], [0.52, 0.57, 0.62], [0.45, 0.78, 0.71],
  [0.90, 0.60, 0.40], [0.68, 0.71, 0.75], [0.64, 0.89, 0.84],
  [0.98, 0.91, 0.62], [0.82, 0.71, 0.87],
];

function turboColor(t) {
  t = Math.max(0.0, Math.min(1.0, t));
  const r = 0.13572138 + t*(4.6153926 + t*(-42.66032258 + t*(132.13108234 + t*(-152.94239396 + t*59.28637943))));
  const g = 0.09140261 + t*(2.19418839 + t*(4.84296658  + t*(-14.18503333 + t*(4.27729857   + t*2.82956604))));
  const b = 0.10667330 + t*(12.64194608+ t*(-60.58204836+ t*(110.36276771 + t*(-89.90310912  + t*27.34824973))));
  return [Math.max(0,Math.min(1,r)), Math.max(0,Math.min(1,g)), Math.max(0,Math.min(1,b))];
}

// ════════════════════════════════════════════════════
//  HELPERS
// ════════════════════════════════════════════════════
function arrMin(a) { let m = Infinity;  for (let i=0;i<a.length;i++) if(a[i]<m) m=a[i]; return m; }
function arrMax(a) { let m = -Infinity; for (let i=0;i<a.length;i++) if(a[i]>m) m=a[i]; return m; }

function getRange(arr) { return [arrMin(arr), arrMax(arr)]; }

function rgbToHex(r, g, b) {
  const toHex = v => Math.round(v * 255).toString(16).padStart(2, '0');
  return '#' + toHex(r) + toHex(g) + toHex(b);
}

// ════════════════════════════════════════════════════
//  SCENE SETUP
// ════════════════════════════════════════════════════
const container = document.getElementById('canvas-container');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x080818);
scene.fog = new THREE.FogExp2(0x080818, 0.0006);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 10000);
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.4;
controls.maxDistance = 2000;
controls.minDistance = 30;

// ════════════════════════════════════════════════════
//  GRID
// ════════════════════════════════════════════════════
const gridHelper = new THREE.GridHelper(600, 30, 0x151530, 0x0e0e22);
gridHelper.position.y = -5;
scene.add(gridHelper);

// Subtle ambient light
scene.add(new THREE.AmbientLight(0x404060, 0.5));

// ════════════════════════════════════════════════════
//  POINT CLOUD
// ════════════════════════════════════════════════════
const geometry = new THREE.BufferGeometry();
const positions = new Float32Array(N * 3);
const colors    = new Float32Array(N * 3);
const sizes     = new Float32Array(N);

// Spatial normalization
const xArr = DATA.x, yArr = DATA.y;
const xMin = arrMin(xArr), xMax = arrMax(xArr);
const yMin = arrMin(yArr), yMax = arrMax(yArr);
const xRange = xMax - xMin || 1;
const yRange = yMax - yMin || 1;
const spatialScale = Math.max(xRange, yRange);

// State
let currentZMarker    = document.getElementById('z-select').value;
let currentColorMode  = document.getElementById('color-select').value;
let zScale    = parseFloat(document.getElementById('z-scale').value);
let pointSize = parseFloat(document.getElementById('point-size').value);

function updatePoints() {
  const zVals = DATA.markers[currentZMarker];
  const [zMin, zMax] = getRange(zVals);
  const zDataRange = zMax - zMin || 1;

  // Color setup
  let colorVals = null, cMin = 0, cMax = 1;
  const isCategorical = (currentColorMode === '__cluster__' || currentColorMode === '__phenotype__');

  if (!isCategorical && DATA.markers[currentColorMode]) {
    colorVals = DATA.markers[currentColorMode];
    [cMin, cMax] = getRange(colorVals);
    if (cMax === cMin) cMax = cMin + 1;
  }

  for (let i = 0; i < N; i++) {
    // Position: x, z-height, y  (Three.js Y is up)
    positions[i*3]     = ((xArr[i] - xMin) / spatialScale - 0.5) * 500;
    positions[i*3 + 1] = ((zVals[i] - zMin) / zDataRange) * zScale * 250;
    positions[i*3 + 2] = ((yArr[i] - yMin) / spatialScale - 0.5) * 500;

    // Size
    const area = DATA.area[i];
    sizes[i] = pointSize * (0.5 + (area / (DATA.maxArea || 1)) * 1.5);

    // Color
    let rgb;
    if (currentColorMode === '__cluster__' && DATA.cluster) {
      rgb = PALETTE[DATA.cluster[i] % PALETTE.length];
    } else if (currentColorMode === '__phenotype__' && DATA.phenotype) {
      rgb = PALETTE[DATA.phenotype[i] % PALETTE.length];
    } else if (colorVals) {
      const t = (colorVals[i] - cMin) / (cMax - cMin);
      rgb = turboColor(t);
    } else {
      const t = (zVals[i] - zMin) / zDataRange;
      rgb = turboColor(t);
    }
    colors[i*3]     = rgb[0];
    colors[i*3 + 1] = rgb[1];
    colors[i*3 + 2] = rgb[2];
  }

  geometry.setAttribute('position',    new THREE.BufferAttribute(positions, 3));
  geometry.setAttribute('customColor', new THREE.BufferAttribute(colors, 3));
  geometry.setAttribute('size',        new THREE.BufferAttribute(sizes, 1));
  geometry.attributes.position.needsUpdate = true;
  geometry.attributes.customColor.needsUpdate = true;
  geometry.attributes.size.needsUpdate = true;
  geometry.computeBoundingSphere();
}

// Custom shader: soft glowing circles with additive blending
const pointsMaterial = new THREE.ShaderMaterial({
  vertexShader: `
    attribute float size;
    attribute vec3 customColor;
    varying vec3 vColor;
    void main() {
      vColor = customColor;
      vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
      gl_PointSize = min(size * (500.0 / -mvPosition.z), 64.0);
      gl_Position = projectionMatrix * mvPosition;
    }
  `,
  fragmentShader: `
    varying vec3 vColor;
    void main() {
      float d = length(gl_PointCoord - vec2(0.5));
      if (d > 0.5) discard;
      float alpha = 1.0 - smoothstep(0.18, 0.5, d);
      gl_FragColor = vec4(vColor, alpha * 0.82);
    }
  `,
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
});

updatePoints();
const pointCloud = new THREE.Points(geometry, pointsMaterial);
scene.add(pointCloud);

// Camera initial position
camera.position.set(150, 130, 150);
camera.lookAt(0, 40, 0);
controls.target.set(0, 40, 0);

// ════════════════════════════════════════════════════
//  UI EVENT HANDLERS
// ════════════════════════════════════════════════════
document.getElementById('z-select').addEventListener('change', e => {
  currentZMarker = e.target.value;
  updatePoints();
  updateLegend();
});

document.getElementById('color-select').addEventListener('change', e => {
  currentColorMode = e.target.value;
  updatePoints();
  updateLegend();
});

document.getElementById('z-scale').addEventListener('input', e => {
  zScale = parseFloat(e.target.value);
  document.getElementById('z-scale-val').textContent = zScale.toFixed(2);
  updatePoints();
});

document.getElementById('point-size').addEventListener('input', e => {
  pointSize = parseFloat(e.target.value);
  document.getElementById('point-size-val').textContent = pointSize.toFixed(1);
  updatePoints();
});

document.getElementById('rotate-toggle').addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  document.getElementById('rotate-toggle').classList.toggle('active');
});

// ════════════════════════════════════════════════════
//  TOOLTIP (Raycaster)
// ════════════════════════════════════════════════════
const raycaster = new THREE.Raycaster();
raycaster.params.Points.threshold = 4;
const mouse = new THREE.Vector2();
const tooltip = document.getElementById('tooltip');
let hoveredIndex = -1;

renderer.domElement.addEventListener('mousemove', e => {
  mouse.x =  (e.clientX / window.innerWidth)  * 2 - 1;
  mouse.y = -(e.clientY / window.innerHeight) * 2 + 1;
  raycaster.setFromCamera(mouse, camera);
  const hits = raycaster.intersectObject(pointCloud);

  if (hits.length > 0) {
    const idx = hits[0].index;
    if (idx !== hoveredIndex) {
      hoveredIndex = idx;
      let html = '<div class="tt-header">Cell ' + DATA.cellId[idx] + '</div>';
      html += '<div class="tt-row"><span class="tt-label">Position</span><span class="tt-value">' +
              DATA.x[idx].toFixed(1) + ', ' + DATA.y[idx].toFixed(1) + '</span></div>';
      if (DATA.cluster !== null) {
        const cl = DATA.clusterLabels ? DATA.clusterLabels[DATA.cluster[idx]] : DATA.cluster[idx];
        html += '<div class="tt-row"><span class="tt-label">Cluster</span><span class="tt-value">' + cl + '</span></div>';
      }
      if (DATA.phenotype !== null) {
        const ph = DATA.phenotypeLabels ? DATA.phenotypeLabels[DATA.phenotype[idx]] : DATA.phenotype[idx];
        html += '<div class="tt-row"><span class="tt-label">Phenotype</span><span class="tt-value">' + ph + '</span></div>';
      }
      html += '<div class="tt-row"><span class="tt-label">' + currentZMarker + '</span><span class="tt-value">' +
              DATA.markers[currentZMarker][idx].toFixed(1) + '</span></div>';
      html += '<div class="tt-row"><span class="tt-label">Area</span><span class="tt-value">' +
              DATA.area[idx].toFixed(0) + '</span></div>';
      tooltip.innerHTML = html;
    }
    tooltip.style.display = 'block';
    tooltip.style.left = (e.clientX + 16) + 'px';
    tooltip.style.top  = (e.clientY + 16) + 'px';
  } else {
    tooltip.style.display = 'none';
    hoveredIndex = -1;
  }
});

renderer.domElement.addEventListener('mouseleave', () => {
  tooltip.style.display = 'none';
  hoveredIndex = -1;
});

// ════════════════════════════════════════════════════
//  LEGEND
// ════════════════════════════════════════════════════
function updateLegend() {
  const legend = document.getElementById('legend');

  if (currentColorMode === '__cluster__' && DATA.cluster) {
    const labels = DATA.clusterLabels || [...new Set(DATA.cluster)].sort((a,b)=>a-b);
    let html = '<div class="legend-title">Cluster</div><div class="cluster-legend">';
    labels.forEach((label, i) => {
      const rgb = PALETTE[i % PALETTE.length];
      const hex = rgbToHex(rgb[0], rgb[1], rgb[2]);
      html += '<span class="cluster-item"><span class="cluster-dot" style="background:'+hex+';color:'+hex+'"></span>'+label+'</span>';
    });
    html += '</div>';
    legend.innerHTML = html;

  } else if (currentColorMode === '__phenotype__' && DATA.phenotype) {
    const labels = DATA.phenotypeLabels || [...new Set(DATA.phenotype)].sort((a,b)=>a-b);
    let html = '<div class="legend-title">Phenotype</div><div class="cluster-legend">';
    labels.forEach((label, i) => {
      const rgb = PALETTE[i % PALETTE.length];
      const hex = rgbToHex(rgb[0], rgb[1], rgb[2]);
      html += '<span class="cluster-item"><span class="cluster-dot" style="background:'+hex+';color:'+hex+'"></span>'+label+'</span>';
    });
    html += '</div>';
    legend.innerHTML = html;

  } else {
    const marker = DATA.markers[currentColorMode] ? currentColorMode : currentZMarker;
    const vals = DATA.markers[marker];
    const [vMin, vMax] = getRange(vals);
    legend.innerHTML =
      '<div class="legend-title">' + marker + '</div>' +
      '<div class="gradient-bar"></div>' +
      '<div class="gradient-labels"><span>' + vMin.toFixed(0) + '</span><span>' + vMax.toFixed(0) + '</span></div>';
  }
}
updateLegend();

// ════════════════════════════════════════════════════
//  RESIZE
// ════════════════════════════════════════════════════
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ════════════════════════════════════════════════════
//  RENDER LOOP
// ════════════════════════════════════════════════════
function animate() {
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>'''
