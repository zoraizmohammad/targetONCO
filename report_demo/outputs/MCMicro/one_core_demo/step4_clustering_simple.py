#!/usr/bin/env python3
"""
Step 4: Simplified clustering analysis using sklearn and matplotlib
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import warnings
warnings.filterwarnings('ignore')

# Configuration
CSV_PATH = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/quantification/1_cell.csv'
OUTPUT_DIR = '/Users/yuansir/projects/biomni_standalone/backend/biomni/data/demo_1/clustering'

print("=== Step 4: Simplified Clustering Analysis ===")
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

# Perform PCA for dimensionality reduction and visualization
pca = PCA(n_components=min(10, X.shape[1]))
X_pca = pca.fit_transform(X_scaled)

print(f"PCA explained variance ratio: {pca.explained_variance_ratio_[:5]}")
print(f"Cumulative explained variance (first 5 components): {pca.explained_variance_ratio_[:5].cumsum()}")

# Determine optimal number of clusters using elbow method and silhouette score
K_range = range(3, 15)
inertias = []
silhouette_scores = []

for k in K_range:
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = kmeans.fit_predict(X_pca)
    inertias.append(kmeans.inertia_)
    silhouette_avg = silhouette_score(X_pca, labels)
    silhouette_scores.append(silhouette_avg)

# Find optimal k based on silhouette score
optimal_k = K_range[np.argmax(silhouette_scores)]
print(f"Optimal number of clusters based on silhouette score: {optimal_k}")

# Plot evaluation metrics
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))

# Elbow curve
ax1.plot(K_range, inertias, 'bo-', markersize=8)
ax1.set_xlabel('Number of Clusters (k)')
ax1.set_ylabel('Inertia')
ax1.set_title('Elbow Method for Optimal k')
ax1.grid(True, alpha=0.3)

# Silhouette score
ax2.plot(K_range, silhouette_scores, 'ro-', markersize=8)
ax2.set_xlabel('Number of Clusters (k)')
ax2.set_ylabel('Silhouette Score')
ax2.set_title('Silhouette Score vs Number of Clusters')
ax2.axvline(x=optimal_k, color='red', linestyle='--', alpha=0.7, label=f'Optimal k={optimal_k}')
ax2.legend()
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '1_cell_clustering_evaluation.png'), dpi=300, bbox_inches='tight')
plt.close()

# Perform final clustering with optimal k
kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=20)
clusters = kmeans.fit_predict(X_pca)

# Add cluster labels to dataframe
df_clustered = df.copy()
df_clustered['cluster'] = clusters

# Add PCA coordinates for visualization
df_clustered['PCA_1'] = X_pca[:, 0]
df_clustered['PCA_2'] = X_pca[:, 1]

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

# Create comprehensive visualizations
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 1. PCA colored by clusters
scatter = axes[0, 0].scatter(X_pca[:, 0], X_pca[:, 1], c=clusters,
                            cmap='tab20', s=3, alpha=0.7)
axes[0, 0].set_xlabel('PCA 1')
axes[0, 0].set_ylabel('PCA 2')
axes[0, 0].set_title(f'PCA Visualization - {optimal_k} Clusters')
plt.colorbar(scatter, ax=axes[0, 0])

# 2. Cluster size distribution
cluster_counts = df_clustered['cluster'].value_counts().sort_index()
bars = axes[0, 1].bar(cluster_counts.index, cluster_counts.values,
                     color=plt.cm.tab20(np.linspace(0, 1, len(cluster_counts))),
                     edgecolor='black', linewidth=0.5)
axes[0, 1].set_xlabel('Cluster')
axes[0, 1].set_ylabel('Number of Cells')
axes[0, 1].set_title('Cluster Size Distribution')
# Add count labels on bars
for bar, count in zip(bars, cluster_counts.values):
    axes[0, 1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + count*0.01,
                   str(count), ha='center', va='bottom', fontsize=8)

# 3. Spatial distribution of clusters
scatter_spatial = axes[1, 0].scatter(df_clustered['X_centroid'], df_clustered['Y_centroid'],
                                    c=clusters, cmap='tab20', s=1, alpha=0.8)
axes[1, 0].set_xlabel('X Coordinate')
axes[1, 0].set_ylabel('Y Coordinate')
axes[1, 0].set_title('Spatial Distribution of Clusters')
axes[1, 0].invert_yaxis()  # Invert Y-axis for correct image orientation

# 4. Top variable markers
marker_variance = df_clustered[available_markers].var().sort_values(ascending=False)
top_variable_markers = marker_variance.head(8)
axes[1, 1].barh(range(len(top_variable_markers)), top_variable_markers.values,
                color='lightcoral', edgecolor='darkred')
axes[1, 1].set_yticks(range(len(top_variable_markers)))
axes[1, 1].set_yticklabels(top_variable_markers.index)
axes[1, 1].set_xlabel('Variance')
axes[1, 1].set_title('Top Variable Markers')

plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '1_cell_clustered_overview.png'), dpi=300, bbox_inches='tight')
plt.close()

# Create detailed marker heatmap
plt.figure(figsize=(14, 10))
heatmap_data = df_clustered.groupby('cluster')[available_markers].mean()

# Normalize each marker to 0-1 scale for better visualization
heatmap_data_norm = (heatmap_data - heatmap_data.min()) / (heatmap_data.max() - heatmap_data.min())

sns.heatmap(heatmap_data_norm.T, annot=True, fmt='.2f', cmap='viridis',
            cbar_kws={'label': 'Normalized Expression'},
            linewidths=0.5, square=True)
plt.xlabel('Cluster')
plt.ylabel('Markers')
plt.title('Cluster Marker Expression Profile\n(Normalized to 0-1 scale)')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '1_cell_clustered_marker_heatmap.png'), dpi=300, bbox_inches='tight')
plt.close()

# Create individual marker distribution plots
n_markers = len(available_markers)
n_cols = 4
n_rows = (n_markers + n_cols - 1) // n_cols

fig, axes = plt.subplots(n_rows, n_cols, figsize=(16, 4*n_rows))
axes = axes.flatten() if n_rows > 1 else [axes] if n_cols == 1 else axes

for i, marker in enumerate(available_markers):
    if i < len(axes):
        for cluster_id in sorted(df_clustered['cluster'].unique()):
            cluster_data = df_clustered[df_clustered['cluster'] == cluster_id][marker]
            axes[i].hist(cluster_data, alpha=0.6, label=f'Cluster {cluster_id}', bins=30)
        axes[i].set_xlabel(f'{marker} Expression')
        axes[i].set_ylabel('Cell Count')
        axes[i].set_title(f'{marker} Distribution by Cluster')
        axes[i].legend(bbox_to_anchor=(1.05, 1), loc='upper left')

# Hide unused subplots
for i in range(len(available_markers), len(axes)):
    axes[i].set_visible(False)

plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '1_cell_marker_distributions.png'), dpi=300, bbox_inches='tight')
plt.close()

print(f"\n=== Clustering Complete ===")
print(f"Generated {optimal_k} clusters from {len(df_clustered)} cells")
print(f"Silhouette score: {silhouette_scores[optimal_k-K_range[0]]:.3f}")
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

# Generate a simple analysis summary
analysis_summary = {
    "total_cells": len(df_clustered),
    "num_clusters": optimal_k,
    "markers_used": available_markers,
    "silhouette_score": float(silhouette_scores[optimal_k-K_range[0]]),
    "cluster_distribution": {int(k): int(v) for k, v in cluster_counts.items()}
}

import json
with open(os.path.join(OUTPUT_DIR, '1_cell_clustering_summary.json'), 'w') as f:
    json.dump(analysis_summary, f, indent=2)

print(f"Analysis summary saved to clustering_summary.json")