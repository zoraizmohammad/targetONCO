#!/usr/bin/env python3
"""
Step 1: Generate probability maps using UnMICST
"""

import os
from biomni.tool.segmentation_unmicst import generate_probability_maps

# Configuration
INPUT_IMAGE = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/dearray_1/1.ome.tif'
OUTPUT_DIR = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/probability_maps'

print("=== Step 1: Generating Probability Maps with UnMICST ===")
print(f"Input image: {INPUT_IMAGE}")
print(f"Output directory: {OUTPUT_DIR}")

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Generate probability maps
# Using channel 1 (1-indexed) which should be DNA/DAPI
result = generate_probability_maps(
    input_image=INPUT_IMAGE,
    output_dir=OUTPUT_DIR,
    channel=1,  # DNA/DAPI channel (1-indexed)
    model='unmicst-solo',  # DNA-only model
    scaling_factor=1.0,
    container_runtime='auto'
)

print("=== Probability Maps Generation Complete ===")
print(result)

# Check output files
print("\n=== Output Files ===")
output_files = os.listdir(OUTPUT_DIR)
for file in sorted(output_files):
    filepath = os.path.join(OUTPUT_DIR, file)
    if os.path.isfile(filepath):
        size_mb = os.path.getsize(filepath) / (1024 * 1024)
        print(f"{file}: {size_mb:.1f} MB")