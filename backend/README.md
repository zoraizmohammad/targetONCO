# targetONCO

AI-powered biomedical oncology agent built with Claude Agent SDK.

## Prerequisites

- **Python** ≥ 3.11
- **Node.js** (for Claude Code CLI)
- **Docker Desktop** (for containerized bioimaging tools)

## Setup (macOS)

### Quick Start (Copy-Paste)

```bash
# 1. Create & activate conda environment
conda create -n treehacks26 python=3.11 -y
conda activate treehacks26

# 2. Install Node.js & Claude Code CLI
brew install node
npm install -g @anthropic-ai/claude-code

# 3. Authenticate Claude Code (one-time interactive step)
claude login

# 4. Install Biomni (use python -m pip to ensure correct env!)
cd /path/to/biomni_standalone
python -m pip install -e .

# 5. Set your API key
export ANTHROPIC_API_KEY="sk-ant-..."
```

### Detailed Steps

### 1. Create Conda Environment

```bash
conda create -n treehacks26 python=3.11 -y
conda activate treehacks26
```

> **Important:** Always use `python -m pip` (not bare `pip`) when installing packages inside a conda environment. Bare `pip` can sometimes resolve to the system Python, installing packages in the wrong place.

### 2. Install Node.js & Claude Code CLI

```bash
brew install node
npm install -g @anthropic-ai/claude-code
```

### 3. Authenticate Claude Code

```bash
claude login
```

This is a one-time interactive step that stores your Claude Pro/Max/Team credentials.

### 4. Install Biomni

```bash
cd /path/to/biomni_standalone
python -m pip install -e .
```

This installs all Python dependencies from `pyproject.toml`, including:

- `claude-agent-sdk` — Python SDK for Claude Code
- `langchain`, `langgraph` — agent framework (used by A1 agent)
- `anthropic` — Anthropic API client
- `pandas`, `numpy`, `tifffile` — data handling

> **Troubleshooting:** If you get `ModuleNotFoundError` after installing, verify pip is pointing to the right env:
> ```bash
> which python   # Should show .../envs/treehacks26/bin/python
> which pip      # Should show .../envs/treehacks26/bin/pip
> ```
> If `pip` points elsewhere, always use `python -m pip install -e .` instead.

### 5. Set Environment Variables

#### Required

```bash
# Option A: Direct Anthropic API key
export ANTHROPIC_API_KEY="sk-ant-..."

# Option B: Proxy API (pick one approach, not both)
export ANTHROPIC_BASE_URL="http://your-proxy:3888/"
export ANTHROPIC_AUTH_TOKEN="sk-..."
```

#### Optional (Biomni Configuration)

```bash
# Working directory (default: data/ relative to project root)
export BIOMNI_PATH="data"

# Timeout in seconds (default: 1800 = 30 min)
export BIOMNI_TIMEOUT_SECONDS="1800"

# Model (default: claude-sonnet-4-20250514)
export BIOMNI_LLM="claude-sonnet-4-20250514"

# Temperature (default: 0.7)
export BIOMNI_TEMPERATURE="0.7"

# Commercial mode — exclude non-commercial datasets (default: false)
export BIOMNI_COMMERCIAL_MODE="false"
```

### 6. Install Docker Desktop (for bioimaging tools)

```bash
brew install --cask docker
```

Then launch Docker Desktop. Biomni tools auto-detect Docker on Mac for running containerized pipelines (segmentation, illumination correction, stitching, etc.).

**Pre-pull Docker Images (Optional but Recommended for Mac)**

Biomni tools automatically detect ARM64 (Apple Silicon) and pull ARM64-optimized images on first use. To pre-download them:

```bash
# Core OncoPathology pipeline tools (ARM64 for Mac)
docker pull labsyspharm/mcquant:arm64-local
docker pull labsyspharm/unmicst:arm64-local
docker pull labsyspharm/scimap:arm64-local
docker pull labsyspharm/s3segmenter:arm64-local

# Additional imaging tools
docker pull labsyspharm/basic-illumination:latest
docker pull labsyspharm/ashlar:latest

# TMA dearraying
docker pull labsyspharm/unetcoreograph:latest

# Verify images
docker images | grep labsyspharm
```

Docker images are pulled automatically when tools run, so this step is optional.

## Working Directory

The agent operates in `data/` (relative to the project root) by default. Override with `BIOMNI_PATH` or the `--path` CLI flag. Place your input data there and the agent will read from / write to that directory.

```bash
mkdir -p data
```

## Usage

### CLI (Interactive)

```bash
biomni
```

### CLI (Non-Interactive)

```bash
biomni -p "Quantify cells from spatial proteomics images"
```

### CLI Options

```
biomni [options] [prompt]

Options:
  -p, --print                     Print response and exit (non-interactive)
  -v, --verbose                   Show detailed progress
  --commercial                    Use commercial mode
  --path <path>                   Path to working directory
  --model <model>                 Model to use (e.g., claude-sonnet-4-5)
  --dangerously-skip-permissions  Skip permission prompts
  --version                       Output the version number
  -h, --help                      Display help
```

### Python API

```python
from biomni.agent import ClaudeSDKAgent

agent = ClaudeSDKAgent(
    model="claude-sonnet-4-20250514",
    permission_mode="bypassPermissions",
)

# Single query
result = agent.go("List files in the working directory")
print(result)

# Multi-turn (session maintained automatically)
result = agent.go("Now analyze the CSV files you found")
print(result)

# Reset conversation
agent.reset_session()
```

### Runner Script

```bash
python run_agent.py "Your prompt here" --api-key sk-ant-...
python run_agent.py --prompt-file prompt.txt --output-dir ./logs
```

## Agent Architectures

| Agent | File | Description | Temperature Control |
|-------|------|-------------|---------------------|
| **ClaudeSDKAgent** | `biomni/agent/claude_sdk_agent.py` | Uses Claude Agent SDK (wraps Claude Code CLI). Recommended. Default model: `claude-sonnet-4-20250514`. | Not configurable (SDK default) |
| **A1** | `biomni/agent/a1.py` | LangGraph-based agent with Anthropic API. Default model: `claude-sonnet-4-20250514`. | Configurable via `BIOMNI_TEMPERATURE` (default: 0.7) |

## Verify Installation

```bash
# Check SDK import
python -c "from claude_agent_sdk import query, ClaudeAgentOptions; print('claude-agent-sdk OK')"

# Check biomni import
python -c "from biomni.agent import ClaudeSDKAgent; print('ClaudeSDKAgent OK')"

# Check version
biomni --version
```
