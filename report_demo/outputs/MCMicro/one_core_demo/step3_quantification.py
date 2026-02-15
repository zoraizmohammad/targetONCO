#!/usr/bin/env python3
"""
Step 3: Quantify cells using mcquant
"""

import os
from biomni.tool.quantification import quantify_cells

# Configuration
IMAGE_PATH = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/dearray_1/1.ome.tif'
MASK_PATH = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/segmentation/1/cell.ome.tif'
MARKERS_CSV = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/markers.csv'
OUTPUT_DIR = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/quantification'

print("=== Step 3: Cell Quantification with mcquant ===")
print(f"Image path: {IMAGE_PATH}")
print(f"Mask path: {MASK_PATH}")
print(f"Markers CSV: {MARKERS_CSV}")
print(f"Output directory: {OUTPUT_DIR}")

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Perform quantification
result = quantify_cells(
    image_path=IMAGE_PATH,
    mask_paths=[MASK_PATH],  # Use whole-cell mask for comprehensive marker capture
    channel_names=MARKERS_CSV,  # Path to markers.csv
    output_dir=OUTPUT_DIR,
    intensity_props=['intensity_mean', 'intensity_median', 'intensity_sum'],  # Get multiple intensity metrics
    container_runtime='auto'
)

print("=== Cell Quantification Complete ===")
print(result)

# Check output files
print("\n=== Output Files ===")
for file in sorted(os.listdir(OUTPUT_DIR)):
    filepath = os.path.join(OUTPUT_DIR, file)
    if os.path.isfile(filepath):
        size_mb = os.path.getsize(filepath) / (1024 * 1024)
        print(f"{file}: {size_mb:.1f} MB")

# Show a preview of the quantification data
import pandas as pd
try:
    csv_files = [f for f in os.listdir(OUTPUT_DIR) if f.endswith('.csv')]
    if csv_files:
        csv_path = os.path.join(OUTPUT_DIR, csv_files[0])
        df = pd.read_csv(csv_path)
        print(f"\n=== Data Preview: {csv_files[0]} ===")
        print(f"Shape: {df.shape}")
        print(f"Columns: {list(df.columns)}")
        print("\nFirst 5 rows:")
        print(df.head())
        print(f"\nSummary stats for key markers:")
        marker_cols = [col for col in df.columns if not col.startswith(('CellID', 'X_', 'Y_', 'Area', 'MajorAxisLength', 'MinorAxisLength', 'Eccentricity', 'Solidity', 'Extent', 'Orientation'))]
        if len(marker_cols) > 5:
            marker_cols = marker_cols[:5]  # Show first 5 markers
        print(df[marker_cols].describe())
except Exception as e:
    print(f"Error reading CSV: {e}")