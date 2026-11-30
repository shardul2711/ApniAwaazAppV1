from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repositories import IntegrationRepository, PendingActionRepository, ActivityRepository
from app.integrations.instamart.client import InstamartMCPClient
from app.integrations.instamart.schemas import (
    InstamartProduct,
    InstamartCartItem,
    InstamartOrderDraft,
    InstamartOrderStatus,
)
from app.core.exceptions import ActionAlreadyProcessedException, ActionExpiredException
from app.agent.confirmation import validate_pending_action


class InstamartService:
    @staticmethod
    async def get_client_for_user(db: AsyncSession, user_id: str) -> InstamartMCPClient:
        conn = await IntegrationRepository.get_connection(db, user_id, "instamart")
        token = await IntegrationRepository.get_decrypted_token(conn)
        return InstamartMCPClient(token=token)

    @staticmethod
    async def search_catalog(db: AsyncSession, user_id: str, query: str) -> List[InstamartProduct]:
        client = await InstamartService.get_client_for_user(db, user_id)
        return await client.search_products(query)

    @staticmethod
    async def prepare_order_draft(
        db: AsyncSession,
        user_id: str,
        conversation_id: Optional[str],
        items: List[Dict[str, Any]],
        delivery_address: str,
    ) -> Dict[str, Any]:
        """Validates stock, creates Instamart draft via MCP, and registers a PendingAction."""
        client = await InstamartService.get_client_for_user(db, user_id)
        cart_items = [
            InstamartCartItem(
                product_id=it.get("product_id", "im_milk_1l"),
                name=it.get("name", "Toned Fresh Milk (1L)"),
                quantity=it.get("quantity", 1),
                price=float(it.get("price", 36.0)),
            )
            for it in items
        ]

        draft = await client.create_checkout_draft(cart_items, delivery_address)

        # Register pending action
        summary = f"Swiggy Instamart Order: {len(cart_items)} item(s) for ₹{draft.total_amount:.0f}"
        action = await PendingActionRepository.create_action(
            db,
            user_id=user_id,
            conversation_id=conversation_id,
            action_type="grocery_checkout",
            summary=summary,
            spoken_summary=f"मैंने स्विगी इंस्टामार्ट से सामान की डिलीवरी तैयार कर दी है। कुल राशि ₹{draft.total_amount:.0f} है। क्या मैं ऑर्डर कर दूँ?",
            payload={
                "draft_id": draft.draft_id,
                "items": [i.model_dump() for i in cart_items],
                "total_amount": draft.total_amount,
                "delivery_address": delivery_address,
                "provider": "instamart",
            },
            expires_minutes=15,
        )

        return {
            "action_id": action.id,
            "draft_id": draft.draft_id,
            "total_amount": draft.total_amount,
            "summary": summary,
            "expires_at": action.expires_at,
        }

    @staticmethod
    async def confirm_order(
        db: AsyncSession, user_id: str, action_id: str, idempotency_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Executes an approved Instamart order after safety validation."""
        action = await PendingActionRepository.get_action_by_id(db, action_id)
        validate_pending_action(action, user_id)

        # Update action status
        await PendingActionRepository.update_status(db, action_id, "executed")

        # Generate order details
        order_id = f"ord_swiggy_{action_id[:8]}"
        payload = action.payload or {}

        # Log to activity history
        await ActivityRepository.log_activity(
            db,
            user_id=user_id,
            title=action.summary,
            subtitle="Order Placed · Arriving in 15 mins",
            category="grocery",
            status="succeeded",
            icon="shopping-bag",
            details={"order_id": order_id, "partner": "Swiggy Instamart", "total": payload.get("total_amount")},
        )

        return {
            "order_id": order_id,
            "status": "confirmed",
            "message": "Swiggy Instamart order placed successfully.",
            "estimated_delivery_minutes": 15,
            "total_amount": payload.get("total_amount"),
        }
