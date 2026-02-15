"""
Modal Sandbox for isolated code execution.

This module provides a stateful, sandboxed Python environment running on Modal's
cloud infrastructure. The agent can execute arbitrary Python scripts inside the
sandbox without affecting the local machine.

Based on Modal's simple_code_interpreter pattern:
https://modal.com/docs/examples/simple_code_interpreter

Requirements:
    - modal package installed: pip install modal
    - Modal account configured: modal setup
"""

import inspect
import json
from typing import Any

import modal


# ---------------------------------------------------------------------------
# Driver program – runs *inside* the Modal Sandbox
# ---------------------------------------------------------------------------

def _driver_program():
    """Listens on stdin for JSON commands, executes code, returns results on stdout."""
    import json
    import sys
    import traceback
    from contextlib import redirect_stderr, redirect_stdout
    from io import StringIO

    globals_dict: dict[str, Any] = {}

    while True:
        try:
            line = input()
        except EOFError:
            break

        try:
            command = json.loads(line)
        except json.JSONDecodeError as e:
            print(json.dumps({"stdout": "", "stderr": f"Invalid JSON: {e}", "exit_code": 1}), flush=True)
            continue

        code = command.get("code")
        if code is None:
            print(json.dumps({"stdout": "", "stderr": "No code provided", "exit_code": 1}), flush=True)
            continue

        stdout_io, stderr_io = StringIO(), StringIO()
        exit_code = 0

        with redirect_stdout(stdout_io), redirect_stderr(stderr_io):
            try:
                exec(code, globals_dict)
            except Exception:
                traceback.print_exc(file=sys.stderr)
                exit_code = 1

        print(
            json.dumps({
                "stdout": stdout_io.getvalue(),
                "stderr": stderr_io.getvalue(),
                "exit_code": exit_code,
            }),
            flush=True,
        )


# ---------------------------------------------------------------------------
# Sandbox image – pre-installs biomni dependencies
# ---------------------------------------------------------------------------

SANDBOX_IMAGE = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git", "curl")
    .pip_install(
        "numpy",
        "pandas",
        "tifffile",
        "scikit-image",
        "scipy",
        "matplotlib",
    )
)


# ---------------------------------------------------------------------------
# SandboxSession – manages a persistent Modal Sandbox
# ---------------------------------------------------------------------------

class SandboxSession:
    """A persistent, stateful code execution session running in a Modal Sandbox.

    Usage::

        session = SandboxSession()
        session.start()

        result = session.run("x = 1 + 1")
        result = session.run("print(x)")  # prints 2 – state persists

        session.stop()
    """

    def __init__(self, image: modal.Image | None = None, timeout: int = 30 * 60):
        """
        Parameters
        ----------
        image : modal.Image, optional
            Custom Modal Image. Defaults to SANDBOX_IMAGE with common scientific packages.
        timeout : int
            Sandbox timeout in seconds. Default 30 minutes.
        """
        self.image = image or SANDBOX_IMAGE
        self.timeout = timeout
        self._sandbox = None
        self._process = None
        self._reader = None
        self._writer = None
        self._app = None

    @property
    def is_running(self) -> bool:
        return self._sandbox is not None and self._process is not None

    def start(self) -> str:
        """Start the sandbox and return its ID."""
        self._app = modal.App.lookup("targetonco-sandbox", create_if_missing=True)
        self._sandbox = modal.Sandbox.create(
            app=self._app,
            image=self.image,
            timeout=self.timeout,
        )

        # Launch the driver program inside the sandbox
        driver_src = inspect.getsource(_driver_program)
        driver_cmd = f"{driver_src}\n\n_driver_program()"
        self._process = self._sandbox.exec("python", "-u", "-c", driver_cmd, bufsize=1)

        self._writer = self._process.stdin
        self._reader = iter(self._process.stdout)

        sandbox_id = self._sandbox.object_id
        return sandbox_id

    def run(self, code: str) -> dict[str, Any]:
        """Execute Python code in the sandbox and return the result.

        Parameters
        ----------
        code : str
            Python code to execute. Variables persist between calls.

        Returns
        -------
        dict
            {"stdout": str, "stderr": str, "exit_code": int}
        """
        if not self.is_running:
            raise RuntimeError("Sandbox not started. Call .start() first.")

        self._writer.write(json.dumps({"code": code}) + "\n")
        self._writer.drain()

        raw = next(self._reader)
        return json.loads(raw)

    def stop(self):
        """Terminate the sandbox and release resources."""
        if self._sandbox is not None:
            self._sandbox.terminate()
        self._sandbox = None
        self._process = None
        self._reader = None
        self._writer = None


# ---------------------------------------------------------------------------
# Module-level convenience API (what the agent imports)
# ---------------------------------------------------------------------------

_session: SandboxSession | None = None


def create_sandbox(timeout: int = 30 * 60) -> str:
    """Create and start a Modal Sandbox session.

    Parameters
    ----------
    timeout : int
        Maximum sandbox lifetime in seconds (default 30 minutes).

    Returns
    -------
    str
        The sandbox ID.

    Examples
    --------
    >>> sandbox_id = create_sandbox()
    >>> print(f"Sandbox ready: {sandbox_id}")
    """
    global _session
    if _session is not None and _session.is_running:
        return _session._sandbox.object_id

    _session = SandboxSession(timeout=timeout)
    return _session.start()


def run_in_sandbox(code: str) -> dict[str, Any]:
    """Execute Python code inside the active Modal Sandbox.

    The sandbox is stateful — variables defined in one call are available in
    subsequent calls.

    Parameters
    ----------
    code : str
        Python source code to execute.

    Returns
    -------
    dict
        {"stdout": str, "stderr": str, "exit_code": int}

    Examples
    --------
    >>> create_sandbox()
    >>> run_in_sandbox("import numpy as np")
    >>> result = run_in_sandbox("print(np.array([1,2,3]).mean())")
    >>> print(result["stdout"])  # "2.0"
    """
    if _session is None or not _session.is_running:
        create_sandbox()

    return _session.run(code)


def terminate_sandbox() -> None:
    """Stop the active Modal Sandbox and release cloud resources.

    Examples
    --------
    >>> terminate_sandbox()
    """
    global _session
    if _session is not None:
        _session.stop()
        _session = None


# ---------------------------------------------------------------------------
# Script runner – convenience for executing .py files
# ---------------------------------------------------------------------------

def run_script_in_sandbox(script_path: str) -> dict[str, Any]:
    """Read a local Python script and execute it in the Modal Sandbox.

    Parameters
    ----------
    script_path : str
        Path to a .py file on the local machine.

    Returns
    -------
    dict
        {"stdout": str, "stderr": str, "exit_code": int}

    Examples
    --------
    >>> create_sandbox()
    >>> result = run_script_in_sandbox("./run_quantification.py")
    >>> print(result["stdout"])
    """
    import os

    if not os.path.isfile(script_path):
        return {"stdout": "", "stderr": f"File not found: {script_path}", "exit_code": 1}

    with open(script_path) as f:
        code = f.read()

    return run_in_sandbox(code)
