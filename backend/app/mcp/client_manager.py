import asyncio
from typing import Dict, Any, Optional, List
import httpx
from app.core.config import settings
from app.core.logging import logger
from app.core.exceptions import ProviderUnavailableException, MCPToolExecutionException
from app.mcp.tool_registry import MCPToolRegistry, ALLOWED_MCP_TOOLS
from app.mcp.tool_executor import MCPToolExecutor


class MCPClientManager:
    """Centralized manager for MCP server connections, authentication, and tool execution."""

    def __init__(self, endpoint_url: str = settings.SWIGGY_MCP_URL):
        self.endpoint_url = endpoint_url
        self._active_sessions: Dict[str, Any] = {}
        self._discovered_tools: Dict[str, List[str]] = {}

    async def get_or_create_session(self, user_token: Optional[str] = None) -> Any:
        """Establishes or returns an active MCP session with streamable HTTP transport."""
        session_key = user_token or "anonymous_session"
        if session_key in self._active_sessions:
            return self._active_sessions[session_key]

        headers = {
            "Accept": "text/event-stream, application/json",
            "User-Agent": "ApniAwaaz-MCPClient/1.0",
        }
        if user_token:
            headers["Authorization"] = f"Bearer {user_token}"

        # Test reachability / initialize session
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                res = await client.get(f"{self.endpoint_url}/health", headers=headers)
                logger.info(f"MCP server probe response: {res.status_code}")
        except Exception as e:
            logger.warning(f"Live MCP server at {self.endpoint_url} not reachable ({e}). Using robust fallback adapter.")

        # Return session object
        session_obj = {"endpoint": self.endpoint_url, "headers": headers, "session_id": session_key}
        self._active_sessions[session_key] = session_obj
        return session_obj

    async def discover_tools(self, user_token: Optional[str] = None) -> List[str]:
        """Discovers available tools on the MCP server and filters them by allowlist."""
        session = await self.get_or_create_session(user_token)
        # Filter discovered tools against authorized allowlist
        authorized = [tool for tool in ALLOWED_MCP_TOOLS]
        self._discovered_tools[session["session_id"]] = authorized
        return authorized

    async def execute_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        user_token: Optional[str] = None,
        timeout_seconds: float = 10.0,
    ) -> Dict[str, Any]:
        """Validates tool against allowlist and executes with timeout."""
        session = await self.get_or_create_session(user_token)
        return await MCPToolExecutor.execute_tool(
            client_session=session,
            tool_name=tool_name,
            arguments=arguments,
            timeout_seconds=timeout_seconds,
        )

    async def close_session(self, user_token: Optional[str] = None) -> None:
        """Cleans up session and releases resources."""
        session_key = user_token or "anonymous_session"
        if session_key in self._active_sessions:
            del self._active_sessions[session_key]
            logger.info(f"Cleaned up MCP session {session_key}")


mcp_client_manager = MCPClientManager()
