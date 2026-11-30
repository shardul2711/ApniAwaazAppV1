import asyncio
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.agent.intent_router import detect_language, route_intent_and_extract_entities
from app.agent.graph import assistant_graph
from app.database.session import init_db


def test_language_detection():
    # Marathi
    assert detect_language("हॉस्पिटलसाठी रिक्षा बुक करा") == "mr"
    assert detect_language("माझी मुलगी अनन्याला फोन लावा") == "mr"
    assert detect_language("दूध किती आहे") == "mr"

    # Hindi
    assert detect_language("अस्पताल के लिए ऑटो बुक करो") == "hi"
    assert detect_language("मुझे दूध और ब्रेड चाहिए") == "hi"
    assert detect_language("बेटी को कॉल मिला दो") == "hi"

    # English
    assert detect_language("Book an auto to the hospital") == "en"
    assert detect_language("Call my daughter Ananya") == "en"


def test_intent_routing_and_entity_extraction():
    # Ride Booking
    intent, entities, missing = route_intent_and_extract_entities("अस्पताल के लिए ऑटो बुक करो", "hi")
    assert intent == "ride_booking"
    assert entities.get("destination") == "Max Super Speciality Hospital"
    assert len(missing) == 0

    # Ride Missing Destination
    intent, entities, missing = route_intent_and_extract_entities("एक ऑटो बुक कर दो", "hi")
    assert intent == "ride_booking"
    assert "destination" in missing

    # Ride Estimate
    intent, entities, missing = route_intent_and_extract_entities("अस्पताल जाने का कितना किराया लगेगा", "hi")
    assert intent == "ride_estimate"

    # Initiate Call
    intent, entities, missing = route_intent_and_extract_entities("बेटी अनन्या को फोन लगाओ", "hi")
    assert intent == "initiate_call"
    assert entities.get("contact_name") == "Ananya Sharma"

    # Grocery Search & Checkout
    intent, entities, missing = route_intent_and_extract_entities("दूध मँगवा दो", "hi")
    assert intent in ["grocery_search", "grocery_checkout"]
    assert "Milk" in entities.get("item_name", "")


def test_langgraph_assistant_execution():
    async def _run():
        # Test Marathi Ride Booking
        state_mr = {
            "user_id": "test_user_001",
            "elder_name": "मीरा",
            "conversation_id": "conv_001",
            "user_text": "हॉस्पिटलसाठी रिक्षा बुक करा",
            "language": "mr",
        }
        res_mr = await assistant_graph.ainvoke(state_mr)
        assert res_mr["language"] == "mr"
        assert res_mr["detected_intent"] == "ride_booking"
        assert res_mr["requires_confirmation"] is True
        assert res_mr["pending_action"] is not None
        assert res_mr["pending_action"]["type"] == "book_ride"
        assert "नक्की बुक करू का" in res_mr["spoken_response"]

        # Test Hindi Call Initiation
        state_hi = {
            "user_id": "test_user_001",
            "elder_name": "मीरा",
            "conversation_id": "conv_001",
            "user_text": "बेटी अनन्या को कॉल करो",
            "language": "hi",
        }
        res_hi = await assistant_graph.ainvoke(state_hi)
        assert res_hi["detected_intent"] == "initiate_call"
        assert res_hi["requires_confirmation"] is True
        assert res_hi["pending_action"]["type"] == "open_dialer"
        assert "+91 98712 34560" in res_hi["pending_action"]["payload"]["phone_number"]

    asyncio.run(_run())


def test_chat_api_endpoint():
    async def _run():
        await init_db()
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # 1. Send Ride Booking Request in Hindi
            payload = {
                "message": "अस्पताल के लिए ऑटो बुक कर दो",
                "language": "hi",
            }
            response = await client.post("/api/v1/chat/message", json=payload)
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "success"
            chat_data = data["data"]
            assert chat_data["detected_intent"] == "ride_booking"
            assert chat_data["action"] is not None
            assert chat_data["action"]["type"] == "book_ride"
            assert chat_data["action"]["requires_confirmation"] is True

            # 2. Send Greeting in Marathi
            payload_mr = {
                "message": "नमस्कार",
                "language": "mr",
            }
            response_mr = await client.post("/api/v1/chat/message", json=payload_mr)
            assert response_mr.status_code == 200
            data_mr = response_mr.json()
            assert data_mr["data"]["detected_intent"] == "general_conversation"

    asyncio.run(_run())
