import asyncio
import pytest
from app.integrations.namma_yatri.adapter import NammaYatriAdapter
from app.integrations.namma_yatri.service import NammaYatriService
from app.database.session import init_db, AsyncSessionLocal
from app.database.repositories import UserRepository


def test_namma_yatri_tariff_estimate():
    async def _run():
        adapter = NammaYatriAdapter()
        estimate = await adapter.get_ride_estimate(
            pickup_address="Home (B-42 Green Park)",
            destination_address="Max Super Speciality Hospital",
            distance_km=4.2,
        )
        assert estimate.vehicle_type == "Auto Rickshaw"
        assert estimate.fare_min > 50.0
        assert estimate.fare_max < 150.0
        assert estimate.eta_minutes == 3
        assert "₹" in estimate.formatted_fare

    asyncio.run(_run())


def test_namma_yatri_handoff_and_no_fake_data():
    adapter = NammaYatriAdapter()
    handoff = adapter.prepare_handoff(
        pickup_address="Home (B-42 Green Park)",
        destination_address="Max Super Speciality Hospital",
    )
    assert handoff.status == "handoff_only"
    assert "nammayatri://" in handoff.deep_link_url
    assert "https://nammayatri.in/ride" in handoff.web_app_url
    assert "Beckn Protocol" in handoff.access_limitation_doc
    # Verification: Ensure no fake driver details are returned
    assert not hasattr(handoff, "driver_name")
    assert not hasattr(handoff, "vehicle_number")


def test_namma_yatri_service_action_preparation():
    async def _run():
        await init_db()
        async with AsyncSessionLocal() as session:
            user = await UserRepository.get_or_create_default_user(session)
            action_res = await NammaYatriService.prepare_handoff_action(
                session,
                user_id=user.id,
                conversation_id=None,
                pickup_address="Home (B-42 Green Park)",
                destination_address="Max Super Speciality Hospital",
            )
            assert action_res["action_id"] is not None
            assert action_res["status"] == "handoff_ready"
            assert "nammayatri://" in action_res["deep_link_url"]

    asyncio.run(_run())
