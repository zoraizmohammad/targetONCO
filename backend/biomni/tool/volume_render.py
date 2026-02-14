"""
Pseudo-3D Volume Rendering (AGAVE-style).

Creates cinematic volume renders from multi-channel OME-TIFF images.
Takes 2D multiplexed microscopy data and creates a pseudo-3D volume
by duplicating into Z-slices with Gaussian attenuation, then renders
an oblique maximum intensity projection (MIP) with per-channel coloring
and a glow/bloom effect.

The output is a static PNG that looks like an AGAVE path-traced render —
"Pixar microscopy" in a single image.

Requires: tifffile, numpy, matplotlib (all already in project deps).
No Docker, no GPU, no external services.

NOTE: This tool is NOT registered in the agent's system prompt.
      Run it manually via run_volume_render.py.
"""

import os
from datetime import datetime

import numpy as np

# ── Preset colors for common markers (RGB float tuples) ──
MARKER_COLORS = {
    # Nuclear stains → blue
    'DAPI':       (0.27, 0.53, 1.00),
    'HOECHST':    (0.27, 0.53, 1.00),
    'HOECHST1':   (0.27, 0.53, 1.00),
    'DRAQ5':      (0.35, 0.45, 1.00),
    # T cells → green family
    'CD3':        (0.20, 1.00, 0.60),
    'CD8':        (0.00, 1.00, 0.50),
    'CD4':        (0.40, 0.95, 0.40),
    # Immune → yellow / orange
    'CD45':       (1.00, 0.82, 0.20),
    'CD68':       (1.00, 0.65, 0.20),
    'CD20':       (1.00, 0.50, 0.85),
    'CD11b':      (0.95, 0.70, 0.30),
    # Tumor / epithelial → red / orange
    'Cytokeratin':(1.00, 0.35, 0.20),
    'ECAD':       (1.00, 0.40, 0.25),
    'EGFR':       (1.00, 0.30, 0.30),
    # Checkpoint / functional → magenta / purple
    'PD-L1':      (1.00, 0.20, 0.45),
    'PD-1':       (0.90, 0.25, 0.60),
    'Ki67':       (0.85, 0.25, 1.00),
    'LAG-3':      (0.75, 0.30, 0.90),
    # Stromal → cyan
    'Vimentin':   (0.20, 0.90, 0.90),
    'aSMA':       (0.25, 0.85, 0.85),
    'SMA':        (0.25, 0.85, 0.85),
    'CD31':       (0.30, 0.80, 1.00),
    # Fallback palette for unknown markers
    '_default': [
        (0.27, 0.53, 1.00),  # blue
        (0.00, 1.00, 0.50),  # green
        (1.00, 0.20, 0.45),  # red-pink
        (1.00, 0.82, 0.20),  # yellow
        (0.85, 0.25, 1.00),  # purple
        (0.20, 0.90, 0.90),  # cyan
        (1.00, 0.55, 0.20),  # orange
        (0.50, 1.00, 0.50),  # light green
    ],
}


def generate_pseudo_volume_render(
    image_path: str,
    output_path: str = "./visualization/volume_render.png",
    channels: dict | None = None,
    n_slices: int = 32,
    viewing_angle: float = 25.0,
    downsample: int = 4,
    brightness: float = 1.5,
    glow_strength: float = 0.4,
    title: str | None = "Target-ONCO Volume Render",
) -> str:
    """Generate an AGAVE-style pseudo-3D volume render from a multi-channel image.

    Takes a 2D multiplexed microscopy image (OME-TIFF), selects 3-4 channels,
    creates a pseudo-volume by duplicating into Z-slices with Gaussian
    attenuation, and renders an oblique maximum intensity projection with
    per-channel coloring and glow effects.

    Parameters
    ----------
    image_path : str
        Path to the multi-channel image file (OME-TIFF, TIFF).
        Expected shape from tifffile: (C, H, W) for multi-channel 2D.
    output_path : str, optional
        Path for the output PNG file. Default: "./visualization/volume_render.png"
    channels : dict or None, optional
        Dict mapping channel indices to (name, color) tuples.
        Color can be an RGB tuple (0-1 floats) or a hex string like "#ff4466".
        Example:
            {
                0:  ("HOECHST", "#4488ff"),
                10: ("CD8",     "#00ff80"),
                18: ("PD-L1",   "#ff3366"),
                14: ("CD45",    "#ffd133"),
            }
        If None, auto-selects 4 channels using OME metadata or evenly spaced
        indices with preset colors. Default: None
    n_slices : int, optional
        Number of Z-slices in the pseudo-volume. More slices = smoother depth
        but slower. 24-48 is the sweet spot. Default: 32
    viewing_angle : float, optional
        Oblique viewing angle in degrees. 0 = top-down (flat), 30-45 = nice
        perspective. Default: 25.0
    downsample : int, optional
        Spatial downsample factor. 1 = full resolution, 4 = quarter size.
        Use higher values for faster rendering of large images. Default: 4
    brightness : float, optional
        Overall brightness multiplier. Default: 1.5
    glow_strength : float, optional
        Bloom/glow intensity (0 = no glow, 1 = heavy glow). Default: 0.4
    title : str or None, optional
        Title text rendered on the image. None = no title.
        Default: "Target-ONCO Volume Render"

    Returns
    -------
    str
        Research log summarizing the rendering process and output.

    Examples
    --------
    >>> # Auto-select channels from OME-TIFF
    >>> log = generate_pseudo_volume_render(
    ...     image_path='exemplar-002.ome.tif',
    ...     output_path='./visualization/volume_render.png',
    ... )

    >>> # Specific channels for tumor-immune visualization
    >>> log = generate_pseudo_volume_render(
    ...     image_path='exemplar-002.ome.tif',
    ...     channels={
    ...         0:  ("HOECHST",      (0.27, 0.53, 1.0)),
    ...         10: ("CD8",          (0.00, 1.00, 0.5)),
    ...         18: ("PD-L1",        (1.00, 0.20, 0.45)),
    ...         38: ("Cytokeratin",  (1.00, 0.35, 0.2)),
    ...     },
    ...     viewing_angle=30,
    ...     brightness=1.8,
    ...     title="Tumor Immune Microenvironment",
    ... )
    """
    import tifffile
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    log = []
    log.append("# Pseudo-3D Volume Render (AGAVE-style)")
    log.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # ── Read image ──
    image_path = os.path.abspath(image_path)
    if not os.path.exists(image_path):
        log.append(f"✗ Error: Image file not found: {image_path}")
        return "\n".join(log)

    log.append(f"Reading: {os.path.basename(image_path)}")
    img = tifffile.imread(image_path)
    log.append(f"Raw shape: {img.shape}, dtype: {img.dtype}")

    # ── Normalize to (C, H, W) ──
    if img.ndim == 2:
        img = img[np.newaxis, :, :]
    elif img.ndim == 3:
        # Heuristic: if first dim is much smaller, it's (C, H, W)
        if img.shape[0] <= img.shape[2]:
            pass  # Already (C, H, W)
        else:
            img = np.transpose(img, (2, 0, 1))  # (H, W, C) → (C, H, W)
    elif img.ndim == 4:
        # (T, C, H, W) or (Z, C, H, W) — take first slice
        img = img[0]
    elif img.ndim == 5:
        img = img[0, 0]
    else:
        log.append(f"✗ Error: Unexpected image shape: {img.shape}")
        return "\n".join(log)

    n_channels, H, W = img.shape
    log.append(f"Image: {n_channels} channels, {H}×{W} pixels")

    # ── Try to read channel names from OME metadata ──
    channel_names = _read_channel_names(image_path)
    if channel_names:
        log.append(f"OME channel names: {', '.join(channel_names[:8])}{'...' if len(channel_names) > 8 else ''}")

    # ── Downsample ──
    img_ds = img[:, ::downsample, ::downsample].astype(np.float64)
    n_ch, h, w = img_ds.shape
    log.append(f"Downsampled: {h}×{w} (factor {downsample})")

    # ── Auto-select channels if not specified ──
    if channels is None:
        channels = _auto_select_channels(n_channels, channel_names)
        log.append(f"Auto-selected {len(channels)} channels:")
    else:
        log.append(f"Using {len(channels)} specified channels:")

    for idx, (name, color) in sorted(channels.items()):
        if idx >= n_channels:
            log.append(f"  ⚠ Channel {idx} ({name}) — out of range (max {n_channels - 1}), skipping")
        else:
            color_str = _color_to_hex(color)
            log.append(f"  Ch {idx:>3d}: {name:<20s} {color_str}")

    # Filter valid channels
    channels = {k: v for k, v in channels.items() if k < n_channels}
    if not channels:
        log.append("✗ Error: No valid channels to render.")
        return "\n".join(log)

    # ── Render oblique MIP per channel ──
    angle_rad = np.radians(viewing_angle)
    canvas = np.zeros((h, w, 3), dtype=np.float64)

    log.append(f"\n## Rendering")
    log.append(f"Pseudo-volume: {n_slices} Z-slices, viewing angle: {viewing_angle}°")

    for ch_idx, (ch_name, ch_color) in sorted(channels.items()):
        ch_data = img_ds[ch_idx]

        # Percentile normalization (robust to outliers)
        vmin, vmax = np.percentile(ch_data, [1, 99.5])
        if vmax > vmin:
            ch_data = np.clip((ch_data - vmin) / (vmax - vmin), 0, 1)
        else:
            ch_data = np.zeros_like(ch_data)

        # Oblique MIP through pseudo-volume (memory-efficient: one slice at a time)
        mip = np.zeros((h, w), dtype=np.float64)
        center_z = n_slices / 2.0

        for z in range(n_slices):
            # Gaussian envelope: bright in center, fading at edges
            t = (z - center_z) / (n_slices / 4.0)
            envelope = np.exp(-0.5 * t * t)

            # Oblique shift for this z-slice
            dz = z - center_z
            shift_x = int(dz * np.sin(angle_rad) * 0.5)
            shift_y = int(dz * np.cos(angle_rad) * 0.25)

            # Apply envelope and shift
            slice_data = ch_data * envelope
            if shift_x != 0:
                slice_data = np.roll(slice_data, shift_x, axis=1)
            if shift_y != 0:
                slice_data = np.roll(slice_data, shift_y, axis=0)

            # Accumulate MIP
            np.maximum(mip, slice_data, out=mip)

        # Parse color
        r, g, b = _parse_color(ch_color)

        # Add to canvas (additive blending)
        canvas[:, :, 0] += mip * r * brightness
        canvas[:, :, 1] += mip * g * brightness
        canvas[:, :, 2] += mip * b * brightness

        log.append(f"  ✓ {ch_name}: max MIP={mip.max():.3f}")

    # ── Glow / bloom effect ──
    if glow_strength > 0:
        log.append(f"Applying glow (strength={glow_strength})")
        glow_radius = max(h, w) // 25
        blurred = _multi_pass_blur_rgb(canvas, glow_radius, passes=3)
        canvas += blurred * glow_strength

    # ── Clip and finalize ──
    canvas = np.clip(canvas, 0, 1)

    # ── Save with matplotlib ──
    output_path = os.path.abspath(output_path)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    dpi = 150
    fig_w = w / dpi + 0.5   # Slight padding for labels
    fig_h = h / dpi + 0.8
    fig, ax = plt.subplots(1, 1, figsize=(max(fig_w, 12), max(fig_h, 12)),
                           facecolor='black')
    ax.set_facecolor('black')

    ax.imshow(canvas, origin='upper', aspect='equal')
    ax.set_axis_off()

    # Title
    if title:
        ax.text(
            0.02, 0.97, title,
            transform=ax.transAxes,
            fontsize=20, color='white', va='top', fontweight='bold',
            fontfamily='sans-serif',
            bbox=dict(boxstyle='round,pad=0.4', facecolor='black', alpha=0.6,
                      edgecolor='none'),
        )

    # Channel legend (bottom-left)
    y_pos = 0.04
    for ch_idx, (ch_name, ch_color) in sorted(channels.items()):
        r, g, b = _parse_color(ch_color)
        ax.text(
            0.02, y_pos, f"● {ch_name}",
            transform=ax.transAxes,
            fontsize=13, color=(r, g, b), va='bottom', fontweight='bold',
            fontfamily='sans-serif',
        )
        y_pos += 0.03

    # Branding (bottom-right)
    ax.text(
        0.98, 0.02, "TARGET-ONCO",
        transform=ax.transAxes,
        fontsize=9, color='#1a2540', ha='right', va='bottom',
        fontfamily='sans-serif',
    )

    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    plt.savefig(output_path, dpi=dpi, bbox_inches='tight', pad_inches=0.1,
                facecolor='black')
    plt.close()

    file_size_kb = os.path.getsize(output_path) / 1024
    log.append(f"\n## Output")
    log.append(f"✓ Saved render: {output_path}")
    log.append(f"  Size: {file_size_kb:.1f} KB")
    log.append(f"  Resolution: {w}×{h} (display), {dpi} DPI")

    log.append(f"\n## View")
    log.append(f"  open {output_path}")

    log.append(f"\n## Conclusion")
    log.append(f"Pseudo-3D volume render completed with {len(channels)} channels.")

    return "\n".join(log)


def generate_interactive_volume_render(
    image_path: str,
    output_path: str = "./visualization/volume_3d.html",
    channels: dict | None = None,
    n_slices: int = 32,
    downsample: int = 8,
    brightness: float = 1.0,
    title: str = "Target-ONCO Volume Render",
) -> str:
    """Generate an interactive 3D volume render as a self-contained HTML file.

    Creates a pseudo-volume from a 2D multiplexed image, encodes slices as
    base64 JPEG textures, and renders them in an interactive Three.js viewer
    with Scientific (normal) / Cinematic (additive) blending modes.

    Parameters
    ----------
    image_path : str
        Path to the multi-channel image file (OME-TIFF, TIFF).
    output_path : str, optional
        Path for the output HTML file. Default: "./visualization/volume_3d.html"
    channels : dict or None, optional
        Dict mapping channel indices to (name, color) tuples.
        If None, auto-selects 4 channels. Default: None
    n_slices : int, optional
        Number of Z-slices in the pseudo-volume. Default: 32
    downsample : int, optional
        Spatial downsample factor. Use higher values for smaller HTML files.
        Default: 8
    brightness : float, optional
        Per-slice brightness multiplier. Default: 1.0
    title : str, optional
        Display title. Default: "Target-ONCO Volume Render"

    Returns
    -------
    str
        Research log summarizing the rendering process and output.
    """
    import tifffile
    import io
    import base64
    import json
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    log = []
    log.append("# Interactive 3D Volume Render")
    log.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # ── Read image ──
    image_path = os.path.abspath(image_path)
    if not os.path.exists(image_path):
        log.append(f"✗ Error: Image file not found: {image_path}")
        return "\n".join(log)

    log.append(f"Reading: {os.path.basename(image_path)}")
    img = tifffile.imread(image_path)
    log.append(f"Raw shape: {img.shape}, dtype: {img.dtype}")

    # ── Normalize to (C, H, W) ──
    if img.ndim == 2:
        img = img[np.newaxis, :, :]
    elif img.ndim == 3:
        if img.shape[0] <= img.shape[2]:
            pass
        else:
            img = np.transpose(img, (2, 0, 1))
    elif img.ndim == 4:
        img = img[0]
    elif img.ndim == 5:
        img = img[0, 0]
    else:
        log.append(f"✗ Error: Unexpected image shape: {img.shape}")
        return "\n".join(log)

    n_channels, H, W = img.shape
    log.append(f"Image: {n_channels} channels, {H}×{W} pixels")

    # ── Channel names from OME metadata ──
    channel_names = _read_channel_names(image_path)
    if channel_names:
        log.append(f"OME channels: {', '.join(channel_names[:8])}{'...' if len(channel_names) > 8 else ''}")

    # ── Downsample ──
    img_ds = img[:, ::downsample, ::downsample].astype(np.float64)
    n_ch, h, w = img_ds.shape
    log.append(f"Downsampled: {h}×{w} (factor {downsample})")

    # ── Auto-select channels ──
    if channels is None:
        channels = _auto_select_channels(n_channels, channel_names)
        log.append(f"Auto-selected {len(channels)} channels:")
    else:
        log.append(f"Using {len(channels)} specified channels:")

    for idx, (name, color) in sorted(channels.items()):
        if idx >= n_channels:
            log.append(f"  ⚠ Channel {idx} ({name}) — out of range, skipping")
        else:
            log.append(f"  Ch {idx:>3d}: {name:<20s} {_color_to_hex(color)}")

    channels = {k: v for k, v in channels.items() if k < n_channels}
    if not channels:
        log.append("✗ Error: No valid channels to render.")
        return "\n".join(log)

    # ── Normalize each channel (percentile) ──
    ch_data = {}
    for ch_idx in channels:
        ch = img_ds[ch_idx]
        vmin, vmax = np.percentile(ch, [1, 99.5])
        if vmax > vmin:
            ch_data[ch_idx] = np.clip((ch - vmin) / (vmax - vmin), 0, 1)
        else:
            ch_data[ch_idx] = np.zeros_like(ch)

    # ── Generate volume slices as base64 JPEGs ──
    # Use JPEG (RGB only, no alpha) — additive blending makes black = invisible
    log.append(f"\n## Generating {n_slices} volume slices")
    center_z = n_slices / 2.0
    slice_data_urls = []

    for z in range(n_slices):
        # Gaussian envelope: bright at center, fading at edges
        t = (z - center_z) / (n_slices / 4.0)
        envelope = np.exp(-0.5 * t * t)

        # Composite all channels into RGB
        rgb = np.zeros((h, w, 3), dtype=np.float64)
        for ch_idx, (ch_name, ch_color) in channels.items():
            r, g, b = _parse_color(ch_color)
            intensity = ch_data[ch_idx] * envelope * brightness
            rgb[:, :, 0] += intensity * r
            rgb[:, :, 1] += intensity * g
            rgb[:, :, 2] += intensity * b

        # Gamma compress: tames highlights, preserves structure detail
        rgb_clip = np.power(np.clip(rgb, 0, 1), 0.55).astype(np.float32)

        # Encode as JPEG (much smaller than PNG for gradient data)
        buf = io.BytesIO()
        plt.imsave(buf, rgb_clip, format='jpeg')
        buf.seek(0)
        b64 = base64.b64encode(buf.getvalue()).decode('ascii')
        slice_data_urls.append(f'data:image/jpeg;base64,{b64}')

        if (z + 1) % 8 == 0 or z == 0:
            log.append(f"  Slice {z+1}/{n_slices}")

    total_kb = sum(len(s) for s in slice_data_urls) / 1024
    log.append(f"Encoded {len(slice_data_urls)} textures ({total_kb:.0f} KB)")

    # ── Channel legend HTML ──
    legend_html = ""
    for ch_idx, (ch_name, ch_color) in sorted(channels.items()):
        hx = _color_to_hex(ch_color)
        legend_html += (
            f'  <div class="ch">'
            f'<span class="dot" style="background:{hx};color:{hx}"></span>'
            f'{ch_name}</div>\n'
        )

    # ── Build HTML from template ──
    slices_json = json.dumps(slice_data_urls)
    html = _INTERACTIVE_VOLUME_HTML
    html = html.replace('__TITLE__', title or 'Volume Render')
    html = html.replace('__TITLE_TEXT__', title or '')
    html = html.replace('__N_CH__', str(len(channels)))
    html = html.replace('__N_SLICES__', str(n_slices))
    html = html.replace('__SLICE_W__', str(w))
    html = html.replace('__SLICE_H__', str(h))
    html = html.replace('__LEGEND__', legend_html)
    html = html.replace('"__SLICES__"', slices_json)

    # ── Save ──
    output_path = os.path.abspath(output_path)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        f.write(html)

    file_kb = os.path.getsize(output_path) / 1024
    log.append(f"\n## Output")
    log.append(f"✓ Saved interactive volume: {output_path}")
    log.append(f"  HTML size: {file_kb:.0f} KB")
    log.append(f"  Resolution: {w}×{h} per slice, {n_slices} slices")

    log.append(f"\n## View")
    log.append(f"  open {output_path}")

    log.append(f"\n## Conclusion")
    log.append(f"Interactive 3D volume render with {len(channels)} channels, {n_slices} slices.")

    return "\n".join(log)


# ── HTML template for interactive volume viewer ──────────────────────────
_INTERACTIVE_VOLUME_HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{background:#080818;overflow:hidden;font-family:'Inter',system-ui,-apple-system,sans-serif;color:#e0e0f0}
canvas{display:block}
#title-bar{position:absolute;top:24px;left:28px;pointer-events:none;
  text-shadow:0 2px 16px rgba(0,0,0,.8)}
#title-bar .main{font-size:22px;font-weight:700;letter-spacing:.5px}
#title-bar .sub{font-size:11px;font-weight:400;opacity:.4;letter-spacing:2.5px;
  text-transform:uppercase;margin-top:6px}
#controls{position:absolute;top:24px;right:24px;
  background:rgba(10,10,28,.82);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
  border-radius:14px;padding:18px 22px;min-width:240px;
  border:1px solid rgba(255,255,255,.06);box-shadow:0 8px 40px rgba(0,0,0,.5)}
#controls .ct{font-size:10px;font-weight:600;letter-spacing:2.5px;
  text-transform:uppercase;opacity:.35;margin-bottom:16px}
.cr{display:flex;align-items:center;justify-content:space-between;
  margin-bottom:11px;font-size:13px;opacity:.85}
.cr label{min-width:82px}
.cr input[type="range"]{width:100px;accent-color:#6688ff}
.cr .v{font-size:11px;opacity:.45;min-width:32px;text-align:right;font-variant-numeric:tabular-nums}
.cr input[type="checkbox"]{accent-color:#6688ff;width:16px;height:16px}
#legend{position:absolute;bottom:28px;left:28px;
  background:rgba(10,10,28,.7);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);
  border-radius:10px;padding:14px 18px;border:1px solid rgba(255,255,255,.05)}
.ch{display:flex;align-items:center;gap:8px;font-size:13px;margin-bottom:5px;font-weight:500}
.dot{width:10px;height:10px;border-radius:50%;display:inline-block;box-shadow:0 0 8px currentColor}
#brand{position:absolute;bottom:28px;right:28px;
  font-size:10px;letter-spacing:3px;opacity:.12;font-weight:700;pointer-events:none}
#loading{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);
  font-size:13px;opacity:.4;letter-spacing:3px;text-transform:uppercase;text-align:center}
#loading .sp{width:24px;height:24px;border:2px solid rgba(255,255,255,.1);
  border-top-color:#6688ff;border-radius:50%;
  animation:spin .8s linear infinite;margin:14px auto 0}
@keyframes spin{to{transform:rotate(360deg)}}
</style>
</head>
<body>

<div id="loading">Loading Volume<div class="sp"></div></div>

<div id="title-bar">
  <div class="main">__TITLE_TEXT__</div>
  <div class="sub">Interactive 3D Volume &middot; __N_CH__ Channels &middot; __N_SLICES__ Slices</div>
</div>

<div id="controls">
  <div class="ct">Volume Controls</div>
  <div class="cr"><label>Brightness</label>
    <input type="range" id="br" min="0.2" max="3" step="0.05" value="1.5">
    <span class="v" id="bv">1.5</span></div>
  <div class="cr"><label>Opacity</label>
    <input type="range" id="op" min="0.03" max="1" step="0.02" value="0.5">
    <span class="v" id="ov">0.50</span></div>
  <div class="cr"><label>Z Height</label>
    <input type="range" id="zs" min="0.2" max="4" step="0.1" value="1.0">
    <span class="v" id="zv">1.0</span></div>
  <div class="cr"><label>Auto Rotate</label>
    <input type="checkbox" id="ar" checked></div>
  <div class="cr"><label>Speed</label>
    <input type="range" id="sp" min="0.1" max="5" step="0.1" value="0.8">
    <span class="v" id="sv">0.8</span></div>
  <div class="cr"><label>Blending</label>
    <select id="bl" style="background:#181830;color:#ccc;
      border:1px solid rgba(255,255,255,.1);border-radius:4px;padding:2px 6px;font-size:12px">
      <option value="normal" selected>Scientific</option>
      <option value="additive">Cinematic</option>
    </select></div>
</div>

<div id="legend">
__LEGEND__
</div>

<div id="brand">TARGET-ONCO</div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.162.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.162.0/examples/jsm/"
  }
}
</script>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const SLICES = "__SLICES__";
const W = __SLICE_W__, H = __SLICE_H__, N = __N_SLICES__;

/* ── Scene ── */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x080818);
scene.fog = new THREE.FogExp2(0x080818, 0.0003);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 5000);
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
document.body.appendChild(renderer.domElement);

const ctrl = new OrbitControls(camera, renderer.domElement);
ctrl.autoRotate = true;
ctrl.autoRotateSpeed = 0.8;
ctrl.enableDamping = true;
ctrl.dampingFactor = 0.05;
ctrl.minDistance = 50;
ctrl.maxDistance = 1500;

/* ── Dimensions ── */
const S = 300 / Math.max(W, H);
const pW = W * S, pH = H * S;
const baseZ = 150 / N;

camera.position.set(pW*0.7, 200, pH*0.7);
ctrl.target.set(0, 0, 0);

/* ── Build volume ── */
const group = new THREE.Group();
scene.add(group);
const mats = [], meshes = [];

const mgr = new THREE.LoadingManager();
mgr.onLoad = () => {
  document.getElementById('loading').style.display = 'none';
  animate();
};
const ldr = new THREE.TextureLoader(mgr);

for (let i = 0; i < N; i++) {
  const tex = ldr.load(SLICES[i]);
  tex.minFilter = THREE.LinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.generateMipmaps = false;

  const mat = new THREE.MeshBasicMaterial({
    map: tex, transparent: true, opacity: 0.5,
    color: new THREE.Color(1.5, 1.5, 1.5),
    blending: THREE.NormalBlending,
    depthWrite: false, side: THREE.DoubleSide,
  });
  mats.push(mat);

  const geo = new THREE.PlaneGeometry(pW, pH);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.y = (i - N/2) * baseZ;
  mesh.rotation.x = -Math.PI / 2;
  group.add(mesh);
  meshes.push(mesh);
}

/* ── Grid ── */
const grid = new THREE.GridHelper(pW*1.2, 20, 0x151530, 0x0e0e22);
grid.position.y = -(N/2)*baseZ - 5;
scene.add(grid);

/* ── Controls ── */
const $br=document.getElementById('br'), $op=document.getElementById('op');
const $zs=document.getElementById('zs'), $ar=document.getElementById('ar');
const $sp=document.getElementById('sp');

$br.oninput = () => {
  const v = +$br.value;
  document.getElementById('bv').textContent = v.toFixed(1);
  mats.forEach(m => m.color.setRGB(v, v, v));
};
$op.oninput = () => {
  const v = +$op.value;
  document.getElementById('ov').textContent = v.toFixed(2);
  mats.forEach(m => { m.opacity = v; });
};
$zs.oninput = () => {
  const v = +$zs.value;
  document.getElementById('zv').textContent = v.toFixed(1);
  meshes.forEach((m,i) => { m.position.y = (i - N/2) * baseZ * v; });
  grid.position.y = -(N/2) * baseZ * v - 5;
};
$ar.onchange = () => { ctrl.autoRotate = $ar.checked; };
$sp.oninput = () => {
  const v = +$sp.value;
  document.getElementById('sv').textContent = v.toFixed(1);
  ctrl.autoRotateSpeed = v;
};

const $bl = document.getElementById('bl');
$bl.onchange = () => {
  const mode = $bl.value;
  const blend = mode === 'additive' ? THREE.AdditiveBlending : THREE.NormalBlending;
  const op = mode === 'additive' ? 0.35 : 0.5;
  mats.forEach(m => { m.blending = blend; m.opacity = op; m.needsUpdate = true; });
  $op.value = op;
  document.getElementById('ov').textContent = op.toFixed(2);
};

/* ── Animate ── */
const _tmpV = new THREE.Vector3();
const _camDir = new THREE.Vector3();
function animate() {
  requestAnimationFrame(animate);
  ctrl.update();

  // Dynamic depth sort: re-order slices back-to-front for correct alpha compositing
  camera.getWorldDirection(_camDir);
  meshes.forEach(m => {
    m.renderOrder = -_camDir.dot(m.getWorldPosition(_tmpV));
  });

  renderer.render(scene, camera);
}

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>'''


# ─────────────────────────────────────────────────────
#  HELPER FUNCTIONS
# ─────────────────────────────────────────────────────

def _read_channel_names(image_path: str) -> list[str] | None:
    """Try to read channel names from OME-TIFF metadata."""
    try:
        import tifffile
        import xml.etree.ElementTree as ET

        with tifffile.TiffFile(image_path) as tif:
            if tif.ome_metadata:
                root = ET.fromstring(tif.ome_metadata)
                # OME namespace varies; try common ones
                for ns_uri in [
                    'http://www.openmicroscopy.org/Schemas/OME/2016-06',
                    'http://www.openmicroscopy.org/Schemas/OME/2015-01',
                    'http://www.openmicroscopy.org/Schemas/OME/2013-06',
                ]:
                    ns = {'ome': ns_uri}
                    channels = root.findall('.//ome:Channel', ns)
                    if channels:
                        names = []
                        for i, ch in enumerate(channels):
                            name = ch.get('Name') or ch.get('ID') or f'Channel {i}'
                            names.append(name)
                        return names

                # Fallback: try without namespace
                channels = root.findall('.//{*}Channel')
                if channels:
                    return [
                        ch.get('Name') or ch.get('ID') or f'Channel {i}'
                        for i, ch in enumerate(channels)
                    ]
    except Exception:
        pass
    return None


def _auto_select_channels(
    n_channels: int,
    channel_names: list[str] | None,
) -> dict:
    """Auto-select interesting channels with good colors."""
    defaults = MARKER_COLORS['_default']

    if channel_names:
        # Try to pick known interesting markers
        priority = [
            'HOECHST', 'HOECHST1', 'DAPI',      # Nuclear (pick one)
            'CD8', 'CD3',                          # T cells (pick one)
            'PD-L1', 'Ki67',                       # Functional (pick one)
            'Cytokeratin', 'EGFR', 'ECAD',        # Tumor (pick one)
            'CD45',                                # Pan-immune
            'Vimentin', 'aSMA', 'SMA',            # Stroma
        ]

        selected = {}
        used_categories = set()  # Avoid picking two nuclear markers, etc.
        categories = {
            'nuclear': {'HOECHST', 'HOECHST1', 'DAPI', 'DRAQ5'},
            'tcell':   {'CD8', 'CD3', 'CD4'},
            'func':    {'PD-L1', 'Ki67', 'PD-1', 'LAG-3'},
            'tumor':   {'Cytokeratin', 'EGFR', 'ECAD'},
            'immune':  {'CD45', 'CD68', 'CD20', 'CD11b'},
            'stroma':  {'Vimentin', 'aSMA', 'SMA', 'CD31'},
        }

        for marker in priority:
            if len(selected) >= 4:
                break
            # Check which category this marker belongs to
            cat = None
            for cat_name, cat_markers in categories.items():
                if marker in cat_markers:
                    cat = cat_name
                    break
            if cat and cat in used_categories:
                continue

            # Find this marker in channel names (case-insensitive)
            for i, name in enumerate(channel_names):
                if name.lower() == marker.lower() or marker.lower() in name.lower():
                    color = MARKER_COLORS.get(marker, defaults[len(selected) % len(defaults)])
                    selected[i] = (name, color)
                    if cat:
                        used_categories.add(cat)
                    break

        if selected:
            return selected

    # Fallback: pick 4 evenly spaced channels
    indices = np.linspace(0, n_channels - 1, min(4, n_channels), dtype=int)
    result = {}
    for i, idx in enumerate(indices):
        idx = int(idx)
        name = channel_names[idx] if channel_names and idx < len(channel_names) else f'Channel {idx}'
        color = defaults[i % len(defaults)]
        result[idx] = (name, color)
    return result


def _parse_color(color) -> tuple[float, float, float]:
    """Parse a color to (r, g, b) float tuple."""
    if isinstance(color, str):
        color = color.lstrip('#')
        return (
            int(color[0:2], 16) / 255.0,
            int(color[2:4], 16) / 255.0,
            int(color[4:6], 16) / 255.0,
        )
    return tuple(float(c) for c in color[:3])


def _color_to_hex(color) -> str:
    """Convert a color to hex string for display."""
    r, g, b = _parse_color(color)
    return f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}"


def _box_blur_2d(img: np.ndarray, radius: int) -> np.ndarray:
    """Fast 2D box blur via uniform kernel convolution (separable)."""
    if radius < 1:
        return img.copy()
    h, w = img.shape
    k = 2 * radius + 1
    kernel = np.ones(k, dtype=np.float64) / k

    # Horizontal pass: convolve each row
    out = np.empty_like(img)
    for r in range(h):
        out[r, :] = np.convolve(img[r, :], kernel, mode='same')
    # Vertical pass: convolve each column
    for c in range(w):
        out[:, c] = np.convolve(out[:, c], kernel, mode='same')
    return out


def _multi_pass_blur_rgb(
    img: np.ndarray, radius: int, passes: int = 3,
) -> np.ndarray:
    """Multi-pass box blur on RGB image. 3 passes ≈ Gaussian blur."""
    result = img.copy()
    r = max(1, radius // passes)
    for _ in range(passes):
        for c in range(3):
            result[:, :, c] = _box_blur_2d(result[:, :, c], r)
    return result
