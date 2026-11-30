from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from app.integrations.uber.adapter import UberAPIAdapter
from app.integrations.uber.schemas import UberRideEstimateResponse, UberBookingHandoff
from app.database.repositories import PendingActionRepository, ActivityRepository


class UberService:
    @staticmethod
    async def get_estimates(
        pickup_address: str, destination_address: str
    ) -> UberRideEstimateResponse:
        adapter = UberAPIAdapter()
        return await adapter.get_ride_estimates(pickup_address, destination_address)

    @staticmethod
    async def prepare_ride_booking_action(
        db: AsyncSession,
        user_id: str,
        conversation_id: Optional[str],
        pickup_address: str,
        destination_address: str,
    ) -> Dict[str, Any]:
        """Prepares ride booking action with estimates and deep link handoff."""
        adapter = UberAPIAdapter()
        estimates_res = await adapter.get_ride_estimates(pickup_address, destination_address)
        auto_estimate = estimates_res.estimates[0]  # Uber Auto default

        handoff = adapter.generate_booking_handoff(
            pickup_address, destination_address, selected_product=auto_estimate
        )

        summary = f"Uber Auto to {destination_address} ({auto_estimate.formatted_fare})"
        action = await PendingActionRepository.create_action(
            db,
            user_id=user_id,
            conversation_id=conversation_id,
            action_type="book_ride",
            summary=summary,
            spoken_summary=f"मैंने {destination_address} के लिए ऑटो का विवरण तैयार कर दिया है। किराया {auto_estimate.formatted_fare} है। क्या मैं बुक कर दूँ?",
            payload={
                "pickup": pickup_address,
                "destination": destination_address,
                "vehicle_type": auto_estimate.display_name,
                "fare_estimate": auto_estimate.formatted_fare,
                "deep_link_url": handoff.deep_link_url,
                "provider": "uber",
                "is_live_dispatch_supported": handoff.is_live_dispatch_supported,
            },
            expires_minutes=15,
        )

        return {
            "action_id": action.id,
            "summary": summary,
            "fare_estimate": auto_estimate.formatted_fare,
            "eta_minutes": auto_estimate.eta_minutes,
            "deep_link_url": handoff.deep_link_url,
        }
