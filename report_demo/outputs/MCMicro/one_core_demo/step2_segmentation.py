#!/usr/bin/env python3
"""
Step 2: Cell segmentation using S3segmenter
"""

import os
from biomni.tool.segmentation_s3segmenter import segment_cells

# Configuration
INPUT_IMAGE = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/dearray_1/1.ome.tif'
PROBABILITY_MAPS_DIR = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/probability_maps'
OUTPUT_DIR = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/segmentation'

print("=== Step 2: Cell Segmentation with S3segmenter ===")
print(f"Input image: {INPUT_IMAGE}")
print(f"Probability maps directory: {PROBABILITY_MAPS_DIR}")
print(f"Output directory: {OUTPUT_DIR}")

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Perform segmentation with whole-cell segmentation
# Based on the markers.csv, we have several membrane/surface markers:
# CD45 (channel 24), CD31 (channel 16), CD3D (channel 15), ECAD (channel 30)
# Let's use CD45 (immune marker) and ECAD (epithelial marker) for cytoplasm detection
result = segment_cells(
    input_image=INPUT_IMAGE,
    probability_maps_dir=PROBABILITY_MAPS_DIR,
    output_dir=OUTPUT_DIR,
    crop_method='noCrop',
    mask_type='tissue',
    nuclei_region='watershedContourInt',
    nuclei_filter='IntPM',
    segment_cytoplasm=True,  # Enable whole-cell segmentation
    cytoplasm_channels=[24, 30],  # CD45 and ECAD channels for cytoplasm boundary
    cyto_method='distanceTransform',
    cyto_dilation=5,
    tissue_mask_channel=1,  # DNA channel for tissue mask
    container_runtime='auto'
)

print("=== Cell Segmentation Complete ===")
print(result)

# Check output files
print("\n=== Output Files ===")
for root, dirs, files in os.walk(OUTPUT_DIR):
    for file in sorted(files):
        filepath = os.path.join(root, file)
        if os.path.isfile(filepath):
            size_mb = os.path.getsize(filepath) / (1024 * 1024)
            relative_path = os.path.relpath(filepath, OUTPUT_DIR)
            print(f"{relative_path}: {size_mb:.1f} MB")