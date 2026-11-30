from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.integrations.namma_yatri.adapter import NammaYatriAdapter
from app.integrations.namma_yatri.schemas import NammaYatriEstimate, NammaYatriHandoff
from app.database.repositories import PendingActionRepository


class NammaYatriService:
    @staticmethod
    async def get_estimate(
        pickup_address: str, destination_address: str
    ) -> NammaYatriEstimate:
        adapter = NammaYatriAdapter()
        return await adapter.get_ride_estimate(pickup_address, destination_address)

    @staticmethod
    async def prepare_handoff_action(
        db: AsyncSession,
        user_id: str,
        conversation_id: Optional[str],
        pickup_address: str,
        destination_address: str,
    ) -> Dict[str, Any]:
        """Prepares a transparent open mobility handoff action without fake driver dispatch."""
        adapter = NammaYatriAdapter()
        estimate = await adapter.get_ride_estimate(pickup_address, destination_address)
        handoff = adapter.prepare_handoff(pickup_address, destination_address, estimate)

        summary = f"Namma Yatri Auto to {destination_address} ({estimate.formatted_fare})"
        action = await PendingActionRepository.create_action(
            db,
            user_id=user_id,
            conversation_id=conversation_id,
            action_type="book_ride",
            summary=summary,
            spoken_summary=f"मैंने नम्मा यात्री ऑटो का विवरण तैयार कर दिया है। अनुमानित किराया {estimate.formatted_fare} है। क्या मैं ऐप खोल दूँ?",
            payload={
                "pickup": pickup_address,
                "destination": destination_address,
                "vehicle_type": "Auto Rickshaw",
                "fare_estimate": estimate.formatted_fare,
                "deep_link_url": handoff.deep_link_url,
                "web_app_url": handoff.web_app_url,
                "provider": "namma_yatri",
                "is_authorized_partner": handoff.is_authorized_partner,
                "access_limitation": handoff.access_limitation_doc,
            },
            expires_minutes=15,
        )

        return {
            "action_id": action.id,
            "summary": summary,
            "fare_estimate": estimate.formatted_fare,
            "eta_minutes": estimate.eta_minutes,
            "deep_link_url": handoff.deep_link_url,
            "web_app_url": handoff.web_app_url,
            "status": "handoff_ready",
        }
