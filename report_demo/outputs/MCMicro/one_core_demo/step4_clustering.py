#!/usr/bin/env python3
"""
Step 4: Perform unsupervised clustering on quantification data
"""

import os
from biomni.tool.clustering import cluster_cells

# Configuration
CSV_PATH = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/quantification/1_cell.csv'
OUTPUT_DIR = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/clustering'

print("=== Step 4: Clustering Analysis ===")
print(f"Input CSV: {CSV_PATH}")
print(f"Output directory: {OUTPUT_DIR}")

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Define key markers for clustering - focus on cell type-specific markers
# Exclude background channels and DNA channels for cleaner clustering
key_markers = [
    'CD45',    # Pan-leukocyte marker
    'CD3D',    # T cell marker
    'CD4',     # Helper T cell marker
    'CD8A',    # Cytotoxic T cell marker
    'CD14',    # Monocyte/Macrophage marker
    'CD163',   # M2 Macrophage marker
    'CD11B',   # Myeloid marker
    'CD31',    # Endothelial marker
    'ECAD',    # Epithelial marker
    'KERATIN', # Epithelial marker
    'CD66B',   # Neutrophil marker
    'FOXP3',   # Regulatory T cell marker
    'IBA1',    # Microglia/Macrophage marker
    'SMA',     # Smooth muscle actin
    'CD16',    # NK cell/Neutrophil marker
    'CD57',    # NK cell marker
    'ELANE',   # Neutrophil elastase
    'LDH',     # Metabolic marker
    'VDAC1',   # Mitochondrial marker
    'NCAM',    # Neural cell adhesion molecule
]

# Perform clustering using Leiden algorithm
result = cluster_cells(
    csv_path=CSV_PATH,
    method='leiden',
    resolution=0.8,  # Moderate resolution for reasonable cluster count
    nearest_neighbors=50,  # More neighbors for robust clustering in large dataset
    use_markers=key_markers,
    output_dir=OUTPUT_DIR,
    output_prefix='1_cell_clustered',
    random_state=42,
    container_runtime='auto'
)

print("=== Clustering Complete ===")
print(result)

# Check output files
print("\n=== Output Files ===")
for file in sorted(os.listdir(OUTPUT_DIR)):
    filepath = os.path.join(OUTPUT_DIR, file)
    if os.path.isfile(filepath):
        size_mb = os.path.getsize(filepath) / (1024 * 1024)
        print(f"{file}: {size_mb:.1f} MB")

# Quick preview of clustering results
import pandas as pd
try:
    # Look for the clustered CSV file
    csv_files = [f for f in os.listdir(OUTPUT_DIR) if f.endswith('_cells.csv')]
    if csv_files:
        clustered_csv = os.path.join(OUTPUT_DIR, csv_files[0])
        df = pd.read_csv(clustered_csv)
        print(f"\n=== Clustering Results Preview ===")
        print(f"Total cells: {len(df)}")
        if 'cluster' in df.columns:
            cluster_counts = df['cluster'].value_counts().sort_index()
            print(f"Number of clusters: {len(cluster_counts)}")
            print("\nCluster size distribution:")
            for cluster, count in cluster_counts.head(10).items():
                print(f"  Cluster {cluster}: {count} cells ({count/len(df)*100:.1f}%)")
        else:
            print("No 'cluster' column found in output CSV")
except Exception as e:
    print(f"Error reading clustering results: {e}")