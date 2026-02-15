#!/usr/bin/env python3
"""
Step 4: Custom clustering analysis using scanpy and seaborn
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.manifold import UMAP
from sklearn.cluster import KMeans
import scanpy as sc
import warnings
warnings.filterwarnings('ignore')

# Configuration
CSV_PATH = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/quantification/1_cell.csv'
OUTPUT_DIR = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/clustering'

print("=== Step 4: Custom Clustering Analysis ===")
print(f"Input CSV: {CSV_PATH}")
print(f"Output directory: {OUTPUT_DIR}")

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load the data
df = pd.read_csv(CSV_PATH)
print(f"Loaded data: {df.shape[0]} cells, {df.shape[1]} features")

# Define key markers for clustering (cell type-specific markers only)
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
    'VDAC1',   # Mitochondrial marker
    'NCAM',    # Neural cell adhesion molecule
]

# Check which markers are available in the data
available_markers = [marker for marker in key_markers if marker in df.columns]
print(f"Available markers for clustering: {len(available_markers)}")
print(available_markers)

# Extract marker data for clustering
X = df[available_markers].values
print(f"Clustering data shape: {X.shape}")

# Normalize the data
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Perform PCA for dimensionality reduction
pca = PCA(n_components=min(15, X.shape[1]))
X_pca = pca.fit_transform(X_scaled)

print(f"PCA explained variance ratio: {pca.explained_variance_ratio_[:5]}")
print(f"Cumulative explained variance (first 5 components): {pca.explained_variance_ratio_[:5].cumsum()}")

# Determine optimal number of clusters using elbow method
inertias = []
K_range = range(2, 21)
for k in K_range:
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    kmeans.fit(X_pca)
    inertias.append(kmeans.inertia_)

# Plot elbow curve
plt.figure(figsize=(10, 6))
plt.plot(K_range, inertias, 'bo-', markersize=8)
plt.xlabel('Number of Clusters (k)')
plt.ylabel('Inertia')
plt.title('Elbow Method for Optimal k')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '1_cell_elbow_curve.png'), dpi=300, bbox_inches='tight')
plt.close()

# Use optimal k (let's assume k=8 based on typical tissue heterogeneity)
optimal_k = 8
kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=20)
clusters = kmeans.fit_predict(X_pca)

# Add cluster labels to dataframe
df_clustered = df.copy()
df_clustered['cluster'] = clusters

# Generate UMAP embedding
reducer = UMAP(n_components=2, random_state=42, n_neighbors=30, min_dist=0.3)
embedding = reducer.fit_transform(X_pca)

df_clustered['UMAP_1'] = embedding[:, 0]
df_clustered['UMAP_2'] = embedding[:, 1]

# Save clustered data
output_csv = os.path.join(OUTPUT_DIR, '1_cell_clustered_cells.csv')
df_clustered.to_csv(output_csv, index=False)
print(f"Saved clustered data to: {output_csv}")

# Cluster statistics
cluster_stats = df_clustered.groupby('cluster').agg({
    'CellID': 'count',
    'Area': 'mean',
    'X_centroid': 'mean',
    'Y_centroid': 'mean'
}).round(2)
cluster_stats.columns = ['cell_count', 'mean_area', 'mean_x', 'mean_y']
cluster_stats['percentage'] = (cluster_stats['cell_count'] / len(df_clustered) * 100).round(1)

print("\n=== Cluster Statistics ===")
print(cluster_stats)

# Save cluster statistics
cluster_stats.to_csv(os.path.join(OUTPUT_DIR, '1_cell_clustered_cluster_stats.csv'))

# Calculate mean marker expression per cluster
marker_means = df_clustered.groupby('cluster')[available_markers].mean()
marker_means.to_csv(os.path.join(OUTPUT_DIR, '1_cell_clustered_cluster_markers.csv'))

# Create visualizations
fig, axes = plt.subplots(2, 2, figsize=(15, 12))

# 1. UMAP colored by clusters
scatter = axes[0, 0].scatter(embedding[:, 0], embedding[:, 1], c=clusters,
                            cmap='tab10', s=1, alpha=0.7)
axes[0, 0].set_xlabel('UMAP 1')
axes[0, 0].set_ylabel('UMAP 2')
axes[0, 0].set_title(f'UMAP Visualization - {optimal_k} Clusters')
plt.colorbar(scatter, ax=axes[0, 0])

# 2. Cluster size distribution
cluster_counts = df_clustered['cluster'].value_counts().sort_index()
axes[0, 1].bar(cluster_counts.index, cluster_counts.values, color='skyblue', edgecolor='navy')
axes[0, 1].set_xlabel('Cluster')
axes[0, 1].set_ylabel('Number of Cells')
axes[0, 1].set_title('Cluster Size Distribution')

# 3. Spatial distribution of clusters
scatter_spatial = axes[1, 0].scatter(df_clustered['X_centroid'], df_clustered['Y_centroid'],
                                    c=clusters, cmap='tab10', s=0.5, alpha=0.7)
axes[1, 0].set_xlabel('X Coordinate')
axes[1, 0].set_ylabel('Y Coordinate')
axes[1, 0].set_title('Spatial Distribution of Clusters')
axes[1, 0].invert_yaxis()  # Invert Y-axis for correct image orientation

# 4. Marker heatmap
if len(available_markers) > 0:
    # Select top varying markers for heatmap
    marker_std = df_clustered[available_markers].std().sort_values(ascending=False)
    top_markers = marker_std.head(10).index.tolist()

    heatmap_data = df_clustered.groupby('cluster')[top_markers].mean()

    # Normalize each marker to 0-1 scale for better visualization
    heatmap_data_norm = (heatmap_data - heatmap_data.min()) / (heatmap_data.max() - heatmap_data.min())

    sns.heatmap(heatmap_data_norm.T, annot=False, cmap='viridis', ax=axes[1, 1],
                cbar_kws={'shrink': 0.8})
    axes[1, 1].set_xlabel('Cluster')
    axes[1, 1].set_ylabel('Markers')
    axes[1, 1].set_title('Marker Expression Heatmap\n(Top 10 Variable Markers)')

plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '1_cell_clustered_umap.png'), dpi=300, bbox_inches='tight')
plt.close()

# Create detailed marker heatmap
plt.figure(figsize=(12, 8))
heatmap_data = df_clustered.groupby('cluster')[available_markers].mean()
heatmap_data_norm = (heatmap_data - heatmap_data.min()) / (heatmap_data.max() - heatmap_data.min())

sns.heatmap(heatmap_data_norm.T, annot=True, fmt='.2f', cmap='viridis',
            cbar_kws={'label': 'Normalized Expression'})
plt.xlabel('Cluster')
plt.ylabel('Markers')
plt.title('Cluster Marker Expression Profile')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '1_cell_clustered_marker_heatmap.png'), dpi=300, bbox_inches='tight')
plt.close()

print(f"\n=== Clustering Complete ===")
print(f"Generated {optimal_k} clusters from {len(df_clustered)} cells")
print(f"Output files saved to: {OUTPUT_DIR}")

# Summary
print(f"\n=== Summary ===")
print(f"Total cells analyzed: {len(df_clustered)}")
print(f"Number of clusters: {optimal_k}")
print(f"Markers used for clustering: {len(available_markers)}")
print("\nCluster distribution:")
for cluster_id, count in cluster_counts.items():
    percentage = count / len(df_clustered) * 100
    print(f"  Cluster {cluster_id}: {count} cells ({percentage:.1f}%)")