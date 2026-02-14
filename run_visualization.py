#!/usr/bin/env python
"""Quick script to generate a 3D cell visualization from a CSV file.

Usage:
    python run_visualization.py data/1_cell.csv
    python run_visualization.py data/clustering/clustered_cells.csv --z CD8A --title "CD8+ T Cell Landscape"
    python run_visualization.py data/1_cell.csv --output my_viz.html --z-scale 0.5 --point-size 6
"""

import argparse
import subprocess
import sys
import platform


def main():
    parser = argparse.ArgumentParser(description="Generate 3D cell point cloud visualization")
    parser.add_argument("csv_path", nargs="?", default="data/002_B.csv", help="Path to single-cell CSV (mcquant or clustered)")
    parser.add_argument("--output", "-o", default="data/visualization/cells_3d.html", help="Output HTML path")
    parser.add_argument("--z", default="DNA_17", help="Marker column for z-axis height (default: DNA_17)")
    parser.add_argument("--color", default="DNA_22", help="Column for coloring (default: DNA_22)")
    parser.add_argument("--title", default="Target-ONCO 3D Cell Atlas", help="Visualization title")
    parser.add_argument("--z-scale", type=float, default=0.75, help="Z-axis exaggeration 0-1 (default: 0.75)")
    parser.add_argument("--point-size", type=float, default=15.0, help="Point size multiplier (default: 15.0)")
    parser.add_argument("--no-open", action="store_true", help="Don't open the browser automatically")
    args = parser.parse_args()

    from biomni.tool.visualization import generate_3d_cell_visualization

    log = generate_3d_cell_visualization(
        csv_path=args.csv_path,
        output_path=args.output,
        z_column=args.z,
        color_column=args.color,
        title=args.title,
        z_scale=args.z_scale,
        point_size=args.point_size,
    )
    print(log)

    if not args.no_open:
        import os
        abs_path = os.path.abspath(args.output)
        if platform.system() == "Darwin":
            subprocess.run(["open", abs_path])
        elif platform.system() == "Linux":
            subprocess.run(["xdg-open", abs_path])
        else:
            subprocess.run(["start", abs_path], shell=True)


if __name__ == "__main__":
    main()
