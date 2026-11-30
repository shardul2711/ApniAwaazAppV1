import asyncio
import pytest
from app.integrations.uber.adapter import UberAPIAdapter
from app.integrations.uber.service import UberService
from app.database.session import init_db, AsyncSessionLocal
from app.database.repositories import UserRepository


def test_uber_adapter_estimates():
    async def _run():
        adapter = UberAPIAdapter()
        res = await adapter.get_ride_estimates(
            pickup_address="Home (B-42 Green Park)",
            destination_address="Max Super Speciality Hospital",
        )
        assert res.pickup_address == "Home (B-42 Green Park)"
        assert res.destination_address == "Max Super Speciality Hospital"
        assert len(res.estimates) >= 3

        product_names = [p.display_name for p in res.estimates]
        assert "Uber Auto" in product_names
        assert "Uber Go" in product_names

        auto = next(p for p in res.estimates if p.display_name == "Uber Auto")
        assert auto.fare_min == 85.0
        assert auto.fare_max == 95.0
        assert auto.eta_minutes == 4

    asyncio.run(_run())


def test_uber_booking_handoff_and_limitations():
    adapter = UberAPIAdapter()
    handoff = adapter.generate_booking_handoff(
        pickup_address="Home (B-42 Green Park)",
        destination_address="Max Super Speciality Hospital",
    )
    assert "https://m.uber.com/ul/" in handoff.deep_link_url
    assert "Max%20Super%20Speciality%20Hospital" in handoff.deep_link_url
    assert handoff.status == "handoff_ready"
    # Verify limitation is explicitly stated without fabricating live driver
    assert "Uber live dispatch requires production" in handoff.limitation_note


def test_uber_service_action_preparation():
    async def _run():
        await init_db()
        async with AsyncSessionLocal() as session:
            user = await UserRepository.get_or_create_default_user(session)
            action_res = await UberService.prepare_ride_booking_action(
                session,
                user_id=user.id,
                conversation_id=None,
                pickup_address="Home (B-42 Green Park)",
                destination_address="Max Super Speciality Hospital",
            )
            assert action_res["action_id"] is not None
            assert action_res["fare_estimate"] == "₹85 - ₹95"
            assert "https://m.uber.com/ul/" in action_res["deep_link_url"]

    asyncio.run(_run())
