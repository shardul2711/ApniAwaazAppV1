from fastapi import HTTPException, status

class ApniAwaazException(Exception):
    """Base application exception."""
    def __init__(self, message: str, code: str = "INTERNAL_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)

class ActionExpiredException(ApniAwaazException):
    def __init__(self, action_id: str):
        super().__init__(f"Action {action_id} has expired.", code="ACTION_EXPIRED")

class ActionAlreadyProcessedException(ApniAwaazException):
    def __init__(self, action_id: str):
        super().__init__(f"Action {action_id} has already been processed.", code="ACTION_ALREADY_PROCESSED")

class ProviderUnavailableException(ApniAwaazException):
    def __init__(self, provider: str, reason: str = ""):
        super().__init__(f"Provider {provider} is currently unavailable. {reason}".strip(), code="PROVIDER_UNAVAILABLE")

class MCPToolExecutionException(ApniAwaazException):
    def __init__(self, tool_name: str, reason: str):
        super().__init__(f"MCP tool '{tool_name}' execution failed: {reason}", code="MCP_TOOL_ERROR")
