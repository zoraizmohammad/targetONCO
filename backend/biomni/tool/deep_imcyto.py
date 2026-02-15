"""
deep-imcyto cell segmentation tools.

This module provides wrapper functions for deep-imcyto, a comprehensive deep learning-based 
pipeline for imaging mass cytometry (IMC) single-cell segmentation and data extraction. 
deep-imcyto combines preprocessing, nuclear segmentation using U-Net++ deep learning models, 
cell segmentation with multiple methods (simple dilation or MCCS), and single-cell measurements.

Key Features:
- U-Net++ deep learning for nuclear segmentation (highly accurate on diverse tissue types)
- Simple segmentation mode: nuclear segmentation with dilation-based approximation of cells
- MCCS (Multiplexed Consensus Cell Segmentation): accurate whole-cell segmentation using 
  progressive masking with specific marker channels
- QC mode: rapid quality control and review of IMC data
- Integrated preprocessing (hotpixel removal, spillover correction)
- Single-cell measurements and QC visualization

This is different from the OncoPathology pipeline - deep-imcyto provides an integrated end-to-end 
solution specifically designed for IMC data, whereas OncoPathology uses modular tools.
"""


def run_deep_imcyto_simple_segmentation(
    input_path: str,
    output_dir: str,
    metadata_csv: str,
    nuclear_weights_directory: str,
    nuclear_dilation_radius: int = 5,
    preprocess_method: str = "hotpixel",
    n_neighbours: int = 5,
    full_stack_cppipe: str | None = None,
    compensation_tiff: str | None = None,
    plugins_dir: str | None = None,
    singularity_bind_path: str | None = None,
    work_dir: str | None = None,
    max_memory: str = "128.GB",
    max_cpus: int = 16,
    email: str | None = None,
    profile: str = "docker",
) -> str:
    """Run deep-imcyto in simple segmentation mode.
    
    Simple segmentation mode performs nuclear segmentation using U-Net++ deep learning, 
    then approximates whole cells by dilating nuclei by a specified number of pixels. 
    This is faster than MCCS mode and works well when cell boundaries are not critical.
    
    Workflow:
    1. Parse input IMC data (.mcd, .tiff, or .txt files)
    2. Optional preprocessing (hotpixel removal, spillover correction)
    3. Nuclear segmentation using U-Net++ deep learning model
    4. Cell approximation by dilating nuclei masks
    5. Single-cell measurements extraction
    6. QC visualization
    
    Parameters
    ----------
    input_path : str
        Glob pattern for input files. Supported formats: .mcd (raw IMC), .tiff, .txt.
        Examples: "/path/to/data/*.mcd" or "/path/to/data/*/*/*.tiff"
        IMPORTANT: Pattern must be in quotes to prevent shell expansion.
    output_dir : str
        Directory where all results will be saved.
        Creates subdirectories for each processing stage.
    metadata_csv : str
        Path to metadata CSV file describing antibody panel and which channels 
        to use for full stack processing. Should contain columns:
        - 'metal': Metal tags from antibody panel
        - 'full_stack': 1 or 0 to include/exclude for full stack
        See deep-imcyto docs/usage.md for format details.
    nuclear_weights_directory : str
        Path to directory containing trained U-Net++ model weights for nuclear 
        segmentation. Download from deep-imcyto Zenodo repository:
        https://doi.org/10.5281/zenodo.7573269
    nuclear_dilation_radius : int, optional
        Number of pixels to dilate nuclei masks to approximate cell boundaries.
        Larger values = larger estimated cell areas. Typical range: 1-10 pixels.
        (default: 5)
    preprocess_method : str, optional
        Preprocessing method to apply:
        - 'hotpixel': Remove hot pixels (recommended for IMC)
        - 'false' or None: No preprocessing
        - Custom: Provide via full_stack_cppipe
        (default: 'hotpixel')
    n_neighbours : int, optional
        Number of neighbors for hotpixel removal algorithm.
        Higher = more aggressive filtering. (default: 5)
    full_stack_cppipe : str, optional
        Path to CellProfiler pipeline file (.cppipe) for custom preprocessing 
        of the full antibody panel stack. If None, uses default preprocessing.
        (default: None)
    compensation_tiff : str, optional
        Path to TIFF file for spillover compensation (IMC) or illumination 
        correction (IF/IHC). Applied during preprocessing if provided.
        (default: None)
    plugins_dir : str, optional
        Path to directory containing CellProfiler custom plugins 
        (e.g., Bodenmiller lab plugins). Required if using custom 
        CellProfiler pipelines with special modules.
        (default: None)
    singularity_bind_path : str, optional
        Path binding for Singularity container. Usually the root of your 
        data/project paths (e.g., '/data' or '/camp'). If not provided, 
        attempts to auto-detect from input path.
        (default: None)
    work_dir : str, optional
        Nextflow working directory for intermediate files. Can be large.
        If None, creates 'work/' in current directory.
        (default: None)
    max_memory : str, optional
        Maximum memory available (e.g., '128.GB', '256.GB'). 
        (default: '128.GB')
    max_cpus : int, optional
        Maximum CPUs available for parallel processing.
        (default: 16)
    email : str, optional
        Email address for pipeline completion notification.
        (default: None)
    
    Returns
    -------
    str
        A research log summarizing the deep-imcyto simple segmentation pipeline 
        execution and results, including paths to output files.
    
    Notes
    -----
    - Requires Nextflow (>=22.04.0) and Singularity (>=3.6.4) or Docker
    - GPU not strictly required but recommended for faster processing
    - Expected processing time: ~30-60 min per ROI (depends on image size)
    - Output includes:
        * Nuclear masks (from U-Net++)
        * Cell masks (dilated nuclei)
        * Single-cell measurements (CSV)
        * QC images with cell outlines
        * Nextflow execution reports
    
    Examples
    --------
    >>> # Basic simple segmentation on IMC .mcd files
    >>> result = run_deep_imcyto_simple_segmentation(
    ...     input_path="/data/imc/*.mcd",
    ...     output_dir="./results/simple_seg",
    ...     metadata_csv="./metadata.csv",
    ...     nuclear_weights_directory="./weights",
    ...     nuclear_dilation_radius=5
    ... )
    
    >>> # With custom preprocessing and spillover correction
    >>> result = run_deep_imcyto_simple_segmentation(
    ...     input_path="/data/imc/*/*/*.tiff",
    ...     output_dir="./results/simple_seg",
    ...     metadata_csv="./metadata.csv",
    ...     nuclear_weights_directory="./weights",
    ...     nuclear_dilation_radius=3,
    ...     preprocess_method="hotpixel",
    ...     compensation_tiff="./spillover_matrix.tiff",
    ...     full_stack_cppipe="./custom_preprocessing.cppipe",
    ...     plugins_dir="./cellprofiler_plugins"
    ... )
    """
    import subprocess
    import os
    import shlex
    from datetime import datetime
    from pathlib import Path

    log = []
    log.append(f"# deep-imcyto Simple Segmentation Report")
    log.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Validate inputs
    log.append("## Input Validation")
    
    if not os.path.exists(metadata_csv):
        log.append(f"✗ Error: Metadata CSV not found: {metadata_csv}")
        return "\n".join(log)
    
    if not os.path.exists(nuclear_weights_directory):
        log.append(f"✗ Error: Nuclear weights directory not found: {nuclear_weights_directory}")
        return "\n".join(log)
    
    # Find the deep-imcyto installation
    deep_imcyto_dir = os.path.join(os.path.dirname(__file__), "deep-imcyto")
    if not os.path.exists(deep_imcyto_dir):
        log.append(f"✗ Error: deep-imcyto not found at: {deep_imcyto_dir}")
        log.append("  Please ensure deep-imcyto is properly installed in biomni/tool/deep-imcyto/")
        return "\n".join(log)
    
    main_nf = os.path.join(deep_imcyto_dir, "main.nf")
    if not os.path.isfile(main_nf):
        log.append(f"✗ Error: main.nf not found at: {main_nf}")
        return "\n".join(log)
    
    log.append(f"✓ deep-imcyto found at: {deep_imcyto_dir}")
    log.append(f"✓ Metadata CSV validated")
    log.append(f"✓ Nuclear weights directory validated")
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    log.append(f"✓ Output directory: {output_dir}")
    
    # Auto-detect bind path if not provided
    if singularity_bind_path is None:
        input_abs = os.path.abspath(input_path.split('*')[0])
        singularity_bind_path = f"/{input_abs.split(os.sep)[1]}"
        log.append(f"  Auto-detected Singularity bind path: {singularity_bind_path}")
    
    # Build Nextflow command
    cmd = [
        "nextflow", "run", main_nf,
        "--input", input_path,
        "--outdir", output_dir,
        "--metadata", metadata_csv,
        "--nuclear_weights_directory", nuclear_weights_directory,
        "--segmentation_workflow", "simple",
        "--nuclear_dilation_radius", str(nuclear_dilation_radius),
        "--preprocess_method", str(preprocess_method),
        "--n_neighbours", str(n_neighbours),
        "--singularity_bind_path", singularity_bind_path,
        "--max_memory", max_memory,
        "--max_cpus", str(max_cpus),
        "-profile", profile
    ]
    
    # Add optional parameters
    if work_dir:
        cmd.extend(["-w", work_dir])
    
    if full_stack_cppipe:
        if not os.path.exists(full_stack_cppipe):
            log.append(f"⚠ Warning: full_stack_cppipe not found: {full_stack_cppipe}")
        else:
            cmd.extend(["--full_stack_cppipe", full_stack_cppipe])
    
    if compensation_tiff:
        if not os.path.exists(compensation_tiff):
            log.append(f"⚠ Warning: compensation_tiff not found: {compensation_tiff}")
        else:
            cmd.extend(["--compensation_tiff", compensation_tiff])
    
    if plugins_dir:
        if not os.path.exists(plugins_dir):
            log.append(f"⚠ Warning: plugins directory not found: {plugins_dir}")
        else:
            cmd.extend(["--plugins", plugins_dir])
    
    if email:
        cmd.extend(["--email", email])
    
    log.append("\n## Configuration")
    log.append(f"- Segmentation workflow: Simple (nuclear + dilation)")
    log.append(f"- Input pattern: {input_path}")
    log.append(f"- Output directory: {output_dir}")
    log.append(f"- Nuclear dilation radius: {nuclear_dilation_radius} pixels")
    log.append(f"- Preprocessing method: {preprocess_method}")
    log.append(f"- Hotpixel neighbors: {n_neighbours}")
    log.append(f"- Max memory: {max_memory}")
    log.append(f"- Max CPUs: {max_cpus}")
    if compensation_tiff:
        log.append(f"- Spillover compensation: Enabled")
    if full_stack_cppipe:
        log.append(f"- Custom preprocessing: {full_stack_cppipe}")
    
    log.append("\n## Nextflow Execution")
    full_command = shlex.join(cmd)
    log.append(f"Command: {full_command}")
    log.append("\nStarting deep-imcyto pipeline...")
    log.append("This may take 30-60 minutes per ROI depending on image size.")
    log.append("Pipeline stages: Parse → Preprocess → Nuclear Segmentation → Dilation → Measurements")
    
    try:
        # Run the Nextflow pipeline
        process = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True, 
            check=True,
            cwd=deep_imcyto_dir
        )
        
        log.append("\n✓ Pipeline completed successfully!")
        
        # Parse output for key information
        if process.stdout:
            log.append("\n### Pipeline Output (Summary):")
            stdout_lines = process.stdout.strip().split('\n')
            
            # Look for key events
            for line in stdout_lines:
                if 'Launching' in line or 'executor' in line or 'Completed' in line:
                    log.append(f"  {line}")
                elif 'ERROR' in line.upper() or 'WARNING' in line.upper():
                    log.append(f"  {line}")
            
            # Show last 20 lines
            if len(stdout_lines) > 40:
                log.append("\n  [Full output truncated, showing last 20 lines]")
                log.append('\n'.join(['  ' + line for line in stdout_lines[-20:]]))
            else:
                log.append('\n'.join(['  ' + line for line in stdout_lines]))
        
        if process.stderr and process.stderr.strip():
            log.append("\n### Warnings/Messages:")
            stderr_lines = [l for l in process.stderr.strip().split('\n') 
                           if l.strip() and not 'WARN' in l]
            if stderr_lines:
                log.append('\n'.join(['  ' + line for line in stderr_lines[:20]]))
    
    except subprocess.CalledProcessError as e:
        log.append(f"\n✗ Error: Pipeline failed with exit code {e.returncode}")
        if e.stdout:
            log.append(f"\nStdout:\n{e.stdout}")
        if e.stderr:
            log.append(f"\nStderr:\n{e.stderr}")
        return "\n".join(log)
    except FileNotFoundError:
        log.append(f"\n✗ Error: 'nextflow' command not found.")
        log.append("  Please ensure Nextflow is installed and in your PATH.")
        log.append("  Install: https://www.nextflow.io/docs/latest/getstarted.html")
        return "\n".join(log)
    except Exception as e:
        log.append(f"\n✗ Unexpected error: {e}")
        return "\n".join(log)
    
    # Check for output files
    log.append("\n## Results")
    log.append(f"Output directory: {output_dir}")
    
    try:
        if os.path.exists(output_dir):
            # Look for key output directories
            output_subdirs = [d for d in os.listdir(output_dir) 
                            if os.path.isdir(os.path.join(output_dir, d))]
            
            if output_subdirs:
                log.append(f"\n✓ Generated {len(output_subdirs)} output subdirectories:")
                for subdir in sorted(output_subdirs)[:10]:  # Show first 10
                    log.append(f"  - {subdir}/")
                if len(output_subdirs) > 10:
                    log.append(f"  ... and {len(output_subdirs) - 10} more")
            
            # Check for segmentation masks
            segmentation_dir = os.path.join(output_dir, "segmentation")
            if os.path.exists(segmentation_dir):
                log.append(f"\n✓ Segmentation outputs found:")
                log.append(f"  Location: {segmentation_dir}")
                
                # Count mask files
                mask_files = []
                for root, dirs, files in os.walk(segmentation_dir):
                    mask_files.extend([f for f in files if 'mask' in f.lower()])
                
                if mask_files:
                    log.append(f"  - {len(mask_files)} mask files generated")
                
                # Count CSV files
                csv_files = []
                for root, dirs, files in os.walk(segmentation_dir):
                    csv_files.extend([f for f in files if f.endswith('.csv')])
                
                if csv_files:
                    log.append(f"  - {len(csv_files)} measurement CSV files")
            
            # Check for pipeline info
            pipeline_info_dir = os.path.join(output_dir, "deep-imcyto")
            if os.path.exists(pipeline_info_dir):
                log.append(f"\n✓ Pipeline reports available:")
                log.append(f"  Location: {pipeline_info_dir}")
                
                report_files = []
                for root, dirs, files in os.walk(pipeline_info_dir):
                    report_files.extend([f for f in files if 'report' in f.lower() or 'timeline' in f.lower()])
                
                for report in sorted(report_files):
                    log.append(f"  - {report}")
    
    except Exception as e:
        log.append(f"⚠ Could not enumerate output files: {e}")
    
    log.append("\n## Next Steps")
    log.append("Your single-cell segmentation results are ready!")
    log.append("\n1. Review QC images in the segmentation directory")
    log.append("2. Check cell masks for quality (look for over/under-segmentation)")
    log.append("3. Load single-cell measurements (CSV files) for downstream analysis")
    log.append("4. Consider MCCS mode if simple segmentation doesn't capture cell boundaries well")
    log.append("\nRecommended tools for visualization:")
    log.append("  - HistoCAT: http://www.bodenmillerlab.com/research-2/histocat/")
    log.append("  - napari: https://napari.org/")
    log.append("  - scimap (included in biomni): biomni.tool.scimap")
    
    return "\n".join(log)


def run_deep_imcyto_mccs_segmentation(
    input_path: str,
    output_dir: str,
    metadata_csv: str,
    nuclear_weights_directory: str,
    segmentation_cppipe: str,
    full_stack_cppipe: str,
    mccs_stack_cppipe: str,
    plugins_dir: str,
    preprocess_method: str = "hotpixel",
    n_neighbours: int = 5,
    compensation_tiff: str | None = None,
    singularity_bind_path: str | None = None,
    work_dir: str | None = None,
    max_memory: str = "128.GB",
    max_cpus: int = 16,
    email: str | None = None,
    profile: str = "docker",
) -> str:
    """Run deep-imcyto in MCCS (Multiplexed Consensus Cell Segmentation) mode.
    
    MCCS mode provides highly accurate whole-cell segmentation by combining U-Net++ 
    nuclear predictions with CellProfiler-based progressive masking using specific 
    marker channels. This approach is more accurate than simple dilation but requires 
    custom CellProfiler pipelines (.cppipe files) tailored to your antibody panel.
    
    Workflow:
    1. Parse input IMC data
    2. Preprocess full stack (all channels)
    3. Create MCCS stack (specific markers for membrane/cytoplasm)
    4. Nuclear segmentation using U-Net++ deep learning
    5. Accurate cell segmentation using MCCS CellProfiler pipeline
    6. Single-cell measurements extraction
    7. QC visualization
    
    Parameters
    ----------
    input_path : str
        Glob pattern for input files (.mcd, .tiff, .txt).
        IMPORTANT: Must be in quotes. Example: "/path/to/data/*.mcd"
    output_dir : str
        Directory where all results will be saved.
    metadata_csv : str
        Path to metadata CSV file with columns:
        - 'metal': Metal tags from panel
        - 'full_stack': 1/0 for full stack inclusion
        - 'mccs_stack': 1/0 for MCCS stack inclusion
        The MCCS stack should include good membrane/cytoplasm markers.
    nuclear_weights_directory : str
        Path to directory containing trained U-Net++ model weights.
        Download from: https://doi.org/10.5281/zenodo.7573269
    segmentation_cppipe : str
        Path to CellProfiler segmentation pipeline file (.cppipe) that performs 
        MCCS segmentation. This pipeline should:
        - Take nuclear predictions from U-Net++
        - Use membrane/cytoplasm markers from MCCS stack
        - Identify cells as secondary objects
        - Measure single-cell intensities
        See deep-imcyto/assets/cppipes/ for examples.
    full_stack_cppipe : str
        Path to CellProfiler pipeline for preprocessing the full antibody 
        stack (e.g., hotpixel removal, filtering, optional spillover correction).
    mccs_stack_cppipe : str
        Path to CellProfiler pipeline for creating the MCCS composite stack.
        This pipeline should merge selected membrane/cytoplasm markers.
    plugins_dir : str
        Path to directory containing CellProfiler custom plugins.
        Required for MCCS pipelines that use Bodenmiller lab plugins like:
        - smoothmultichannel.py
        - measureobjectintensitymultichannel.py
    preprocess_method : str, optional
        Preprocessing method: 'hotpixel', 'false', or custom via cppipe.
        (default: 'hotpixel')
    n_neighbours : int, optional
        Number of neighbors for hotpixel removal. (default: 5)
    compensation_tiff : str, optional
        Path to spillover compensation or illumination correction TIFF.
        (default: None)
    singularity_bind_path : str, optional
        Singularity container bind path (e.g., '/data', '/camp').
        Auto-detected if not provided. (default: None)
    work_dir : str, optional
        Nextflow working directory. (default: None)
    max_memory : str, optional
        Maximum memory (e.g., '128.GB', '256.GB'). (default: '128.GB')
    max_cpus : int, optional
        Maximum CPUs for parallel processing. (default: 16)
    email : str, optional
        Email for completion notification. (default: None)
    
    Returns
    -------
    str
        Research log summarizing MCCS segmentation pipeline execution and results.
    
    Notes
    -----
    - MCCS mode requires more setup than simple mode (CellProfiler pipelines)
    - Provides more accurate cell boundaries, especially for complex morphologies
    - Requires careful selection of membrane/cytoplasm markers in metadata CSV
    - Processing time: ~1-2 hours per ROI (longer than simple mode)
    - CellProfiler .cppipe files can be created/edited with CellProfiler GUI
    - Example pipelines available in deep-imcyto/assets/cppipes/
    
    Examples
    --------
    >>> # Full MCCS segmentation with custom pipelines
    >>> result = run_deep_imcyto_mccs_segmentation(
    ...     input_path="/data/imc/*.mcd",
    ...     output_dir="./results/mccs_seg",
    ...     metadata_csv="./metadata_with_mccs_columns.csv",
    ...     nuclear_weights_directory="./weights",
    ...     full_stack_cppipe="./cppipes/full_stack_preprocessing.cppipe",
    ...     mccs_stack_cppipe="./cppipes/mccs_stack_preprocessing.cppipe",
    ...     segmentation_cppipe="./cppipes/segmentation.cppipe",
    ...     plugins_dir="./cellprofiler_plugins",
    ...     compensation_tiff="./spillover_matrix.tiff"
    ... )
    """
    import subprocess
    import os
    import shlex
    from datetime import datetime

    log = []
    log.append(f"# deep-imcyto MCCS Segmentation Report")
    log.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Validate inputs
    log.append("## Input Validation")
    
    required_files = {
        "Metadata CSV": metadata_csv,
        "Nuclear weights": nuclear_weights_directory,
        "Segmentation pipeline": segmentation_cppipe,
        "Full stack pipeline": full_stack_cppipe,
        "MCCS stack pipeline": mccs_stack_cppipe,
        "Plugins directory": plugins_dir,
    }
    
    all_valid = True
    for name, path in required_files.items():
        if not os.path.exists(path):
            log.append(f"✗ Error: {name} not found: {path}")
            all_valid = False
        else:
            log.append(f"✓ {name} validated")
    
    if not all_valid:
        log.append("\n⚠ Please provide all required files for MCCS mode.")
        log.append("See deep-imcyto documentation for creating CellProfiler pipelines.")
        return "\n".join(log)
    
    # Find deep-imcyto installation
    deep_imcyto_dir = os.path.join(os.path.dirname(__file__), "deep-imcyto")
    if not os.path.exists(deep_imcyto_dir):
        log.append(f"✗ Error: deep-imcyto not found at: {deep_imcyto_dir}")
        return "\n".join(log)
    
    main_nf = os.path.join(deep_imcyto_dir, "main.nf")
    log.append(f"✓ deep-imcyto found at: {deep_imcyto_dir}")
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Auto-detect bind path
    if singularity_bind_path is None:
        input_abs = os.path.abspath(input_path.split('*')[0])
        singularity_bind_path = f"/{input_abs.split(os.sep)[1]}"
        log.append(f"  Auto-detected bind path: {singularity_bind_path}")
    
    # Build command
    cmd = [
        "nextflow", "run", main_nf,
        "--input", input_path,
        "--outdir", output_dir,
        "--metadata", metadata_csv,
        "--nuclear_weights_directory", nuclear_weights_directory,
        "--segmentation_workflow", "MCCS",
        "--full_stack_cppipe", full_stack_cppipe,
        "--mccs_stack_cppipe", mccs_stack_cppipe,
        "--segmentation_cppipe", segmentation_cppipe,
        "--plugins", plugins_dir,
        "--preprocess_method", str(preprocess_method),
        "--n_neighbours", str(n_neighbours),
        "--singularity_bind_path", singularity_bind_path,
        "--max_memory", max_memory,
        "--max_cpus", str(max_cpus),
        "-profile", profile
    ]
    
    if work_dir:
        cmd.extend(["-w", work_dir])
    
    if compensation_tiff:
        cmd.extend(["--compensation_tiff", compensation_tiff])
    
    if email:
        cmd.extend(["--email", email])
    
    log.append("\n## Configuration")
    log.append(f"- Segmentation workflow: MCCS (Multiplexed Consensus Cell Segmentation)")
    log.append(f"- Input pattern: {input_path}")
    log.append(f"- Output directory: {output_dir}")
    log.append(f"- Full stack pipeline: {os.path.basename(full_stack_cppipe)}")
    log.append(f"- MCCS stack pipeline: {os.path.basename(mccs_stack_cppipe)}")
    log.append(f"- Segmentation pipeline: {os.path.basename(segmentation_cppipe)}")
    log.append(f"- CellProfiler plugins: {plugins_dir}")
    log.append(f"- Preprocessing: {preprocess_method}")
    if compensation_tiff:
        log.append(f"- Spillover compensation: Enabled")
    
    log.append("\n## Nextflow Execution")
    full_command = shlex.join(cmd)
    log.append(f"Command: {full_command}")
    log.append("\nStarting MCCS pipeline...")
    log.append("MCCS mode is more comprehensive and may take 1-2 hours per ROI.")
    log.append("Stages: Parse → Preprocess full stack → MCCS stack → Nuclear seg → MCCS cell seg → Measurements")
    
    try:
        process = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
            cwd=deep_imcyto_dir
        )
        
        log.append("\n✓ MCCS pipeline completed successfully!")
        
        if process.stdout:
            log.append("\n### Pipeline Output (Summary):")
            stdout_lines = process.stdout.strip().split('\n')
            
            for line in stdout_lines:
                if any(kw in line for kw in ['Launching', 'executor', 'Completed', 'ERROR', 'WARNING']):
                    log.append(f"  {line}")
            
            if len(stdout_lines) > 40:
                log.append("\n  [Output truncated, showing last 20 lines]")
                log.append('\n'.join(['  ' + line for line in stdout_lines[-20:]]))
    
    except subprocess.CalledProcessError as e:
        log.append(f"\n✗ Error: MCCS pipeline failed with exit code {e.returncode}")
        if e.stdout:
            log.append(f"\nStdout:\n{e.stdout[-2000:]}")  # Last 2000 chars
        if e.stderr:
            log.append(f"\nStderr:\n{e.stderr[-2000:]}")
        return "\n".join(log)
    except FileNotFoundError:
        log.append(f"\n✗ Error: 'nextflow' command not found.")
        log.append("  Install Nextflow: https://www.nextflow.io/")
        return "\n".join(log)
    except Exception as e:
        log.append(f"\n✗ Unexpected error: {e}")
        return "\n".join(log)
    
    # Check outputs
    log.append("\n## Results")
    log.append(f"Output directory: {output_dir}")
    
    try:
        segmentation_dir = os.path.join(output_dir, "segmentation")
        if os.path.exists(segmentation_dir):
            log.append(f"\n✓ MCCS segmentation outputs:")
            log.append(f"  Location: {segmentation_dir}")
            
            # Count outputs
            for root, dirs, files in os.walk(segmentation_dir):
                masks = [f for f in files if 'mask' in f.lower()]
                csvs = [f for f in files if f.endswith('.csv')]
                
                if masks:
                    log.append(f"  - {len(masks)} cell mask files")
                if csvs:
                    log.append(f"  - {len(csvs)} single-cell measurement files")
                break  # Just check top level
        
        pipeline_info = os.path.join(output_dir, "deep-imcyto")
        if os.path.exists(pipeline_info):
            log.append(f"\n✓ Pipeline execution reports:")
            log.append(f"  Location: {pipeline_info}")
    
    except Exception as e:
        log.append(f"⚠ Could not enumerate outputs: {e}")
    
    log.append("\n## Next Steps")
    log.append("MCCS segmentation provides accurate single-cell masks!")
    log.append("\n1. Review cell masks for quality")
    log.append("2. Compare with simple mode if you ran both")
    log.append("3. Load CSV files for downstream analysis:")
    log.append("   - Cell clustering and phenotyping")
    log.append("   - Spatial analysis")
    log.append("   - Differential expression analysis")
    log.append("\nRecommended tools:")
    log.append("  - scimap (biomni.tool.scimap): clustering, phenotyping, spatial analysis")
    log.append("  - HistoCAT: visualization")
    log.append("  - Seurat, Scanpy: general single-cell analysis")
    
    return "\n".join(log)


def run_deep_imcyto_qc(
    input_path: str,
    output_dir: str,
    metadata_csv: str,
    preprocess_method: str | None = None,
    full_stack_cppipe: str | None = None,
    compensation_tiff: str | None = None,
    singularity_bind_path: str | None = None,
    work_dir: str | None = None,
    max_cpus: int = 8,
    profile: str = "docker",
) -> str:
    """Run deep-imcyto in QC mode for rapid quality control.
    
    QC mode provides quick access to individual channels in IMC data for quality 
    control and manual review. It splits .mcd files into constituent channel images 
    by ROI without performing segmentation. Optionally applies preprocessing 
    (spillover correction, hotpixel removal) for review.
    
    Use this mode to:
    - Quickly inspect channel quality before full analysis
    - Test preprocessing parameters
    - Generate channel images for presentation
    - Validate spillover compensation matrices
    
    Parameters
    ----------
    input_path : str
        Glob pattern for input files (.mcd, .tiff, .txt).
        Example: "/path/to/data/*.mcd"
    output_dir : str
        Directory where QC outputs will be saved.
    metadata_csv : str
        Path to metadata CSV file describing antibody panel.
    preprocess_method : str, optional
        Preprocessing to apply: 'hotpixel', 'false', or None.
        If None, outputs raw channels. (default: None)
    full_stack_cppipe : str, optional
        Path to CellProfiler pipeline for custom preprocessing.
        Useful for testing preprocessing parameters. (default: None)
    compensation_tiff : str, optional
        Path to spillover compensation TIFF to test/validate.
        (default: None)
    singularity_bind_path : str, optional
        Singularity bind path, auto-detected if not provided.
        (default: None)
    work_dir : str, optional
        Nextflow working directory. (default: None)
    max_cpus : int, optional
        Maximum CPUs. QC mode is lightweight. (default: 8)
    
    Returns
    -------
    str
        Research log summarizing QC pipeline execution and outputs.
    
    Notes
    -----
    - QC mode is fast (minutes per sample)
    - No segmentation is performed
    - Useful before committing to full segmentation pipeline
    - Can validate preprocessing parameters
    - Outputs individual channel TIFF files organized by ROI
    
    Examples
    --------
    >>> # Basic QC to inspect raw channels
    >>> result = run_deep_imcyto_qc(
    ...     input_path="/data/imc/*.mcd",
    ...     output_dir="./qc_results",
    ...     metadata_csv="./metadata.csv"
    ... )
    
    >>> # QC with preprocessing to test parameters
    >>> result = run_deep_imcyto_qc(
    ...     input_path="/data/imc/*.mcd",
    ...     output_dir="./qc_with_preprocessing",
    ...     metadata_csv="./metadata.csv",
    ...     preprocess_method="hotpixel",
    ...     compensation_tiff="./test_spillover.tiff"
    ... )
    """
    import subprocess
    import os
    import shlex
    from datetime import datetime

    log = []
    log.append(f"# deep-imcyto QC Mode Report")
    log.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    log.append("## Input Validation")
    
    if not os.path.exists(metadata_csv):
        log.append(f"✗ Error: Metadata CSV not found: {metadata_csv}")
        return "\n".join(log)
    log.append(f"✓ Metadata CSV validated")
    
    # Find deep-imcyto
    deep_imcyto_dir = os.path.join(os.path.dirname(__file__), "deep-imcyto")
    if not os.path.exists(deep_imcyto_dir):
        log.append(f"✗ Error: deep-imcyto not found at: {deep_imcyto_dir}")
        return "\n".join(log)
    
    main_nf = os.path.join(deep_imcyto_dir, "main.nf")
    log.append(f"✓ deep-imcyto found")
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Auto-detect bind path
    if singularity_bind_path is None:
        input_abs = os.path.abspath(input_path.split('*')[0])
        singularity_bind_path = f"/{input_abs.split(os.sep)[1]}"
    
    # Build command
    cmd = [
        "nextflow", "run", main_nf,
        "--input", input_path,
        "--outdir", output_dir,
        "--metadata", metadata_csv,
        "--segmentation_workflow", "QC",
        "--singularity_bind_path", singularity_bind_path,
        "--max_cpus", str(max_cpus),
        "-profile", profile
    ]
    
    if work_dir:
        cmd.extend(["-w", work_dir])
    
    if preprocess_method:
        cmd.extend(["--preprocess_method", str(preprocess_method)])
    
    if full_stack_cppipe and os.path.exists(full_stack_cppipe):
        cmd.extend(["--full_stack_cppipe", full_stack_cppipe])
    
    if compensation_tiff and os.path.exists(compensation_tiff):
        cmd.extend(["--compensation_tiff", compensation_tiff])
    
    log.append("\n## Configuration")
    log.append(f"- Mode: QC (Quality Control)")
    log.append(f"- Input: {input_path}")
    log.append(f"- Output: {output_dir}")
    if preprocess_method:
        log.append(f"- Preprocessing: {preprocess_method}")
    if compensation_tiff:
        log.append(f"- Testing spillover compensation")
    
    log.append("\n## Nextflow Execution")
    log.append(f"Command: {shlex.join(cmd)}")
    log.append("\nRunning QC mode (fast, no segmentation)...")
    
    try:
        process = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
            cwd=deep_imcyto_dir
        )
        
        log.append("\n✓ QC pipeline completed!")
        
        if process.stdout:
            stdout_lines = process.stdout.strip().split('\n')
            log.append(f"\n### Output (last 15 lines):")
            log.append('\n'.join(['  ' + line for line in stdout_lines[-15:]]))
    
    except subprocess.CalledProcessError as e:
        log.append(f"\n✗ Error: QC pipeline failed with exit code {e.returncode}")
        if e.stderr:
            log.append(f"\nError output:\n{e.stderr[-1000:]}")
        return "\n".join(log)
    except FileNotFoundError:
        log.append(f"\n✗ Error: 'nextflow' not found. Install from https://www.nextflow.io/")
        return "\n".join(log)
    except Exception as e:
        log.append(f"\n✗ Unexpected error: {e}")
        return "\n".join(log)
    
    # Check outputs
    log.append("\n## Results")
    try:
        if os.path.exists(output_dir):
            # Count channel images
            tiff_files = []
            for root, dirs, files in os.walk(output_dir):
                tiff_files.extend([f for f in files if f.endswith(('.tiff', '.tif'))])
            
            if tiff_files:
                log.append(f"✓ Generated {len(tiff_files)} channel TIFF files")
                log.append(f"  Output directory: {output_dir}")
                
                # Identify ROIs
                roi_dirs = set()
                for root, dirs, files in os.walk(output_dir):
                    if any(f.endswith(('.tiff', '.tif')) for f in files):
                        roi_dirs.add(os.path.basename(root))
                
                if roi_dirs:
                    log.append(f"  ROIs processed: {len(roi_dirs)}")
                    for roi in sorted(list(roi_dirs))[:10]:
                        log.append(f"    - {roi}")
    
    except Exception as e:
        log.append(f"⚠ Could not enumerate outputs: {e}")
    
    log.append("\n## Next Steps")
    log.append("QC outputs ready for review!")
    log.append("\n1. Inspect individual channel images for:")
    log.append("   - Signal quality")
    log.append("   - Proper staining patterns")
    log.append("   - Hot pixels or artifacts")
    log.append("   - Spillover effects")
    log.append("2. If preprocessing was applied, verify it looks good")
    log.append("3. Once satisfied, proceed with simple or MCCS segmentation mode")
    log.append("\nVisualization tools:")
    log.append("  - Fiji/ImageJ: excellent for quick inspection")
    log.append("  - napari: Python-based viewer")
    log.append("  - QuPath: for larger/whole-slide images")
    
    return "\n".join(log)

