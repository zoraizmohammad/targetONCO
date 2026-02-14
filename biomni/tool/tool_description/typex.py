"""
Tool descriptions for TYPEx cell phenotyping functions.

TYPEx is a Nextflow pipeline for deep cell phenotyping with multiplex imaging.
It provides automated cell type annotation, multi-tiered classification, and 
tissue compartment quantification.
"""

description = [
    {
        "name": "run_typex_standalone",
        "description": "Run TYPEx in standalone mode using a single-cell objects table. This mode is suitable when you have a pre-generated table of single-cell marker intensities and coordinates (e.g., from CellProfiler, QuPath, or other segmentation tools) and want to perform automated phenotyping based on user-defined rules. It handles marker scaling, normalization, and classification.",
        "required_parameters": [
            {
                "name": "input_table",
                "type": "str",
                "default": None,
                "description": "Path to the input cell objects table. This must be a tab-delimited text file containing columns for 'imagename', spatial coordinates (X, Y), and marker intensities. Each row represents a single cell."
            },
            {
                "name": "sample_file",
                "type": "str",
                "default": None,
                "description": "Path to the sample metadata file (tab-delimited). Must contain an 'imagename' column that matches the values in the input table, along with any experimental conditions or batch information."
            },
            {
                "name": "output_dir",
                "type": "str",
                "default": None,
                "description": "Directory where all results will be saved. The pipeline creates a 'TYPEx' subdirectory within this folder."
            },
            {
                "name": "annotation_config",
                "type": "str",
                "default": None,
                "description": "Path to a JSON configuration file containing cell type definitions. This file defines the hierarchy of cell types and the markers used to identify them (e.g., positive/negative rules)."
            }
        ],
        "optional_parameters": [
            {
                "name": "params_config",
                "type": "str",
                "default": None,
                "description": "Path to a JSON configuration file containing specific typing parameters (e.g., clustering methods, normalization settings). If not provided, default parameters within the TYPEx package are used."
            },
            {
                "name": "color_config",
                "type": "str",
                "default": None,
                "description": "Path to a JSON file defining color codes for each cell type. Used for generating visualization plots and maps."
            },
            {
                "name": "release",
                "type": "str",
                "default": "typex_run",
                "description": "A unique identifier for this analysis run. This string is used in the output directory structure to organize results."
            },
            {
                "name": "work_dir",
                "type": "str",
                "default": None,
                "description": "Nextflow working directory for intermediate files. If not specified, a default 'work' directory is created."
            },
            {
                "name": "max_memory",
                "type": "int",
                "default": 128,
                "description": "Maximum memory allocation in GB (e.g., 128 for 128GB, 250 for 250GB). TYPEx internally adds the GB suffix."
            },
            {
                "name": "max_cpus",
                "type": "int",
                "default": 16,
                "description": "Maximum number of CPUs to use for parallel processing."
            },
            {
                "name": "profile",
                "type": "str",
                "default": "singularity",
                "description": "Execution profile to use. Options: 'singularity' (default) or 'docker'. Determines which container technology Nextflow uses."
            }
        ]
    },
    {
        "name": "run_typex_deep_imcyto",
        "description": "Run TYPEx on the output of the deep-imcyto segmentation pipeline. This mode is optimized for integrating segmentation results with phenotyping. It automatically handles the directory structure produced by deep-imcyto and enables advanced features like multi-tiered phenotyping and tissue segmentation overlay.",
        "required_parameters": [
            {
                "name": "input_dir",
                "type": "str",
                "default": None,
                "description": "Path to the directory containing deep-imcyto results (typically the release directory, e.g., 'results/deep-imcyto/my_run/'). TYPEx expects specific file naming conventions within this folder."
            },
            {
                "name": "sample_file",
                "type": "str",
                "default": None,
                "description": "Path to the sample metadata file (tab-delimited)."
            },
            {
                "name": "output_dir",
                "type": "str",
                "default": None,
                "description": "Directory where results will be saved."
            },
            {
                "name": "annotation_config",
                "type": "str",
                "default": None,
                "description": "Path to the JSON file containing cell type definitions."
            }
        ],
        "optional_parameters": [
            {
                "name": "params_config",
                "type": "str",
                "default": None,
                "description": "Path to typing parameters JSON file."
            },
            {
                "name": "color_config",
                "type": "str",
                "default": None,
                "description": "Path to cell type colors JSON file."
            },
            {
                "name": "tissue_seg_model",
                "type": "str",
                "default": None,
                "description": "Path to an Ilastik project file (.ilp) for tissue segmentation (e.g., Tumor vs Stroma classification). If provided, cell counts will be stratified by tissue compartment."
            },
            {
                "name": "overlay_config_file",
                "type": "str",
                "default": None,
                "description": "Path to a JSON config file for tissue segmentation overlay settings."
            },
            {
                "name": "release",
                "type": "str",
                "default": "typex_deep_imcyto_run",
                "description": "Unique run identifier."
            },
            {
                "name": "work_dir",
                "type": "str",
                "default": None,
                "description": "Nextflow working directory."
            },
            {
                "name": "max_memory",
                "type": "int",
                "default": 128,
                "description": "Maximum memory allocation in GB (e.g., 128 for 128GB)."
            },
            {
                "name": "max_cpus",
                "type": "int",
                "default": 16,
                "description": "Maximum CPUs."
            },
            {
                "name": "profile",
                "type": "str",
                "default": "singularity",
                "description": "Execution profile ('singularity' or 'docker')."
            }
        ]
    }
]

