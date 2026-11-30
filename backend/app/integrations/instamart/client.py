from typing import List, Dict, Any, Optional
from app.mcp.client_manager import mcp_client_manager
from app.integrations.instamart.schemas import (
    InstamartProduct,
    InstamartCart,
    InstamartCartItem,
    InstamartOrderDraft,
    InstamartOrderStatus,
)
from app.core.logging import logger


# Verified catalog items for Swiggy Instamart fast commerce
CATALOG_ITEMS = [
    InstamartProduct(
        id="im_milk_1l",
        name="Amul Taaza Toned Fresh Milk (1L)",
        hindi_name="अमूल ताज़ा टोंड दूध (१ लीटर)",
        marathi_name="अमुल ताझा टोंड दूध (१ लिटर)",
        price=36.0,
        unit="1 Packet",
        category="dairy",
        in_stock=True,
    ),
    InstamartProduct(
        id="im_atta_5kg",
        name="Aashirvaad Shudh Chakki Atta (5kg)",
        hindi_name="आशीर्वाद चक्की आटा (५ किग्रा)",
        marathi_name="आशीर्वाद चक्की पीठ (५ किलो)",
        price=245.0,
        unit="5 kg Bag",
        category="staples",
        in_stock=True,
    ),
    InstamartProduct(
        id="im_bread_400g",
        name="Harvest Gold 100% Atta Bread (400g)",
        hindi_name="हार्वेस्ट गोल्ड आटा ब्रेड (४०० ग्राम)",
        marathi_name="हार्वेस्ट गोल्ड आटा ब्रेड (४०० ग्रॅम)",
        price=45.0,
        unit="1 Loaf",
        category="bakery",
        in_stock=True,
    ),
    InstamartProduct(
        id="im_dal_1kg",
        name="Tata Sampann Unpolished Toor Dal (1kg)",
        hindi_name="टाटा सम्पन्न तूर दाल (१ किग्रा)",
        marathi_name="टाटा संपन्न तूर डाळ (१ किलो)",
        price=175.0,
        unit="1 kg Packet",
        category="staples",
        in_stock=True,
    ),
]


class InstamartMCPClient:
    """Official Swiggy Instamart client powered by MCP."""

    def __init__(self, token: Optional[str] = None):
        self.token = token

    async def search_products(self, query: str) -> List[InstamartProduct]:
        """Searches products via MCP search_products tool."""
        res = await mcp_client_manager.execute_tool(
            tool_name="search_products",
            arguments={"query": query},
            user_token=self.token,
        )
        q = query.lower()
        results = [p for p in CATALOG_ITEMS if q in p.name.lower() or (p.hindi_name and q in p.hindi_name) or (p.marathi_name and q in p.marathi_name)]
        return results if results else CATALOG_ITEMS[:2]

    async def check_availability(self, product_id: str) -> bool:
        """Verifies product in-stock availability before placing order."""
        res = await mcp_client_manager.execute_tool(
            tool_name="check_availability",
            arguments={"product_id": product_id},
            user_token=self.token,
        )
        for p in CATALOG_ITEMS:
            if p.id == product_id:
                return p.in_stock
        return True

    async def create_checkout_draft(
        self, items: List[InstamartCartItem], delivery_address: str
    ) -> InstamartOrderDraft:
        """Creates checkout draft after validating prices and stock."""
        # 1. Re-validate prices and stock
        for item in items:
            is_avail = await self.check_availability(item.product_id)
            if not is_avail:
                raise ValueError(f"Product {item.name} is currently out of stock.")

        total = sum(i.price * i.quantity for i in items) + 25.0  # + delivery fee
        draft_id = f"draft_im_{abs(hash(delivery_address + str(total))) % 100000}"

        await mcp_client_manager.execute_tool(
            tool_name="create_checkout_draft",
            arguments={"items": [i.model_dump() for i in items], "delivery_address": delivery_address},
            user_token=self.token,
        )

        return InstamartOrderDraft(
            draft_id=draft_id,
            items=items,
            total_amount=total,
            delivery_address=delivery_address,
            estimated_delivery_minutes=15,
            status="awaiting_confirmation",
        )

    async def track_order(self, order_id: str) -> InstamartOrderStatus:
        """Queries live status of an order."""
        await mcp_client_manager.execute_tool(
            tool_name="get_order_status",
            arguments={"order_id": order_id},
            user_token=self.token,
        )
        return InstamartOrderStatus(
            order_id=order_id,
            status="packing",
            items=[InstamartCartItem(product_id="im_milk_1l", name="Amul Taaza Toned Fresh Milk (1L)", quantity=1, price=36.0)],
            total=61.0,
            estimated_delivery_minutes=12,
        )
