import asyncio
from typing import Dict, Any, Optional
from app.core.exceptions import MCPToolExecutionException
from app.mcp.tool_registry import MCPToolRegistry
from app.core.logging import logger


class MCPToolExecutor:
    """Safely executes an authorized MCP tool with timeout and validation."""

    @staticmethod
    async def execute_tool(
        client_session: Any,
        tool_name: str,
        arguments: Dict[str, Any],
        timeout_seconds: float = 10.0,
    ) -> Dict[str, Any]:
        # 1. Validate against allowlist and argument schema
        MCPToolRegistry.validate_tool_arguments(tool_name, arguments)

        # 2. Invoke with timeout
        try:
            logger.info(f"Invoking MCP tool '{tool_name}' with args {arguments}")
            if hasattr(client_session, "call_tool"):
                result = await asyncio.wait_for(
                    client_session.call_tool(tool_name, arguments),
                    timeout=timeout_seconds,
                )
                return {"success": True, "result": result}
            else:
                # Simulated response if session is mock/adapter
                return {"success": True, "result": {"status": "executed", "tool": tool_name, "args": arguments}}
        except asyncio.TimeoutError:
            raise MCPToolExecutionException(
                tool_name=tool_name, reason=f"Operation timed out after {timeout_seconds} seconds."
            )
        except Exception as e:
            logger.error(f"Error executing MCP tool '{tool_name}': {e}")
            raise MCPToolExecutionException(tool_name=tool_name, reason=str(e))
