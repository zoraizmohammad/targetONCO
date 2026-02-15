description = [
    {
        "name": "create_sandbox",
        "description": "Create and start an isolated Modal cloud sandbox for executing Python code remotely. The sandbox is stateful — variables persist across calls. ⚠️ Only use when the user explicitly requests cloud/remote execution.",
        "required_parameters": [],
        "optional_parameters": [
            {
                "name": "timeout",
                "type": "int",
                "default": 1800,
                "description": "Maximum sandbox lifetime in seconds (default 30 minutes)."
            }
        ]
    },
    {
        "name": "run_in_sandbox",
        "description": "Execute Python code inside the active Modal cloud sandbox. Variables defined in one call persist in subsequent calls. Pre-installed packages: numpy, pandas, tifffile, scikit-image, scipy, matplotlib. ⚠️ Only use when the user explicitly requests cloud/remote execution.",
        "required_parameters": [
            {
                "name": "code",
                "type": "str",
                "default": None,
                "description": "Python source code to execute inside the sandbox."
            }
        ],
        "optional_parameters": []
    },
    {
        "name": "terminate_sandbox",
        "description": "Stop the active Modal cloud sandbox and release cloud resources. ⚠️ Only use when the user explicitly requests cloud/remote execution.",
        "required_parameters": [],
        "optional_parameters": []
    },
    {
        "name": "run_script_in_sandbox",
        "description": "Read a local Python script and execute it inside the Modal cloud sandbox. ⚠️ Only use when the user explicitly requests cloud/remote execution.",
        "required_parameters": [
            {
                "name": "script_path",
                "type": "str",
                "default": None,
                "description": "Path to a .py file on the local machine to run in the cloud sandbox."
            }
        ],
        "optional_parameters": []
    }
]
