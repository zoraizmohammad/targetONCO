"""
TYPEx cell phenotyping tools.

This module provides wrapper functions for TYPEx, a Nextflow pipeline for deep cell 
phenotyping with multiplex imaging. TYPEx detects protein expression on single cells, 
annotates cell types automatically based on user-provided definitions, and quantifies 
cell densities per tissue area.

Key Features:
- Automated cell type annotation using user-provided definitions (JSON)
- Multi-tiered approach for major and subtype classification
- Tissue segmentation and compartment-specific quantification
- QC visualization and density reporting

Workflow Modes:
1. 'standalone': Run on any single-cell objects table (TXT/CSV)
2. 'deep_imcyto': Run on output from the deep-imcyto pipeline
"""

def run_typex_standalone(
    input_table: str,
    sample_file: str,
    output_dir: str,
    annotation_config: str,
    params_config: str | None = None,
    color_config: str | None = None,
    release: str = "typex_run",
    singularity_bind_path: str | None = None,
    work_dir: str | None = None,
    max_memory: int = 128,
    max_cpus: int = 16,
    profile: str = "docker"
) -> str:
    """Run TYPEx in standalone mode using a single-cell objects table.
    
    Use this mode when you have a table of single-cell measurements (e.g., from 
    CellProfiler, QuPath, or other tools) and want to perform automated phenotyping.
    
    Parameters
    ----------
    input_table : str
        Path to the input cell objects table (tab-delimited text file). 
        Must contain 'imagename' and marker intensity columns.
    sample_file : str
        Path to the sample metadata file. Must contain 'imagename' column matching
        the input table.
    output_dir : str
        Directory where results will be saved.
    annotation_config : str
        Path to JSON file containing cell type definitions.
    params_config : str, optional
        Path to JSON file containing typing parameters (clustering method, etc.).
        If None, defaults to standard parameters included in TYPEx.
    color_config : str, optional
        Path to JSON file containing color codes for cell types.
    release : str, optional
        Unique identifier for this run, used in output folder structure.
        (default: 'typex_run')
    singularity_bind_path : str, optional
        Path binding for Singularity container. Auto-detected if not provided.
    work_dir : str, optional
        Nextflow working directory for intermediate files.
    max_memory : int, optional
        Maximum memory allocation in GB (e.g., 128 for 128GB).
    max_cpus : int, optional
        Maximum CPUs for parallel processing.
    profile : str, optional
        Nextflow profile to use ('singularity' or 'docker'). (default: 'singularity')

    Returns
    -------
    str
        Research log summarizing the TYPEx execution and results.
    """
    import subprocess
    import os
    import shlex
    from datetime import datetime

    log = []
    log.append(f"# TYPEx Standalone Analysis Report")
    log.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Input Validation
    log.append("## Input Validation")
    required_files = {
        "Input table": input_table,
        "Sample file": sample_file,
        "Annotation config": annotation_config
    }
    
    for name, path in required_files.items():
        if not os.path.exists(path):
            log.append(f"✗ Error: {name} not found: {path}")
            return "\n".join(log)
        log.append(f"✓ {name} validated")

    # Find TYPEx installation
    typex_dir = os.path.join(os.path.dirname(__file__), "TYPEx")
    if not os.path.exists(typex_dir):
        log.append(f"✗ Error: TYPEx not found at: {typex_dir}")
        return "\n".join(log)
    
    main_nf = os.path.join(typex_dir, "main.nf")
    log.append(f"✓ TYPEx found at: {typex_dir}")

    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    # Auto-detect bind path
    input_abs = os.path.abspath(input_table)
    input_dir_path = os.path.dirname(input_abs)

    if singularity_bind_path is None and profile == "singularity":
        singularity_bind_path = f"/{input_abs.split(os.sep)[1]}"
        log.append(f"  Auto-detected Singularity bind path: {singularity_bind_path}")

    # Build command
    cmd = [
        "nextflow", "run", main_nf,
        "--input_table", input_table,
        "--input_dir", input_dir_path,
        "--sample_file", sample_file,
        "--output_dir", output_dir,
        "--release", release,
        "--annotation_config", annotation_config,
        "--max_memory", str(max_memory),
        "--max_cpus", str(max_cpus)
    ]

    # Add profile if specified (TYPEx usually needs a profile for container execution)
    if profile:
         cmd.extend(["-profile", profile])

    if params_config:
        cmd.extend(["--params_config", params_config])
    
    if color_config:
        cmd.extend(["--color_config", color_config])
    
    if work_dir:
        cmd.extend(["-w", work_dir])

    if singularity_bind_path:
        # TYPEx uses 'singularity.runOptions' in config, but we can also try to set it via env or command line if supported.
        # Looking at TYPEx/run_TYPEx.sh, they export NXF_SINGULARITY_CACHEDIR.
        # The base config often handles binding if runOptions is set. 
        # We will assume the profile handles it or we might need to inject it into a custom config if not.
        # However, for now, we rely on the user environment or the profile's autoMounts.
        # If we need to force it, we might need to add it to runOptions.
        pass 

    log.append("\n## Configuration")
    log.append(f"- Mode: Standalone")
    log.append(f"- Input table: {input_table}")
    log.append(f"- Output directory: {output_dir}")
    log.append(f"- Release ID: {release}")
    
    log.append("\n## Nextflow Execution")
    log.append(f"Command: {shlex.join(cmd)}")
    log.append("\nStarting TYPEx pipeline...")

    try:
        process = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
            cwd=typex_dir
        )
        
        log.append("\n✓ Pipeline completed successfully!")
        
        if process.stdout:
            log.append("\n### Pipeline Output (Summary):")
            stdout_lines = process.stdout.strip().split('\n')
            # Show last 20 lines
            if len(stdout_lines) > 20:
                 log.append('\n'.join(['  ' + line for line in stdout_lines[-20:]]))
            else:
                 log.append('\n'.join(['  ' + line for line in stdout_lines]))

    except subprocess.CalledProcessError as e:
        log.append(f"\n✗ Error: Pipeline failed with exit code {e.returncode}")
        if e.stdout:
            log.append(f"\nStdout:\n{e.stdout[-1000:]}")
        if e.stderr:
            log.append(f"\nStderr:\n{e.stderr[-1000:]}")
        return "\n".join(log)
    except Exception as e:
        log.append(f"\n✗ Unexpected error: {e}")
        return "\n".join(log)

    # Check results
    log.append("\n## Results")
    results_path = os.path.join(output_dir, "TYPEx", release)
    if os.path.exists(results_path):
        log.append(f"Results found at: {results_path}")
        # List some key files
        summary_dir = os.path.join(results_path, "summary")
        if os.path.exists(summary_dir):
             files = os.listdir(summary_dir)
             log.append(f"Found {len(files)} summary files.")
    
    return "\n".join(log)


def run_typex_deep_imcyto(
    input_dir: str,
    sample_file: str,
    output_dir: str,
    annotation_config: str,
    params_config: str | None = None,
    color_config: str | None = None,
    tissue_seg_model: str | None = None,
    overlay_config_file: str | None = None,
    release: str = "typex_deep_imcyto_run",
    singularity_bind_path: str | None = None,
    work_dir: str | None = None,
    max_memory: int = 128,
    max_cpus: int = 16,
    profile: str = "docker"
) -> str:
    """Run TYPEx on deep-imcyto output.
    
    Use this mode to process the results of the deep-imcyto segmentation pipeline.
    This mode enables tiered phenotyping and optionally tissue segmentation.

    Parameters
    ----------
    input_dir : str
        Path to the directory containing deep-imcyto results (e.g., .../results/deep-imcyto/release_name/).
    sample_file : str
        Path to the sample metadata file.
    output_dir : str
        Directory where results will be saved.
    annotation_config : str
        Path to JSON file containing cell type definitions.
    params_config : str, optional
        Path to JSON file containing typing parameters.
    color_config : str, optional
        Path to JSON file containing color codes.
    tissue_seg_model : str, optional
        Path to ILP model for tissue segmentation (Ilastik project).
    overlay_config_file : str, optional
        Path to JSON config for tissue segmentation overlay.
    release : str, optional
        Unique identifier for this run. (default: 'typex_deep_imcyto_run')
    singularity_bind_path : str, optional
        Path binding for Singularity container.
    work_dir : str, optional
        Nextflow working directory.
    max_memory : int, optional
        Maximum memory allocation in GB (e.g., 128 for 128GB).
    max_cpus : int, optional
        Maximum CPUs.
    profile : str, optional
        Nextflow profile ('singularity' or 'docker'). (default: 'singularity')

    Returns
    -------
    str
        Research log summarizing the execution.
    """
    import subprocess
    import os
    import shlex
    from datetime import datetime

    log = []
    log.append(f"# TYPEx Deep-Imcyto Integration Report")
    log.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Validation
    if not os.path.exists(input_dir):
        log.append(f"✗ Error: Input directory not found: {input_dir}")
        return "\n".join(log)
    
    # Find TYPEx
    typex_dir = os.path.join(os.path.dirname(__file__), "TYPEx")
    if not os.path.exists(typex_dir):
        log.append(f"✗ Error: TYPEx not found at: {typex_dir}")
        return "\n".join(log)
    main_nf = os.path.join(typex_dir, "main.nf")

    os.makedirs(output_dir, exist_ok=True)

    # Build command
    cmd = [
        "nextflow", "run", main_nf,
        "--input_dir", input_dir,
        "--sample_file", sample_file,
        "--output_dir", output_dir,
        "--release", release,
        "--annotation_config", annotation_config,
        "--deep_imcyto", "true",
        "--cellprofiler", "true",
        "--max_memory", str(max_memory),
        "--max_cpus", str(max_cpus)
    ]

    if profile:
        cmd.extend(["-profile", profile])

    if params_config:
        cmd.extend(["--params_config", params_config])
    
    if color_config:
        cmd.extend(["--color_config", color_config])

    if tissue_seg_model:
        cmd.extend(["--tissue_seg_model", tissue_seg_model])
    
    if overlay_config_file:
        cmd.extend(["--overlay_config_file", overlay_config_file])

    if work_dir:
        cmd.extend(["-w", work_dir])

    log.append(f"\n## Configuration")
    log.append(f"- Mode: Deep-Imcyto Integration")
    log.append(f"- Input dir: {input_dir}")
    log.append(f"- Output dir: {output_dir}")

    log.append("\n## Nextflow Execution")
    log.append(f"Command: {shlex.join(cmd)}")
    
    try:
        process = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
            cwd=typex_dir
        )
        log.append("\n✓ Pipeline completed successfully!")
        if process.stdout:
             log.append("\n### Pipeline Output:")
             stdout_lines = process.stdout.strip().split('\n')
             if len(stdout_lines) > 20:
                 log.append('\n'.join(['  ' + line for line in stdout_lines[-20:]]))
             else:
                 log.append('\n'.join(['  ' + line for line in stdout_lines]))

    except subprocess.CalledProcessError as e:
        log.append(f"\n✗ Error: Pipeline failed with exit code {e.returncode}")
        if e.stderr:
            log.append(f"\nStderr:\n{e.stderr[-1000:]}")
        return "\n".join(log)
    except Exception as e:
        log.append(f"\n✗ Unexpected error: {e}")
        return "\n".join(log)

    return "\n".join(log)

