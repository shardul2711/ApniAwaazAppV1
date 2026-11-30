import asyncio
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.database.session import init_db, AsyncSessionLocal
from app.database.repositories import UserRepository, PendingActionRepository
from app.services.action_service import ActionService


def test_dialer_action_confirmation_and_rejection():
    async def _run():
        await init_db()
        async with AsyncSessionLocal() as session:
            user = await UserRepository.get_or_create_default_user(session)

            # 1. Create open_dialer action
            action = await PendingActionRepository.create_action(
                session,
                user_id=user.id,
                conversation_id=None,
                action_type="open_dialer",
                summary="Call Ananya Sharma (+91 98712 34560)",
                spoken_summary="मैं बेटी अनन्या को फोन मिला रही हूँ।",
                payload={"phone_number": "+91 98712 34560", "contact_name": "Ananya Sharma"},
            )

            # 2. Confirm action
            res = await ActionService.confirm_action(
                session,
                user_id=user.id,
                action_id=action.id,
                confirmed=True,
            )
            assert res["status"] == "succeeded"
            assert res["result"]["device_action"] == "ACTION_DIAL"
            assert res["result"]["phone_number"] == "+91 98712 34560"
            assert res["result"]["uri"] == "tel:+919871234560"

            # 3. Create another action and test cancellation
            action_cancel = await PendingActionRepository.create_action(
                session,
                user_id=user.id,
                conversation_id=None,
                action_type="open_dialer",
                summary="Call Dr. Mehta",
                spoken_summary="डॉक्टर को फोन मिलाना है।",
                payload={"phone_number": "+91 98110 12345", "contact_name": "Dr. Mehta"},
            )
            res_cancel = await ActionService.confirm_action(
                session,
                user_id=user.id,
                action_id=action_cancel.id,
                confirmed=False,
            )
            assert res_cancel["status"] == "cancelled"

    asyncio.run(_run())


def test_actions_api_and_device_result():
    async def _run():
        await init_db()
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # 1. Ask chat to call daughter -> generates pending open_dialer action
            chat_res = await client.post(
                "/api/v1/chat/message",
                json={"message": "बेटी अनन्या को फोन लगाओ", "language": "hi"},
            )
            assert chat_res.status_code == 200
            chat_data = chat_res.json()["data"]
            assert chat_data["action"] is not None
            action_id = chat_data["action"]["action_id"]

            # 2. Check pending actions endpoint
            pending_res = await client.get("/api/v1/actions/pending")
            assert pending_res.status_code == 200
            pending_list = pending_res.json()["data"]
            assert any(a["action_id"] == action_id for a in pending_list)

            # 3. Confirm the action
            confirm_res = await client.post(
                "/api/v1/actions/confirm",
                json={"action_id": action_id, "confirmed": True},
            )
            assert confirm_res.status_code == 200
            conf_data = confirm_res.json()["data"]
            assert conf_data["status"] == "succeeded"
            assert conf_data["result"]["device_action"] == "ACTION_DIAL"

            # 4. Report device action execution result from React Native
            device_report = await client.post(
                "/api/v1/device-actions/result",
                json={
                    "action_id": action_id,
                    "device_action_type": "ACTION_DIAL",
                    "success": True,
                    "result_data": {"launched": True},
                },
            )
            assert device_report.status_code == 200
            assert device_report.json()["data"]["recorded"] is True

    asyncio.run(_run())
