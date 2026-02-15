"""
Tool descriptions for deep-imcyto cell segmentation functions.

deep-imcyto is a comprehensive deep learning-based pipeline for imaging mass cytometry
(IMC) single-cell segmentation. Unlike OncoPathology's modular approach, deep-imcyto provides
an integrated end-to-end solution with U-Net++ nuclear segmentation and two cell
segmentation modes (simple dilation and MCCS).
"""

description = [
    {
        "name": "run_deep_imcyto_simple_segmentation",
        "description": "Run deep-imcyto pipeline in simple segmentation mode for rapid single-cell segmentation of imaging mass cytometry (IMC) data. This mode uses U-Net++ deep learning for highly accurate nuclear segmentation, then approximates whole cells by dilating nuclei masks by a specified radius. Faster than MCCS mode and works well when precise cell boundaries are not critical. The pipeline handles everything from raw .mcd files through to single-cell measurements. Includes preprocessing (hotpixel removal, spillover correction), U-Net++ nuclear segmentation trained on diverse tissue types, cell approximation via dilation, single-cell measurements extraction, and QC visualizations. Typical processing time: 30-60 minutes per ROI.",
        "required_parameters": [
            {
                "name": "input_path",
                "type": "str",
                "default": None,
                "description": "Glob pattern for input IMC files. Supported formats: .mcd (raw IMC), .tiff, .txt. IMPORTANT: Must be in quotes to prevent shell expansion. Examples: '/path/to/data/*.mcd' or '/path/to/data/*/*/*.tiff'"
            },
            {
                "name": "output_dir",
                "type": "str",
                "default": None,
                "description": "Directory where all pipeline results will be saved. Creates subdirectories for each processing stage (preprocessing, segmentation, measurements, QC, pipeline_info)."
            },
            {
                "name": "metadata_csv",
                "type": "str",
                "default": None,
                "description": "Path to metadata CSV file describing the antibody panel and which channels to use. Must contain columns: 'metal' (metal tags from panel), 'full_stack' (1 or 0 to include/exclude channel in full stack processing). Example format available in deep-imcyto test-datasets."
            },
            {
                "name": "nuclear_weights_directory",
                "type": "str",
                "default": None,
                "description": "Path to directory containing trained U-Net++ deep learning model weights for nuclear segmentation. Download trained weights from deep-imcyto Zenodo repository: https://doi.org/10.5281/zenodo.7573269 (approx 1GB). The U-Net++ model is trained on 7 diverse tissue types with various morphologies."
            }
        ],
        "optional_parameters": [
            {
                "name": "nuclear_dilation_radius",
                "type": "int",
                "default": 5,
                "description": "Number of pixels to dilate nuclei masks to approximate cell boundaries. Larger values create larger estimated cell areas. Typical range: 1-10 pixels. Consider tissue cellularity and cell size when choosing. For dense tissues use smaller values (1-3), for sparse tissues use larger values (5-10)."
            },
            {
                "name": "preprocess_method",
                "type": "str",
                "default": "hotpixel",
                "description": "Preprocessing method to apply to images. Options: 'hotpixel' (recommended for IMC, removes hot pixels using median filter), 'false' or None (no preprocessing, use raw images), or custom via full_stack_cppipe parameter. Hotpixel removal is strongly recommended for IMC data."
            },
            {
                "name": "n_neighbours",
                "type": "int",
                "default": 5,
                "description": "Number of neighbors to consider for hotpixel removal algorithm. Higher values = more aggressive filtering. Typical range: 3-7. Use 5 for standard IMC data."
            },
            {
                "name": "full_stack_cppipe",
                "type": "str",
                "default": None,
                "description": "Path to custom CellProfiler pipeline file (.cppipe format) for advanced preprocessing of the full antibody panel stack. Use this for custom filtering, spillover compensation workflows, or other advanced preprocessing. If not provided, uses default preprocessing specified by preprocess_method. Create/edit .cppipe files using CellProfiler GUI."
            },
            {
                "name": "compensation_tiff",
                "type": "str",
                "default": None,
                "description": "Path to TIFF file containing spillover compensation matrix (for IMC) or illumination correction function (for IF/IHC). Applied during preprocessing stage if provided. Required for spillover-corrected IMC analysis."
            },
            {
                "name": "plugins_dir",
                "type": "str",
                "default": None,
                "description": "Path to directory containing CellProfiler custom plugins. Required only if using custom CellProfiler pipelines (.cppipe files) that depend on special modules. Example plugins from Bodenmiller lab: smoothmultichannel.py, measureobjectintensitymultichannel.py (available at github.com/BodenmillerGroup/ImcPluginsCP)."
            },
            {
                "name": "singularity_bind_path",
                "type": "str",
                "default": None,
                "description": "Path binding for Singularity container. Should be the root of your data/project directory tree (e.g., '/data', '/camp', '/home'). Allows container to access your files. If not provided, attempts auto-detection from input_path."
            },
            {
                "name": "work_dir",
                "type": "str",
                "default": None,
                "description": "Nextflow working directory for intermediate files. Can grow large (GBs) during processing. If None, creates 'work/' subdirectory in current directory. Can be deleted after successful pipeline completion."
            },
            {
                "name": "max_memory",
                "type": "str",
                "default": "128.GB",
                "description": "Maximum memory available to pipeline (e.g., '128.GB', '256.GB', '512.GB'). Pipeline will not exceed this limit. Adjust based on your system resources and image sizes."
            },
            {
                "name": "max_cpus",
                "type": "int",
                "default": 16,
                "description": "Maximum number of CPUs available for parallel processing. Higher values speed up processing of multiple ROIs/images. Set based on your compute resources (8-32 typical for HPC)."
            },
            {
                "name": "email",
                "type": "str",
                "default": None,
                "description": "Email address for pipeline completion notification. Nextflow will send execution summary when pipeline finishes (requires configured email in Nextflow)."
            }
        ]
    },
    {
        "name": "run_deep_imcyto_mccs_segmentation",
        "description": "Run deep-imcyto pipeline in MCCS (Multiplexed Consensus Cell Segmentation) mode for highly accurate whole-cell segmentation of IMC data. MCCS provides superior cell boundary detection compared to simple dilation by combining U-Net++ nuclear predictions with CellProfiler-based progressive masking using membrane and cytoplasm marker channels. More accurate than simple mode but requires custom CellProfiler pipelines tailored to your antibody panel. Best for applications requiring precise cell boundaries (e.g., cell-cell interaction analysis, morphology studies). Workflow: parse IMC data → preprocess full stack → create MCCS marker stack → U-Net++ nuclear segmentation → MCCS CellProfiler cell segmentation → single-cell measurements → QC. Processing time: 1-2 hours per ROI.",
        "required_parameters": [
            {
                "name": "input_path",
                "type": "str",
                "default": None,
                "description": "Glob pattern for input IMC files (.mcd, .tiff, .txt). Must be in quotes. Example: '/path/to/data/*.mcd'"
            },
            {
                "name": "output_dir",
                "type": "str",
                "default": None,
                "description": "Directory where all MCCS pipeline results will be saved. Creates organized subdirectories for each processing stage."
            },
            {
                "name": "metadata_csv",
                "type": "str",
                "default": None,
                "description": "Path to metadata CSV file with three required columns: 'metal' (metal tags from panel), 'full_stack' (1/0 for full stack inclusion), 'mccs_stack' (1/0 for MCCS stack inclusion). The MCCS stack should include channels with good membrane and cytoplasm markers (e.g., CD45, PanCK, Vimentin, etc.). Exclude nuclear-only markers from MCCS stack."
            },
            {
                "name": "nuclear_weights_directory",
                "type": "str",
                "default": None,
                "description": "Path to trained U-Net++ model weights directory. Download from: https://doi.org/10.5281/zenodo.7573269"
            },
            {
                "name": "segmentation_cppipe",
                "type": "str",
                "default": None,
                "description": "Path to CellProfiler segmentation pipeline file (.cppipe) that performs MCCS cell segmentation. This pipeline should: (1) load nuclear predictions from U-Net++, (2) use membrane/cytoplasm markers from MCCS stack, (3) identify cells as secondary objects using nuclear seeds and membrane signals, (4) measure single-cell intensities for all channels. Example pipelines available in deep-imcyto/assets/cppipes/. Must be created/edited using CellProfiler GUI to match your antibody panel."
            },
            {
                "name": "full_stack_cppipe",
                "type": "str",
                "default": None,
                "description": "Path to CellProfiler pipeline for preprocessing the complete antibody stack. Typically includes: hotpixel removal, median/gaussian filtering, optional spillover compensation. This preprocessed stack is used for final single-cell measurements."
            },
            {
                "name": "mccs_stack_cppipe",
                "type": "str",
                "default": None,
                "description": "Path to CellProfiler pipeline for creating the MCCS composite stack from selected membrane/cytoplasm markers. This pipeline should merge channels specified in metadata_csv where mccs_stack=1, typically creating an RGB composite of membrane markers, cytoplasm markers, and nuclei for optimal cell boundary detection."
            },
            {
                "name": "plugins_dir",
                "type": "str",
                "default": None,
                "description": "Path to directory containing CellProfiler custom plugins. REQUIRED for MCCS mode as MCCS pipelines typically use Bodenmiller lab custom modules like smoothmultichannel.py and measureobjectintensitymultichannel.py. Download from: github.com/BodenmillerGroup/ImcPluginsCP"
            }
        ],
        "optional_parameters": [
            {
                "name": "preprocess_method",
                "type": "str",
                "default": "hotpixel",
                "description": "Preprocessing method: 'hotpixel' (recommended), 'false' (none), or custom via full_stack_cppipe."
            },
            {
                "name": "n_neighbours",
                "type": "int",
                "default": 5,
                "description": "Number of neighbors for hotpixel removal (3-7 typical)."
            },
            {
                "name": "compensation_tiff",
                "type": "str",
                "default": None,
                "description": "Path to spillover compensation or illumination correction TIFF file."
            },
            {
                "name": "singularity_bind_path",
                "type": "str",
                "default": None,
                "description": "Singularity container bind path (e.g., '/data'). Auto-detected if not provided."
            },
            {
                "name": "work_dir",
                "type": "str",
                "default": None,
                "description": "Nextflow working directory for intermediate files."
            },
            {
                "name": "max_memory",
                "type": "str",
                "default": "128.GB",
                "description": "Maximum memory allocation (e.g., '128.GB', '256.GB')."
            },
            {
                "name": "max_cpus",
                "type": "int",
                "default": 16,
                "description": "Maximum CPUs for parallel processing."
            },
            {
                "name": "email",
                "type": "str",
                "default": None,
                "description": "Email for pipeline completion notification."
            }
        ]
    },
    {
        "name": "run_deep_imcyto_qc",
        "description": "Run deep-imcyto in QC (Quality Control) mode for rapid inspection of IMC data channels without performing segmentation. QC mode provides quick access to individual channels split by ROI, making it ideal for: (1) quickly inspecting channel quality before committing to full analysis, (2) testing preprocessing parameters (spillover correction, hotpixel removal), (3) generating channel images for presentations, (4) validating spillover compensation matrices. This mode splits .mcd files into constituent channel TIFF images organized by ROI, optionally applies preprocessing for review, and completes in minutes rather than hours. No segmentation is performed. Use this before running simple or MCCS modes to ensure data quality and preprocessing parameters are appropriate.",
        "required_parameters": [
            {
                "name": "input_path",
                "type": "str",
                "default": None,
                "description": "Glob pattern for input IMC files (.mcd, .tiff, .txt). Example: '/path/to/data/*.mcd'"
            },
            {
                "name": "output_dir",
                "type": "str",
                "default": None,
                "description": "Directory where QC outputs (individual channel images organized by ROI) will be saved."
            },
            {
                "name": "metadata_csv",
                "type": "str",
                "default": None,
                "description": "Path to metadata CSV file describing antibody panel and channel organization."
            }
        ],
        "optional_parameters": [
            {
                "name": "preprocess_method",
                "type": "str",
                "default": None,
                "description": "Preprocessing to apply for QC: 'hotpixel', 'false', or None (raw channels). Useful for comparing raw vs preprocessed images to validate preprocessing parameters."
            },
            {
                "name": "full_stack_cppipe",
                "type": "str",
                "default": None,
                "description": "Path to CellProfiler pipeline for custom preprocessing testing. Use this to validate custom preprocessing workflows before full analysis."
            },
            {
                "name": "compensation_tiff",
                "type": "str",
                "default": None,
                "description": "Path to spillover compensation TIFF to test/validate. QC mode is useful for validating that compensation matrices are working correctly before full pipeline runs."
            },
            {
                "name": "singularity_bind_path",
                "type": "str",
                "default": None,
                "description": "Singularity bind path, auto-detected if not provided."
            },
            {
                "name": "work_dir",
                "type": "str",
                "default": None,
                "description": "Nextflow working directory."
            },
            {
                "name": "max_cpus",
                "type": "int",
                "default": 8,
                "description": "Maximum CPUs (QC mode is lightweight, 8 is usually sufficient)."
            }
        ]
    }
]

