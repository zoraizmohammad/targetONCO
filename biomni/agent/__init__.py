# Lazy imports - avoid triggering heavy dependencies at package load time

def __getattr__(name):
    if name == "A1":
        from biomni.agent.a1 import A1
        return A1
    if name == "ClaudeSDKAgent":
        from biomni.agent.claude_sdk_agent import ClaudeSDKAgent
        return ClaudeSDKAgent
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
