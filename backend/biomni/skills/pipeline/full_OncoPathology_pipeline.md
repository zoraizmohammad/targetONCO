# Full OncoPathology Pipeline Skill

Run the complete OncoPathology spatial proteomics pipeline: probability mapping → segmentation → quantification.

## IMPORTANT: Do NOT Dearray

**Do NOT run TMA dearraying (Coreograph/UNetCoreograph) unless the user explicitly asks for it.**
Process the full image directly through the pipeline. Dearraying splits a TMA into individual cores,
which results in tiny per-core CSVs. Most users want whole-image quantification.

## CRITICAL: Long-Running Tasks

**These tools run inside Docker/Singularity containers and process large images. They take 2–15+ minutes each.**

Rules:
- **NEVER** kill or stop a running tool because it seems slow. Wait for it to finish.
- **NEVER** set short timeouts. These are compute-heavy operations on multi-GB images.
- If you launch a background task, **wait for it to complete** before checking results. Poll at 60-second intervals.
- A task is done ONLY when the Python process exits (exit code 0). Do NOT assume it's done just because output files appear — the tool may still be writing or finalizing.
- If a tool fails, read the full error output before retrying.

---

## Step 1: Generate Probability Maps (UnMICST)

```python
from biomni.tool.segmentation_unmicst import generate_probability_maps

result = generate_probability_maps(
    input_image='/path/to/image.ome.tif',
    output_dir='/path/to/pipeline_output/',
    channel=0,            # Nuclear/DAPI channel (0-indexed). Check markers.csv to find it.
    model='unmicst-solo',  # Default, DNA-only model
    scaling_factor=1.0,    # Override if pixel size differs from 0.65 µm/px
)
print(result)
```

### Parameter reference
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| input_image | str | (required) | Path to OME-TIFF image |
| output_dir | str | (required) | Directory for output probability maps |
| channel | int | 1 | Nuclear channel (**1-indexed** in this tool) |
| model | str | 'unmicst-solo' | Model variant |
| scaling_factor | float | 1.0 | Scale factor for non-standard pixel sizes |

### Output files
- `{image_name}_ContoursPM_0.tif` — nuclei contours probability map
- `{image_name}_NucleiPM_0.tif` — nuclei foreground probability map

**⏱ Expected runtime: 3–10 minutes for large images. Do NOT interrupt.**

---

## Step 2: Cell Segmentation (S3segmenter)

```python
from biomni.tool.segmentation_s3segmenter import segment_cells

result = segment_cells(
    input_image='/path/to/image.ome.tif',
    probability_maps_dir='/path/to/pipeline_output/',   # Directory containing *ContoursPM* and *NucleiPM* files
    output_dir='/path/to/pipeline_output/segmentation/',
    segment_cytoplasm=True,        # IMPORTANT: Whole-cell segmentation captures membrane markers
    cytoplasm_channels=[2],        # A membrane marker channel (e.g., CD45, CD44). Check markers.csv.
    cyto_method='distanceTransform',
    cyto_dilation=5,
)
print(result)
```

### Parameter reference (key params only)
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| input_image | str | (required) | Original OME-TIFF image |
| probability_maps_dir | str | (required) | Directory with ContoursPM and NucleiPM files |
| output_dir | str | (required) | Directory for segmentation output |
| segment_cytoplasm | bool | False | Set True for whole-cell segmentation |
| cytoplasm_channels | list[int] | None | Channels for cytoplasm boundary detection |
| cyto_method | str | 'distanceTransform' | Cytoplasm expansion method |
| cyto_dilation | int | 5 | Dilation distance in pixels |
| nuclei_region | str | 'watershedContourInt' | Nuclei segmentation algorithm |
| crop_method | str | 'noCrop' | Use 'noCrop' for whole images, 'dearray' for TMA cores |

### Output files
- `{image_name}/cell.ome.tif` — whole-cell segmentation mask
- `{image_name}/nuclei.ome.tif` — nuclei-only segmentation mask

**⏱ Expected runtime: 3–15 minutes for large images. Do NOT interrupt.**

---

## Step 3: Quantification (mcquant)

```python
from biomni.tool.quantification import quantify_cells

result = quantify_cells(
    image_path='/path/to/image.ome.tif',          # NOTE: parameter is image_path, NOT input_image
    mask_paths=['/path/to/pipeline_output/segmentation/{image_name}/cell.ome.tif'],
    channel_names='/path/to/markers.csv',          # Path to markers.csv OR list of marker name strings
    output_dir='/path/to/pipeline_output/',
)
print(result)
```

### Parameter reference
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| image_path | str | (required) | Path to multi-channel OME-TIFF (**NOT** `input_image`) |
| mask_paths | str or list[str] | (required) | Path(s) to segmentation mask(s). Use `cell.ome.tif` for whole-cell. |
| channel_names | str or list[str] | (required) | Path to markers.csv OR list of channel name strings |
| output_dir | str | './quantification' | Directory for output CSV |

### Channel names from markers.csv
The `channel_names` parameter accepts a path to a CSV file. mcquant reads the `marker_name` column automatically. The number of marker names **must match** the number of channels in the image.

### Output files
- `{image_name}_cell.csv` — per-cell quantification CSV with CellID, marker intensities, X_centroid, Y_centroid, Area, etc.

**⏱ Expected runtime: 1–5 minutes. Do NOT interrupt.**

---

## Common Parameter Name Mistakes (AVOID THESE)

| ❌ Wrong | ✅ Correct | Function |
|----------|-----------|----------|
| `input_image` | `image_path` | `quantify_cells()` |
| `probability_map` | `probability_maps_dir` | `segment_cells()` |
| `nucleus_channel` | `channel` | `generate_probability_maps()` |
| `masks` | `mask_paths` | `quantify_cells()` |

**Always check function signatures with `help(function)` if unsure.**

---

## Full Pipeline Script Template

```python
import os
from biomni.tool.segmentation_unmicst import generate_probability_maps
from biomni.tool.segmentation_s3segmenter import segment_cells
from biomni.tool.quantification import quantify_cells

# Configuration
IMAGE = '/path/to/image.ome.tif'
OUTPUT_DIR = '/path/to/pipeline_output/'
MARKERS_CSV = '/path/to/markers.csv'
IMAGE_NAME = 'image'  # stem of the image filename without extension

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Step 1: Probability maps
print("=== Step 1: Generating probability maps ===")
pm_result = generate_probability_maps(
    input_image=IMAGE,
    output_dir=OUTPUT_DIR,
    channel=0,
)
print(pm_result)

# Step 2: Segmentation
print("=== Step 2: Cell segmentation ===")
seg_output = os.path.join(OUTPUT_DIR, 'segmentation')
seg_result = segment_cells(
    input_image=IMAGE,
    probability_maps_dir=OUTPUT_DIR,
    output_dir=seg_output,
    segment_cytoplasm=True,
    cytoplasm_channels=[2],
    cyto_method='distanceTransform',
    cyto_dilation=5,
)
print(seg_result)

# Step 3: Quantification
print("=== Step 3: Quantification ===")
cell_mask = os.path.join(seg_output, IMAGE_NAME, 'cell.ome.tif')
quant_result = quantify_cells(
    image_path=IMAGE,
    mask_paths=[cell_mask],
    channel_names=MARKERS_CSV,
    output_dir=OUTPUT_DIR,
)
print(quant_result)

print("=== Pipeline complete ===")
```

---

## Troubleshooting

1. **"No ContoursPM/NucleiPM found"** — Check that `output_dir` for probability maps matches `probability_maps_dir` for segmentation.
2. **Empty or tiny CSV** — Use `cell.ome.tif` (whole-cell mask), not `nuclei.ome.tif`. Nuclei-only misses membrane markers.
3. **Channel count mismatch** — Number of names in markers.csv must equal number of image channels. Check with `tifffile.imread(path).shape`.
4. **Container not found** — Ensure Docker Desktop is running (Mac) or Apptainer is available (HPC).
5. **Task seems stuck** — Large images (>1 GB) take 5–15 minutes per step. This is normal. **Do NOT kill the process.**
