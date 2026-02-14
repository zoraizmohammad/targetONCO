"""
Biomni Agent using Official Claude Agent SDK.

This module uses the official Claude Agent SDK (claude-agent-sdk)
for building agents with Claude Code CLI.

Requirements:
    - Claude Code CLI installed: npm install -g @anthropic-ai/claude-code
    - Logged in: claude login
    - Python SDK: pip install claude-agent-sdk

Official SDK Documentation:
    https://platform.claude.com/docs/en/agent-sdk/python
"""

import asyncio
import os
from pathlib import Path
from typing import Any, AsyncIterator

from claude_agent_sdk import query, ClaudeAgentOptions

from biomni.config import default_config
from biomni.utils import read_module2api


# Skill retrieval configuration
SKILL_KEYWORDS = {
    "annotation/cell_type_annotation.md": [
        "annotation", "annotate", "cell type", "celltype", "cell-type",
        "label cells", "identify cell", "cluster annotation"
    ],
    "clustering/cell_clustering.md": [
        "cluster", "clustering", "phenograph", "leiden", "louvain",
        "group cells", "cell population"
    ],
    "segmentation/cell_segmentation.md": [
        "segment", "segmentation", "unmicst", "s3segmenter", "cell mask",
        "nucleus detection", "cell detection"
    ],
    "imaging/illumination_correction.md": [
        "illumination", "flat-field", "dark-field", "ffp", "dfp",
        "basic_illumination", "correction profile"
    ],
    "imaging/stitching.md": [
        "stitch", "stitching", "ashlar", "register", "align",
        "tile", "mosaic"
    ],
    "quantification/cell_quantification.md": [
        "quantif", "mcquant", "intensity", "expression",
        "measure marker", "extract feature"
    ],
    "visualization/3d_cell_visualization.md": [
        "visualiz", "3d", "3-d", "point cloud", "render",
        "plot cells", "show cells", "display", "interactive",
        "html viewer", "cell atlas", "cell landscape"
    ],
}


class ClaudeSDKAgent:
    """Biomni Agent using Official Claude Agent SDK.

    This agent uses the official Claude Agent SDK which leverages
    Claude Code CLI and your Claude Pro/Max subscription.

    Multi-turn conversation is implemented using session_id from
    the SDK's SystemMessage, following the official pattern:
    https://platform.claude.com/docs/en/agent-sdk/sessions

    Usage:
        agent = ClaudeSDKAgent()

        # Synchronous (recommended for scripts and REPL)
        result = agent.go("Analyze this gene expression data")

        # Multi-turn conversation (automatically maintains session)
        result = agent.go("Follow up question")  # Continues same session

        # Start new conversation
        agent.reset_session()

        # Async streaming
        async for msg in agent.go_stream("Your task"):
            print(msg)
    """

    def __init__(
        self,
        path: str | None = None,
        timeout_seconds: int | None = None,
        commercial_mode: bool | None = None,
        model: str | None = None,
        permission_mode: str = "default",
    ):
        """Initialize the Claude SDK Agent.

        Args:
            path: Path to the data directory
            timeout_seconds: Timeout for code execution in seconds
            commercial_mode: If True, excludes datasets that require commercial licenses
            model: Model to use (e.g., "claude-sonnet-4-5", "claude-opus-4-1-20250805")
            permission_mode: Permission strategy:
                - "default": Requires approval for each action
                - "acceptEdits": Auto-approves file edits, prompts for others
                - "bypassPermissions": Fully autonomous (use with caution)
        """
        # Session management - official SDK pattern
        self._session_id: str | None = None

        # Use default_config values for unspecified parameters
        if path is None:
            path = default_config.path
        # Resolve relative paths against the project root
        if not os.path.isabs(path):
            project_root = Path(__file__).parent.parent.parent
            path = str(project_root / path)
        if timeout_seconds is None:
            timeout_seconds = default_config.timeout_seconds
        if commercial_mode is None:
            commercial_mode = default_config.commercial_mode

        # Import appropriate env_desc based on commercial_mode
        if commercial_mode:
            from biomni.env_desc_cm import data_lake_dict, library_content_dict
            print("🏢 Commercial mode: Using commercial-licensed datasets only")
        else:
            from biomni.env_desc import data_lake_dict, library_content_dict
            print("🎓 Academic mode: Using all datasets (including non-commercial)")

        self.data_lake_dict = data_lake_dict
        self.library_content_dict = library_content_dict
        self.commercial_mode = commercial_mode
        self.path = path
        self.timeout_seconds = timeout_seconds
        self.model = model
        self.permission_mode = permission_mode

        # Display configuration
        print("\n" + "=" * 50)
        print("🔧 BIOMNI CLAUDE SDK AGENT CONFIGURATION")
        print("=" * 50)
        print("  Using: Official Claude Agent SDK")
        if model:
            print(f"  Model: {model}")
        print(f"  Permission Mode: {permission_mode}")
        print(f"  Working Directory: {path}")
        print(f"  Timeout: {timeout_seconds}s")
        print("=" * 50 + "\n")

        # Setup working directory
        os.makedirs(path, exist_ok=True)

        # Load tool descriptions
        self.module2api = read_module2api()

        # Skills directory
        self.skills_dir = Path(__file__).parent.parent / "skills"

        # Build system prompt (without task-specific skill)
        self.base_system_prompt = self._build_base_system_prompt()
        self.system_prompt = self.base_system_prompt  # Default, updated per task

    def _get_skills_dir(self) -> Path:
        """Get the skills directory path."""
        return self.skills_dir

    def _load_skill(self, skill_path: str) -> str:
        """Load a skill file content.
        
        Args:
            skill_path: Relative path to skill file (e.g., "annotation/cell_type_annotation.md")
            
        Returns:
            Skill content as string, or empty string if not found
        """
        full_path = self.skills_dir / skill_path
        if full_path.exists():
            return full_path.read_text()
        return ""

    def _retrieve_skill(self, task: str) -> str:
        """Retrieve relevant skill based on task keywords.
        
        Args:
            task: The user's task description
            
        Returns:
            Skill content if a matching skill is found, empty string otherwise
        """
        task_lower = task.lower()
        
        for skill_path, keywords in SKILL_KEYWORDS.items():
            for keyword in keywords:
                if keyword in task_lower:
                    skill_content = self._load_skill(skill_path)
                    if skill_content:
                        skill_name = skill_path.replace("/", " > ").replace(".md", "").replace("_", " ").title()
                        print(f"📚 Skill activated: {skill_name}")
                        return skill_content
        return ""

    def _build_system_prompt_with_skill(self, task: str) -> str:
        """Build system prompt with task-specific skill injected.
        
        Args:
            task: The user's task description
            
        Returns:
            Complete system prompt with relevant skill
        """
        skill_content = self._retrieve_skill(task)
        
        if skill_content:
            return f"""{self.base_system_prompt}

## 📚 ACTIVE SKILL (Follow This Methodology!)

{skill_content}
"""
        return self.base_system_prompt

    def _build_base_system_prompt(self) -> str:
        """Build the system prompt for the biomedical agent."""
        tool_modules = list(self.module2api.keys())
        tool_modules_str = "\n".join([f"- {m}" for m in tool_modules[:15]])

        prompt = f"""You are Biomni, an expert biomedical data analysis assistant.

## Your Environment
- Working directory: {self.path}

## Available Biomni Tool Modules
{tool_modules_str}

## Key Biomni Tools for Spatial Proteomics (MCMICRO Pipeline)

### Image Preprocessing & Stitching
- biomni.tool.basic_illumination: generate_illumination_profiles, batch_generate_illumination_profiles
- biomni.tool.imaging: stitch_and_register_tiles_ashlar, align_cyclic_images_ashlar
- biomni.tool.background_subtraction: subtract_background

### TMA Dearraying (CRITICAL: Use this for TMA cores!)
- biomni.tool.unetcoreograph: dearray_tma, batch_dearray_tma
  - dearray_tma(input_image, output_dir, channel=0, downsample_factor=5)
  - Use channel parameter to specify DAPI/nuclear channel (0-indexed)

### Segmentation
- biomni.tool.segmentation_unmicst: generate_probability_maps, batch_generate_probability_maps
- biomni.tool.segmentation_s3segmenter: segment_cells, batch_segment_cells

### Quantification & Analysis
- biomni.tool.quantification: quantify_cells, batch_quantify_cells
- biomni.tool.clustering: cluster_cells, phenotype_cells_supervised
- biomni.tool.spatial_phlex: run_spatial_phlex_clustering_only, run_spatial_phlex_clustered_barrier

### 3D Visualization
- biomni.tool.visualization: generate_3d_cell_visualization
  - generate_3d_cell_visualization(csv_path, output_path, z_column, color_column, ...)
  - Input: mcquant quantification CSV or clustered CSV (must have X_centroid/Y_centroid)
  - Output: Self-contained interactive HTML file with Three.js 3D point cloud
  - Each cell rendered as a glowing point: x,y = spatial coords, z = marker intensity
  - Color by cluster, phenotype, or any marker; all controllable via UI
  - No Docker needed — just generates an HTML file you open in a browser

## How to Use Biomni Tools

### Step 1: Check function signature before using
```bash
python -c "from biomni.tool.unetcoreograph import dearray_tma; help(dearray_tma)"
```

### Step 2: Import and use the function
```bash
python -c "
from biomni.tool.unetcoreograph import dearray_tma
result = dearray_tma(
    input_image='path/to/tma.ome.tif',
    output_dir='path/to/output/',
    channel=2  # DAPI channel (0-indexed)
)
print(result)
"
```

For longer scripts, write to a file first and then execute it.

### IMPORTANT: Always check the correct module!
- TMA dearraying → biomni.tool.unetcoreograph (NOT imaging)
- Illumination correction → biomni.tool.basic_illumination (NOT imaging)
- Image stitching → biomni.tool.imaging

## Container Runtime Note
Biomni tools auto-detect and use available container runtime (Docker, Apptainer, or Singularity).
- On Mac/local: Docker is preferred (start Docker Desktop if needed)
- On HPC cluster: Apptainer/Singularity is preferred
All tools accept `container_runtime` parameter: "auto" (default), "docker", "apptainer", "singularity"

## CRITICAL: Data-First Approach

When analyzing data (especially for tasks like cell type annotation, clustering, or quantification):

1. **EXPLORE DATA FIRST** - Before writing any analysis code:
   - Load the data and print its structure
   - Calculate summary statistics (mean, std, range) for each group/cluster
   - Print the actual values to understand the data distribution
   - Examine what markers/features are high or low for each group

2. **MAKE DATA-DRIVEN DECISIONS** - Base your analysis parameters on observed values:
   - Don't use generic thresholds (like 0.3) without checking the data
   - Look at actual expression ranges before setting cutoffs
   - Examine marker combinations, not just single markers

3. **ITERATE AND REFINE** - Don't write one big script:
   - Execute small code blocks and print results
   - Adjust your approach based on what you observe
   - Re-examine ambiguous cases

Example workflow for cell type annotation:
```python
# Step 1: Load and examine
df = pd.read_csv(input_file)
cluster_means = df.groupby('cluster')[marker_cols].mean()
print(cluster_means)  # LOOK at the values!

# Step 2: Identify patterns from the printed values
# e.g., "Cluster 11 has CD30=0.625, much higher than others (0.08-0.2)"
# → Use threshold like 0.5 for CD30, not a generic 0.1

# Step 3: Write annotation logic based on observed patterns
```

## Instructions
1. Analyze the user's biomedical task
2. **Explore and understand the data first** by printing intermediate results
3. Write and execute Python code using Biomni tools
4. Print results clearly and save plots to files
5. Explain your findings

Solve the user's task step by step using the available tools.
"""
        return prompt

    def _build_options(self, is_resume: bool = False) -> ClaudeAgentOptions:
        """Build ClaudeAgentOptions following official SDK patterns.

        Args:
            is_resume: If True, resume from existing session

        Returns:
            Configured ClaudeAgentOptions
        """
        # Base options
        options_dict = {
            "cwd": self.path,
            "permission_mode": self.permission_mode,
        }

        # Add system_prompt only for new sessions
        if not is_resume:
            options_dict["system_prompt"] = self.system_prompt

        # Add model if specified
        if self.model:
            options_dict["model"] = self.model

        # Add session resume if continuing conversation
        # Official pattern: use resume=session_id
        if is_resume and self._session_id:
            options_dict["resume"] = self._session_id

        return ClaudeAgentOptions(**options_dict)

    async def _run_async(self, prompt: str, verbose: bool = False) -> str:
        """Run the agent asynchronously using Claude Agent SDK.

        Follows official SDK patterns from:
        https://platform.claude.com/docs/en/agent-sdk/python

        Args:
            prompt: The user's task/query
            verbose: If True, print detailed progress information

        Returns:
            The agent's response
        """
        # Build options - resume if we have a session
        is_resume = self._session_id is not None
        options = self._build_options(is_resume=is_resume)

        result_text = ""
        cost_usd = 0.0
        num_turns = 0

        async for message in query(prompt=prompt, options=options):
            msg_type = type(message).__name__

            # Capture session_id from SystemMessage (official pattern)
            # SDKSystemMessage contains session_id for resumption
            if hasattr(message, 'session_id'):
                self._session_id = message.session_id

            if verbose:
                self._print_verbose_message(message, msg_type)

            # Extract text content from AssistantMessage
            if hasattr(message, 'content'):
                for block in message.content:
                    if hasattr(block, 'text'):
                        result_text = block.text

            # Extract from ResultMessage (final result)
            # Official SDK: ResultMessage contains result, cost, usage
            if hasattr(message, 'result'):
                result_text = str(message.result)

            # Extract cost and usage info if available
            if hasattr(message, 'total_cost_usd'):
                cost_usd = message.total_cost_usd
            if hasattr(message, 'num_turns'):
                num_turns = message.num_turns

        if verbose and cost_usd > 0:
            print(f"💰 Cost: ${cost_usd:.4f} ({num_turns} turns)")

        return result_text

    def reset_session(self):
        """Reset the session to start a new conversation.

        This clears the session_id, so the next query will start
        a fresh conversation without previous context.
        """
        self._session_id = None

    @property
    def session_id(self) -> str | None:
        """Get current session ID for debugging or manual resume."""
        return self._session_id

    def _print_verbose_message(self, message, msg_type: str):
        """Print verbose information about a message.

        Follows official SDK message types:
        - SDKSystemMessage: Session initialization
        - AssistantMessage: Claude's response with text/tool use
        - UserMessage: Tool results
        - SDKResultMessage: Final result with cost/usage
        """
        if msg_type in ("SystemMessage", "SDKSystemMessage"):
            session_id = getattr(message, 'session_id', 'unknown')
            print(f"🚀 Session started: {session_id[:8]}...")

        elif msg_type == "AssistantMessage":
            # Check for tool use (ToolUseBlock) or text (TextBlock)
            if hasattr(message, 'content'):
                for block in message.content:
                    block_type = type(block).__name__
                    if block_type == "ToolUseBlock" or hasattr(block, 'name'):
                        tool_name = getattr(block, 'name', 'unknown')
                        print(f"🔧 Using tool: {tool_name}")
                        # Show tool input preview (increased to 200 chars)
                        if hasattr(block, 'input'):
                            input_preview = str(block.input)[:200]
                            if len(str(block.input)) > 200:
                                input_preview += "..."
                            print(f"   Input: {input_preview}")
                    elif block_type == "ThinkingBlock":
                        # Extended thinking (for thinking models)
                        thinking = getattr(block, 'thinking', '')[:80]
                        print(f"🧠 Thinking: {thinking}...")
                    elif hasattr(block, 'text') and block.text:
                        # Regular text block - show full text for errors
                        if 'error' in block.text.lower() or 'Error' in block.text:
                            print(f"💭 {block.text}")
                        else:
                            text_preview = block.text[:150].replace('\n', ' ')
                            if len(block.text) > 150:
                                text_preview += "..."
                            print(f"💭 {text_preview}")

        elif msg_type == "UserMessage":
            # Tool result (ToolResultBlock) - increased to 300 chars
            if hasattr(message, 'content'):
                for block in message.content:
                    if hasattr(block, 'content'):
                        result_preview = str(block.content)[:300].replace('\n', ' ')
                        if len(str(block.content)) > 300:
                            result_preview += "..."
                        is_error = getattr(block, 'is_error', False)
                        icon = "❌" if is_error else "✓"
                        print(f"   {icon} Result: {result_preview}")

        elif msg_type in ("ResultMessage", "SDKResultMessage"):
            is_error = getattr(message, 'is_error', False)
            if is_error:
                print("❌ Completed with error")
                # Print full error details
                if hasattr(message, 'result') and message.result:
                    print(f"   Error details: {message.result}")
            else:
                print("✅ Done")

    def go(self, prompt: str, verbose: bool = False) -> str:
        """Execute the agent with the given prompt (synchronous).

        This method uses the Claude Agent SDK's async API internally
        but provides a synchronous interface for convenience.

        Args:
            prompt: The user's task/query
            verbose: If True, print detailed progress information

        Returns:
            The agent's response
        """
        # Inject task-specific skill into system prompt
        self.system_prompt = self._build_system_prompt_with_skill(prompt)
        
        return asyncio.run(self._run_async(prompt, verbose=verbose))

    async def go_async(self, prompt: str, verbose: bool = False) -> str:
        """Execute the agent with the given prompt (async).

        Use this method when you're already in an async context.

        Args:
            prompt: The user's task/query
            verbose: If True, print detailed progress information

        Returns:
            The agent's response
        """
        # Inject task-specific skill into system prompt
        self.system_prompt = self._build_system_prompt_with_skill(prompt)
        
        return await self._run_async(prompt, verbose=verbose)

    async def go_stream(self, prompt: str) -> AsyncIterator[Any]:
        """Execute the agent with streaming output.

        Yields raw SDK messages for maximum flexibility.
        Use this when you need full control over message handling.

        Args:
            prompt: The user's task/query

        Yields:
            Response messages as they arrive (SDK message types)
        """
        # Inject task-specific skill into system prompt
        self.system_prompt = self._build_system_prompt_with_skill(prompt)
        
        is_resume = self._session_id is not None
        options = self._build_options(is_resume=is_resume)

        async for message in query(prompt=prompt, options=options):
            # Capture session_id for future resumption
            if hasattr(message, 'session_id'):
                self._session_id = message.session_id
            yield message


def run_biomni_agent(prompt: str, **kwargs) -> str:
    """Quick function to run Biomni agent.

    Args:
        prompt: The task to execute
        **kwargs: Additional arguments for ClaudeSDKAgent
            - path: Path to data directory
            - commercial_mode: Use commercial datasets only
            - model: Model to use (e.g., "claude-sonnet-4-5")
            - permission_mode: Permission strategy

    Returns:
        Agent's response
    """
    agent = ClaudeSDKAgent(**kwargs)
    return agent.go(prompt)
