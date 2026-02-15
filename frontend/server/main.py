"""
targetONCO WebSocket server.

Bridges the React frontend to the Biomni ClaudeSDKAgent via a single
multiplexed WebSocket. Each SDK message is classified and forwarded
as a typed JSON event so the frontend can route it to the correct panel
(chat, terminal, or insights dashboard).
"""

import asyncio
import json
import os
import re
import sys
import traceback

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

# ---------------------------------------------------------------------------
# Ensure the backend package is importable
# ---------------------------------------------------------------------------
BACKEND_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "backend")
sys.path.insert(0, os.path.abspath(BACKEND_DIR))

from biomni.agent import ClaudeSDKAgent  # noqa: E402

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
app = FastAPI(title="targetONCO API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Serve pipeline output images from report_demo/outputs/ directory
# ---------------------------------------------------------------------------
DEMO_OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "report_demo", "outputs")
if os.path.isdir(DEMO_OUTPUT_DIR):
    app.mount("/api/data", StaticFiles(directory=os.path.abspath(DEMO_OUTPUT_DIR)), name="data")

# Also serve the structured demo data directory
DEMO_DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "report_demo", "data")
if os.path.isdir(DEMO_DATA_DIR):
    app.mount("/api/demo-data", StaticFiles(directory=os.path.abspath(DEMO_DATA_DIR)), name="demo-data")

# ---------------------------------------------------------------------------
# Singleton agent (one per server process)
# ---------------------------------------------------------------------------
_agent: ClaudeSDKAgent | None = None


def get_agent() -> ClaudeSDKAgent:
    global _agent
    if _agent is None:
        _agent = ClaudeSDKAgent(
            permission_mode="bypassPermissions",
            commercial_mode=True,
        )
    return _agent


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_BASE64_IMG_RE = re.compile(r"data:image/[^;]+;base64,[A-Za-z0-9+/=]+")


def _extract_images(text: str) -> list[str]:
    """Pull base64-encoded images out of a text blob."""
    return _BASE64_IMG_RE.findall(text)


async def _send(ws: WebSocket, event: dict):
    """Send a JSON event to the client, silently dropping if closed."""
    try:
        await ws.send_json(event)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Classify and forward a single SDK message
# ---------------------------------------------------------------------------

async def _handle_sdk_message(ws: WebSocket, message) -> None:
    """Inspect an SDK message and emit the right typed events."""
    msg_type = type(message).__name__

    # --- System / session init ---
    if msg_type in ("SystemMessage", "SDKSystemMessage"):
        await _send(ws, {"type": "status", "status": "thinking"})
        return

    # --- Assistant turn (text + tool use) ---
    if msg_type == "AssistantMessage" and hasattr(message, "content"):
        for block in message.content:
            block_type = type(block).__name__

            # Regular text
            if hasattr(block, "text") and block.text:
                text = block.text

                # Check for embedded base64 images -> artifact
                images = _extract_images(text)
                for img in images:
                    await _send(ws, {
                        "type": "artifact",
                        "artifact_type": "image",
                        "data": img,
                        "label": "Generated plot",
                    })

                # Send the text itself to the chat panel
                await _send(ws, {
                    "type": "assistant_text",
                    "content": text,
                })

            # Tool use (code execution, CLI, etc.)
            elif block_type == "ToolUseBlock" or hasattr(block, "name"):
                tool_name = getattr(block, "name", "unknown")
                tool_input = str(getattr(block, "input", ""))
                await _send(ws, {"type": "status", "status": "executing"})
                await _send(ws, {
                    "type": "tool_exec",
                    "tool": tool_name,
                    "input": tool_input,
                })

            # Thinking block (extended thinking models)
            elif block_type == "ThinkingBlock":
                await _send(ws, {"type": "status", "status": "thinking"})
        return

    # --- Tool result (UserMessage carrying ToolResultBlock) ---
    if msg_type == "UserMessage" and hasattr(message, "content"):
        for block in message.content:
            if hasattr(block, "content"):
                output = str(block.content)
                is_error = getattr(block, "is_error", False)

                # Check for embedded images in tool output
                images = _extract_images(output)
                for img in images:
                    await _send(ws, {
                        "type": "artifact",
                        "artifact_type": "image",
                        "data": img,
                        "label": "Plot output",
                    })

                await _send(ws, {
                    "type": "tool_result",
                    "output": output[:50_000],  # cap very long outputs
                    "is_error": is_error,
                })
        return

    # --- Final result ---
    if msg_type in ("ResultMessage", "SDKResultMessage"):
        is_error = getattr(message, "is_error", False)
        result_text = str(getattr(message, "result", ""))

        if result_text:
            images = _extract_images(result_text)
            for img in images:
                await _send(ws, {
                    "type": "artifact",
                    "artifact_type": "image",
                    "data": img,
                    "label": "Result plot",
                })

            await _send(ws, {
                "type": "assistant_text",
                "content": result_text,
            })

        await _send(ws, {
            "type": "status",
            "status": "error" if is_error else "done",
        })
        return


# ---------------------------------------------------------------------------
# WebSocket endpoint
# ---------------------------------------------------------------------------

@app.websocket("/api/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    agent = get_agent()

    try:
        while True:
            raw = await ws.receive_text()
            data = json.loads(raw)
            msg_type = data.get("type")

            if msg_type == "reset":
                agent.reset_session()
                await _send(ws, {"type": "status", "status": "done", "detail": "Session reset"})
                continue

            if msg_type == "chat":
                prompt = data.get("content", "")
                if not prompt.strip():
                    continue

                await _send(ws, {"type": "status", "status": "thinking"})

                try:
                    async for sdk_msg in agent.go_stream(prompt):
                        await _handle_sdk_message(ws, sdk_msg)
                except Exception as exc:
                    tb = traceback.format_exc()
                    await _send(ws, {
                        "type": "status",
                        "status": "error",
                        "detail": str(exc),
                    })
                    await _send(ws, {
                        "type": "tool_result",
                        "output": f"Agent error:\n{tb}",
                        "is_error": True,
                    })

    except WebSocketDisconnect:
        pass
    except Exception:
        traceback.print_exc()


# ---------------------------------------------------------------------------
# REST helpers
# ---------------------------------------------------------------------------

@app.post("/api/reset")
async def reset_session():
    get_agent().reset_session()
    return JSONResponse({"ok": True})


@app.get("/api/health")
async def health():
    return JSONResponse({"status": "ok"})


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
