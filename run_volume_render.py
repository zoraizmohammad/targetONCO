#!/usr/bin/env python
"""Generate an AGAVE-style pseudo-3D volume render from a multi-channel OME-TIFF.

Usage:
    # Auto-select channels from OME metadata
    python run_volume_render.py exemplar-002.ome.tif

    # Specify channels manually (index:name:hexcolor)
    python run_volume_render.py exemplar-002.ome.tif \
        --ch 0:HOECHST:#4488ff \
        --ch 10:CD8:#00ff80 \
        --ch 18:PD-L1:#ff3366 \
        --ch 38:Cytokeratin:#ff5933

    # Adjust rendering
    python run_volume_render.py image.ome.tif --angle 35 --brightness 2.0 --glow 0.5
"""

import argparse
import platform
import subprocess
import sys


def parse_channel(s: str) -> tuple[int, str, str]:
    """Parse 'index:name:color' string."""
    parts = s.split(':')
    if len(parts) == 3:
        return int(parts[0]), parts[1], parts[2]
    elif len(parts) == 2:
        return int(parts[0]), parts[1], None
    else:
        return int(parts[0]), f'Channel {parts[0]}', None


def main():
    parser = argparse.ArgumentParser(
        description="AGAVE-style pseudo-3D volume render from multi-channel OME-TIFF",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Channel format: index:name:hexcolor
  e.g. --ch 0:HOECHST:#4488ff --ch 10:CD8:#00ff80

If no --ch flags are given, channels are auto-selected from OME metadata
(picks DAPI, CD8, PD-L1, Cytokeratin, etc. if found).
        """,
    )
    parser.add_argument("image_path", help="Path to multi-channel OME-TIFF")
    parser.add_argument("-o", "--output", default=None,
                        help="Output path (default: auto based on format)")
    parser.add_argument("--html", action="store_true",
                        help="Generate interactive 3D HTML instead of static PNG")
    parser.add_argument("--ch", action="append", metavar="IDX:NAME:COLOR",
                        help="Channel to render (repeatable). Format: index:name:#hexcolor")
    parser.add_argument("--slices", type=int, default=32,
                        help="Number of pseudo Z-slices (default: 32)")
    parser.add_argument("--angle", type=float, default=25.0,
                        help="Viewing angle in degrees (default: 25)")
    parser.add_argument("--downsample", type=int, default=None,
                        help="Spatial downsample factor (default: 4 for PNG, 16 for HTML)")
    parser.add_argument("--brightness", type=float, default=1.5,
                        help="Brightness multiplier (default: 1.5)")
    parser.add_argument("--glow", type=float, default=0.4,
                        help="Glow/bloom strength 0-1 (default: 0.4)")
    parser.add_argument("--title", default="Target-ONCO Volume Render",
                        help="Title text (default: 'Target-ONCO Volume Render')")
    parser.add_argument("--no-title", action="store_true",
                        help="Disable title text")
    parser.add_argument("--no-open", action="store_true",
                        help="Don't open the result in browser/viewer")
    args = parser.parse_args()

    # Parse channel specs
    channels = None
    if args.ch:
        from biomni.tool.volume_render import MARKER_COLORS
        default_colors = MARKER_COLORS['_default']
        channels = {}
        for i, ch_str in enumerate(args.ch):
            idx, name, color = parse_channel(ch_str)
            if color is None:
                # Try to look up by name
                color = MARKER_COLORS.get(name, default_colors[i % len(default_colors)])
            channels[idx] = (name, color)

    # Resolve downsample default based on mode
    ds = args.downsample if args.downsample else (16 if args.html else 4)

    if args.html:
        # ── Interactive 3D HTML ──
        output = args.output or "data/visualization/volume_3d.html"
        from biomni.tool.volume_render import generate_interactive_volume_render

        log = generate_interactive_volume_render(
            image_path=args.image_path,
            output_path=output,
            channels=channels,
            n_slices=args.slices,
            downsample=ds,
            brightness=args.brightness,
            title=None if args.no_title else args.title,
        )
    else:
        # ── Static PNG ──
        output = args.output or "data/visualization/volume_render.png"
        from biomni.tool.volume_render import generate_pseudo_volume_render

        log = generate_pseudo_volume_render(
            image_path=args.image_path,
            output_path=output,
            channels=channels,
            n_slices=args.slices,
            viewing_angle=args.angle,
            downsample=ds,
            brightness=args.brightness,
            glow_strength=args.glow,
            title=None if args.no_title else args.title,
        )

    print(log)

    if not args.no_open:
        import os
        abs_path = os.path.abspath(output)
        if platform.system() == "Darwin":
            subprocess.run(["open", abs_path])
        elif platform.system() == "Linux":
            subprocess.run(["xdg-open", abs_path])
        else:
            subprocess.run(["start", abs_path], shell=True)


if __name__ == "__main__":
    main()
