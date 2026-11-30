import asyncio
import pytest
from app.mcp.tool_registry import MCPToolRegistry
from app.mcp.client_manager import mcp_client_manager
from app.core.exceptions import MCPToolExecutionException, ActionAlreadyProcessedException
from app.integrations.instamart.client import InstamartMCPClient
from app.integrations.instamart.service import InstamartService
from app.database.session import init_db, AsyncSessionLocal
from app.database.repositories import UserRepository


def test_mcp_tool_allowlist_and_validation():
    # 1. Allowed vs disallowed tools
    assert MCPToolRegistry.is_tool_allowed("search_products") is True
    assert MCPToolRegistry.is_tool_allowed("create_checkout_draft") is True
    assert MCPToolRegistry.is_tool_allowed("unauthorized_shell_command") is False
    assert MCPToolRegistry.is_tool_allowed("delete_all_data") is False

    # 2. Argument validation
    MCPToolRegistry.validate_tool_arguments("search_products", {"query": "doodh"})
    
    with pytest.raises(MCPToolExecutionException):
        MCPToolRegistry.validate_tool_arguments("unauthorized_tool", {})

    with pytest.raises(ValueError):
        MCPToolRegistry.validate_tool_arguments("search_products", {})

    with pytest.raises(ValueError):
        MCPToolRegistry.validate_tool_arguments("add_item_to_cart", {"product_id": "p1", "quantity": -5})


def test_mcp_client_manager_discovery_and_execution():
    async def _run():
        tools = await mcp_client_manager.discover_tools()
        assert "search_products" in tools
        assert "create_checkout_draft" in tools

        res = await mcp_client_manager.execute_tool(
            tool_name="search_products",
            arguments={"query": "milk"},
        )
        assert res["success"] is True

    asyncio.run(_run())


def test_instamart_client_catalog_and_availability():
    async def _run():
        client = InstamartMCPClient()
        products = await client.search_products("milk")
        assert len(products) > 0
        assert "Milk" in products[0].name
        assert products[0].price == 36.0

        is_avail = await client.check_availability("im_milk_1l")
        assert is_avail is True

    asyncio.run(_run())


def test_instamart_service_draft_and_confirmation():
    async def _run():
        await init_db()
        async with AsyncSessionLocal() as session:
            user = await UserRepository.get_or_create_default_user(session)

            # 1. Prepare draft
            items = [{"product_id": "im_milk_1l", "name": "Amul Taaza Toned Fresh Milk (1L)", "quantity": 1, "price": 36.0}]
            draft_res = await InstamartService.prepare_order_draft(
                session,
                user_id=user.id,
                conversation_id=None,
                items=items,
                delivery_address="Home (B-42 Green Park)",
            )
            assert draft_res["action_id"] is not None
            assert draft_res["total_amount"] == 61.0  # 36 + 25 delivery

            # 2. Confirm order
            confirm_res = await InstamartService.confirm_order(
                session,
                user_id=user.id,
                action_id=draft_res["action_id"],
            )
            assert confirm_res["status"] == "confirmed"
            assert "ord_swiggy_" in confirm_res["order_id"]

            # 3. Duplicate confirmation attempt must be rejected (idempotency / status safety)
            with pytest.raises(ActionAlreadyProcessedException):
                await InstamartService.confirm_order(
                    session,
                    user_id=user.id,
                    action_id=draft_res["action_id"],
                )

    asyncio.run(_run())
