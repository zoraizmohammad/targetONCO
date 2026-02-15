"""
Modal Functions for running heavy pipeline steps in the cloud.

Wraps the OncoPathology pipeline tools (UnMICST, S3Segmenter, mcquant) as Modal
Functions so they can run on cloud GPUs with parallel batch processing via
``.map()``.

Requirements:
    - modal package installed: pip install modal
    - Modal account configured: modal setup
    - Docker images available on Docker Hub (labsyspharm/*)

Usage::

    # Single image
    from biomni.tool.modal_compute import run_unmicst, run_s3segmenter, run_mcquant
    result = run_unmicst.remote(image_path="/data/tissue.ome.tif", output_dir="/data/prob_maps")

    # Batch processing (parallel across Modal containers)
    args_list = [
        {"image_path": "/data/img1.ome.tif", "output_dir": "/data/out1"},
        {"image_path": "/data/img2.ome.tif", "output_dir": "/data/out2"},
    ]
    results = list(run_unmicst.map(args_list))
"""

import modal

app = modal.App("targetonco-compute")

# Shared volume for pipeline data (input images, intermediate results, outputs)
pipeline_volume = modal.Volume.from_name("targetonco-pipeline-data", create_if_missing=True)

# ---------------------------------------------------------------------------
# Container image – has Docker CLI + Python scientific stack
# ---------------------------------------------------------------------------

pipeline_image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install(
        "docker.io",
        "curl",
        "git",
    )
    .pip_install(
        "numpy",
        "pandas",
        "tifffile",
        "scikit-image",
        "scipy",
    )
)


# ---------------------------------------------------------------------------
# UnMICST — nuclei probability maps
# ---------------------------------------------------------------------------

@app.function(
    image=pipeline_image,
    volumes={"/pipeline": pipeline_volume},
    timeout=30 * 60,  # 30 min per image
)
def run_unmicst(
    image_path: str,
    output_dir: str,
    channel: int = 1,
    model: str = "unmicst-solo",
    scaling_factor: float = 1.0,
) -> str:
    """Run UnMICST probability map generation on Modal cloud.

    Parameters
    ----------
    image_path : str
        Path to input image inside the /pipeline volume.
    output_dir : str
        Path for output inside the /pipeline volume.
    channel : int
        DNA/DAPI channel (1-indexed). Default 1.
    model : str
        UnMICST model variant. Default 'unmicst-solo'.
    scaling_factor : float
        Pixel size adjustment factor. Default 1.0.

    Returns
    -------
    str
        Processing log with results summary.
    """
    import os
    import subprocess

    os.makedirs(output_dir, exist_ok=True)

    cmd = [
        "docker", "run", "--rm",
        "-v", f"{os.path.dirname(os.path.abspath(image_path))}:/input",
        "-v", f"{os.path.abspath(output_dir)}:/output",
        "labsyspharm/unmicst:latest",
        "python", "/app/unmicstWrapper.py",
        "--tool", model,
        f"/input/{os.path.basename(image_path)}",
        "--outputPath", "/output",
        "--channel", str(channel),
        "--scalingFactor", str(scaling_factor),
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    log = [
        f"UnMICST on Modal — {os.path.basename(image_path)}",
        f"Exit code: {result.returncode}",
    ]
    if result.returncode == 0:
        outputs = os.listdir(output_dir)
        log.append(f"Output files: {outputs}")
    else:
        log.append(f"stderr: {result.stderr[:500]}")

    return "\n".join(log)


# ---------------------------------------------------------------------------
# S3Segmenter — cell segmentation from probability maps
# ---------------------------------------------------------------------------

@app.function(
    image=pipeline_image,
    volumes={"/pipeline": pipeline_volume},
    timeout=30 * 60,
)
def run_s3segmenter(
    image_path: str,
    prob_maps_dir: str,
    output_dir: str,
    nuclei_region: str = "watershedContourInt",
    segment_cytoplasm: bool = False,
) -> str:
    """Run S3Segmenter cell segmentation on Modal cloud.

    Parameters
    ----------
    image_path : str
        Path to original image inside /pipeline volume.
    prob_maps_dir : str
        Directory containing NucleiPM/ContoursPM files.
    output_dir : str
        Path for segmentation output.
    nuclei_region : str
        Segmentation method. Default 'watershedContourInt'.
    segment_cytoplasm : bool
        Whether to segment cytoplasm. Default False.

    Returns
    -------
    str
        Processing log.
    """
    import glob
    import os
    import subprocess

    os.makedirs(output_dir, exist_ok=True)

    # Auto-detect probability map files
    contours = glob.glob(os.path.join(prob_maps_dir, "*ContoursPM*.tif"))
    nuclei = glob.glob(os.path.join(prob_maps_dir, "*NucleiPM*.tif"))

    if not contours or not nuclei:
        return f"Error: probability maps not found in {prob_maps_dir}"

    # Common parent for bind mount
    all_dirs = [
        os.path.dirname(os.path.abspath(image_path)),
        os.path.abspath(prob_maps_dir),
        os.path.abspath(output_dir),
    ]
    common = os.path.commonpath(all_dirs)

    img_rel = os.path.relpath(os.path.abspath(image_path), common)
    cont_rel = os.path.relpath(contours[0], common)
    nuc_rel = os.path.relpath(nuclei[0], common)
    out_rel = os.path.relpath(os.path.abspath(output_dir), common)

    cmd = [
        "docker", "run", "--rm",
        "-v", f"{common}:/data",
        "labsyspharm/s3segmenter:latest",
        "python", "/app/S3segmenter.py",
        "--imagePath", f"/data/{img_rel}",
        "--contoursClassProbPath", f"/data/{cont_rel}",
        "--nucleiClassProbPath", f"/data/{nuc_rel}",
        "--outputPath", f"/data/{out_rel}",
        "--nucleiRegion", nuclei_region,
        "--segmentCytoplasm",
        "segmentCytoplasm" if segment_cytoplasm else "ignoreCytoplasm",
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    log = [
        f"S3Segmenter on Modal — {os.path.basename(image_path)}",
        f"Exit code: {result.returncode}",
    ]
    if result.returncode == 0:
        outputs = []
        for root, dirs, files in os.walk(output_dir):
            for f in files:
                outputs.append(os.path.relpath(os.path.join(root, f), output_dir))
        log.append(f"Output files: {outputs}")
    else:
        log.append(f"stderr: {result.stderr[:500]}")

    return "\n".join(log)


# ---------------------------------------------------------------------------
# mcquant — single-cell quantification
# ---------------------------------------------------------------------------

@app.function(
    image=pipeline_image,
    volumes={"/pipeline": pipeline_volume},
    timeout=15 * 60,
)
def run_mcquant(
    image_path: str,
    mask_path: str,
    channel_names_path: str,
    output_dir: str,
) -> str:
    """Run mcquant single-cell quantification on Modal cloud.

    Parameters
    ----------
    image_path : str
        Path to multi-channel image.
    mask_path : str
        Path to segmentation mask.
    channel_names_path : str
        Path to CSV file with channel names.
    output_dir : str
        Path for quantification output.

    Returns
    -------
    str
        Processing log with cell count summary.
    """
    import os
    import subprocess

    os.makedirs(output_dir, exist_ok=True)

    all_dirs = [
        os.path.dirname(os.path.abspath(image_path)),
        os.path.dirname(os.path.abspath(mask_path)),
        os.path.dirname(os.path.abspath(channel_names_path)),
        os.path.abspath(output_dir),
    ]
    common = os.path.commonpath(all_dirs)

    img_rel = os.path.relpath(os.path.abspath(image_path), common)
    mask_rel = os.path.relpath(os.path.abspath(mask_path), common)
    chan_rel = os.path.relpath(os.path.abspath(channel_names_path), common)
    out_rel = os.path.relpath(os.path.abspath(output_dir), common)

    cmd = [
        "docker", "run", "--rm",
        "-v", f"{common}:/data",
        "labsyspharm/mcquant:latest",
        "mcquant",
        "--image", f"/data/{img_rel}",
        "--masks", f"/data/{mask_rel}",
        "--channel_names", f"/data/{chan_rel}",
        "--output", f"/data/{out_rel}",
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    log = [
        f"mcquant on Modal — {os.path.basename(image_path)}",
        f"Exit code: {result.returncode}",
    ]
    if result.returncode == 0:
        import glob
        csvs = glob.glob(os.path.join(output_dir, "*.csv"))
        for csv_file in csvs:
            try:
                import pandas as pd
                df = pd.read_csv(csv_file)
                log.append(f"Output: {os.path.basename(csv_file)} — {len(df)} cells, {len(df.columns)} features")
            except Exception:
                log.append(f"Output: {os.path.basename(csv_file)}")
    else:
        log.append(f"stderr: {result.stderr[:500]}")

    return "\n".join(log)


# ---------------------------------------------------------------------------
# Batch helpers — run multiple images in parallel via .map()
# ---------------------------------------------------------------------------

def batch_run_unmicst(image_output_pairs: list[dict]) -> list[str]:
    """Run UnMICST on multiple images in parallel on Modal.

    Parameters
    ----------
    image_output_pairs : list of dict
        Each dict has keys matching run_unmicst parameters:
        {"image_path": str, "output_dir": str, "channel": int, ...}

    Returns
    -------
    list of str
        Processing logs, one per image.

    Examples
    --------
    >>> results = batch_run_unmicst([
    ...     {"image_path": "/pipeline/img1.ome.tif", "output_dir": "/pipeline/out1"},
    ...     {"image_path": "/pipeline/img2.ome.tif", "output_dir": "/pipeline/out2"},
    ... ])
    """
    return list(run_unmicst.map(
        [p["image_path"] for p in image_output_pairs],
        [p["output_dir"] for p in image_output_pairs],
        [p.get("channel", 1) for p in image_output_pairs],
        [p.get("model", "unmicst-solo") for p in image_output_pairs],
        [p.get("scaling_factor", 1.0) for p in image_output_pairs],
    ))


# ---------------------------------------------------------------------------
# Local entrypoint for testing: modal run modal_compute.py
# ---------------------------------------------------------------------------

@app.local_entrypoint()
def main():
    print("targetONCO Modal Compute — ready")
    print("Available functions: run_unmicst, run_s3segmenter, run_mcquant")
    print("Use .remote() for single calls or .map() for batch processing")
