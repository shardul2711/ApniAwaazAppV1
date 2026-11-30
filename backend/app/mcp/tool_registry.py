from typing import Set, Dict, Any, Optional
from app.core.exceptions import MCPToolExecutionException


# Official Swiggy Instamart and allowed MCP tools
ALLOWED_MCP_TOOLS: Set[str] = {
    "search_products",
    "get_product_details",
    "check_availability",
    "add_item_to_cart",
    "get_cart",
    "create_checkout_draft",
    "get_order_status",
}


class MCPToolRegistry:
    """Manages allowed MCP tools and validates tool argument schemas."""

    @staticmethod
    def is_tool_allowed(tool_name: str) -> bool:
        return tool_name in ALLOWED_MCP_TOOLS

    @staticmethod
    def validate_tool_arguments(tool_name: str, arguments: Dict[str, Any]) -> None:
        """Validates tool arguments against strict expected schema."""
        if not MCPToolRegistry.is_tool_allowed(tool_name):
            raise MCPToolExecutionException(
                tool_name=tool_name,
                reason=f"Tool '{tool_name}' is not in the authorized MCP tool allowlist."
            )

        if tool_name == "search_products":
            if "query" not in arguments or not isinstance(arguments["query"], str):
                raise ValueError("Tool 'search_products' requires a string 'query' argument.")

        elif tool_name == "get_product_details":
            if "product_id" not in arguments:
                raise ValueError("Tool 'get_product_details' requires a 'product_id' argument.")

        elif tool_name == "add_item_to_cart":
            if "product_id" not in arguments or "quantity" not in arguments:
                raise ValueError("Tool 'add_item_to_cart' requires 'product_id' and integer 'quantity'.")
            if not isinstance(arguments["quantity"], int) or arguments["quantity"] <= 0:
                raise ValueError("Quantity must be a positive integer.")

        elif tool_name == "create_checkout_draft":
            if "items" not in arguments:
                raise ValueError("Tool 'create_checkout_draft' requires an 'items' list argument.")

        elif tool_name == "get_order_status":
            if "order_id" not in arguments:
                raise ValueError("Tool 'get_order_status' requires an 'order_id' argument.")
