description = [
    {
        "name": "run_unmicst",
        "description": "Run UnMICST nuclei probability map generation on Modal cloud. Call with .remote() for single images or .map() for parallel batch processing. ⚠️ Only use when the user explicitly requests cloud/remote execution.",
        "required_parameters": [
            {
                "name": "image_path",
                "type": "str",
                "default": None,
                "description": "Path to input image inside the /pipeline volume."
            },
            {
                "name": "output_dir",
                "type": "str",
                "default": None,
                "description": "Path for output inside the /pipeline volume."
            }
        ],
        "optional_parameters": [
            {
                "name": "channel",
                "type": "int",
                "default": 1,
                "description": "DNA/DAPI channel (1-indexed). Default 1."
            },
            {
                "name": "model",
                "type": "str",
                "default": "unmicst-solo",
                "description": "UnMICST model variant. Default 'unmicst-solo'."
            },
            {
                "name": "scaling_factor",
                "type": "float",
                "default": 1.0,
                "description": "Pixel size adjustment factor. Default 1.0."
            }
        ]
    },
    {
        "name": "run_s3segmenter",
        "description": "Run S3Segmenter cell segmentation on Modal cloud from probability maps. Call with .remote() for single images or .map() for parallel batch processing. ⚠️ Only use when the user explicitly requests cloud/remote execution.",
        "required_parameters": [
            {
                "name": "image_path",
                "type": "str",
                "default": None,
                "description": "Path to original image inside /pipeline volume."
            },
            {
                "name": "prob_maps_dir",
                "type": "str",
                "default": None,
                "description": "Directory containing NucleiPM/ContoursPM files."
            },
            {
                "name": "output_dir",
                "type": "str",
                "default": None,
                "description": "Path for segmentation output."
            }
        ],
        "optional_parameters": [
            {
                "name": "nuclei_region",
                "type": "str",
                "default": "watershedContourInt",
                "description": "Segmentation method. Default 'watershedContourInt'."
            },
            {
                "name": "segment_cytoplasm",
                "type": "bool",
                "default": False,
                "description": "Whether to segment cytoplasm. Default False."
            }
        ]
    },
    {
        "name": "run_mcquant",
        "description": "Run mcquant single-cell quantification on Modal cloud. Call with .remote() for single images or .map() for parallel batch processing. ⚠️ Only use when the user explicitly requests cloud/remote execution.",
        "required_parameters": [
            {
                "name": "image_path",
                "type": "str",
                "default": None,
                "description": "Path to multi-channel image."
            },
            {
                "name": "mask_path",
                "type": "str",
                "default": None,
                "description": "Path to segmentation mask."
            },
            {
                "name": "channel_names_path",
                "type": "str",
                "default": None,
                "description": "Path to CSV file with channel names."
            },
            {
                "name": "output_dir",
                "type": "str",
                "default": None,
                "description": "Path for quantification output."
            }
        ],
        "optional_parameters": []
    },
    {
        "name": "batch_run_unmicst",
        "description": "Run UnMICST on multiple images in parallel on Modal cloud. ⚠️ Only use when the user explicitly requests cloud/remote execution.",
        "required_parameters": [
            {
                "name": "image_output_pairs",
                "type": "list[dict]",
                "default": None,
                "description": "List of dicts with keys: image_path, output_dir, and optionally channel, model, scaling_factor."
            }
        ],
        "optional_parameters": []
    }
]
