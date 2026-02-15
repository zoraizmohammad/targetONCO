# 3D Cell Point Cloud Visualization

## Overview

Generate an interactive 3D visualization of single-cell spatial data. Each cell
is rendered as a glowing point in 3D space where x/y are the spatial coordinates
from the tissue and z (height) is a chosen marker intensity. The output is a
self-contained HTML file that opens in any modern browser.

## When to Use

- After quantification (mcquant) to visualize marker expression landscapes
- After clustering to show spatial distribution of cell clusters in 3D
- After phenotyping to highlight cell type neighborhoods
- Whenever the user asks for "3D", "visualization", "point cloud", or "cell atlas"

## Input Requirements

A CSV file with at minimum:
- **X_centroid** and **Y_centroid** (or centroidX/centroidY) — spatial coordinates
- **CellID** (or cellLabel) — cell identifier
- **Marker columns** — any numeric columns not in the metadata set
- **Area** (optional) — used for point size scaling
- **cluster** (optional) — from clustering step, enables cluster coloring
- **phenotype** (optional) — from phenotyping step, enables phenotype coloring

The standard mcquant CSV output works directly. The clustered CSV (from
`cluster_cells`) is ideal because it includes cluster labels for coloring.

## Tool Usage

```python
from biomni.tool.visualization import generate_3d_cell_visualization

# Basic usage with auto-detection
log = generate_3d_cell_visualization(
    csv_path='quantification/cells.csv',
    output_path='./visualization/cells_3d.html',
)

# With specific marker for z-axis and custom title
log = generate_3d_cell_visualization(
    csv_path='clustering/clustered_cells.csv',
    output_path='./visualization/tumor_landscape.html',
    z_column='CD8A',           # CD8+ T cells rise up
    color_column='cluster',    # color by cluster (auto-detected if present)
    title='Tumor Immune Landscape',
    z_scale=0.4,               # moderate height exaggeration
    point_size=5.0,            # slightly larger points
)
print(log)
```

## Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| csv_path | (required) | Path to single-cell CSV |
| output_path | `./visualization/cells_3d.html` | Output HTML file path |
| z_column | auto (highest CV marker) | Marker for z-axis height |
| color_column | auto (cluster > phenotype > z_column) | Column for point color |
| size_column | `Area` | Column for point size |
| title | `Target-ONCO 3D Cell Atlas` | Display title |
| point_size | 4.0 | Base point size multiplier |
| z_scale | 0.3 | Z-axis exaggeration (0=flat, 1=max) |

## Recommended Workflow

1. **Run the OncoPathology pipeline** (segmentation → quantification → clustering)
2. **Generate the 3D visualization** from the clustered CSV
3. **Open the HTML file** in a browser: `open ./visualization/cells_3d.html`

### Choosing Good z_column Values

For tumor-immune analysis, these markers create compelling 3D landscapes:
- **CD8A** — CD8+ T cells rise up, showing immune infiltration zones
- **PD-L1** / **PDL1** — immune checkpoint hotspots pop up
- **KERATIN** / **ECAD** — epithelial/tumor regions form elevated plateaus
- **CD45** — all immune cells elevated, showing immune neighborhoods
- **SMA** — stromal architecture becomes visible

### Choosing Good color_column Values

- **cluster** — best for showing spatial organization of cell populations
- **phenotype** — best when cell types are annotated
- Any marker — creates continuous heatmap (turbo colormap)

## Interactive Controls (in the HTML)

- **Z-Axis Marker dropdown** — switch which marker controls height
- **Color By dropdown** — switch between cluster, phenotype, or any marker
- **Z Scale slider** — flatten (0) or exaggerate (1) the z-axis live
- **Point Size slider** — adjust cell sizes
- **Auto Rotate toggle** — gentle spinning animation
- **Mouse** — drag to orbit, scroll to zoom, hover for cell tooltip

## Output

A single self-contained HTML file (~20-100 KB depending on cell count) that:
- Loads Three.js from CDN (requires internet for first load)
- Handles 100,000+ cells smoothly
- Works on any modern browser (Chrome, Firefox, Safari, Edge)
- No Docker, no server, no GPU required
