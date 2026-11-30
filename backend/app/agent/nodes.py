import uuid
from typing import Dict, Any
from app.agent.state import AssistantState
from app.agent.intent_router import detect_language, route_intent_and_extract_entities
from app.agent.prompts import get_text
from app.agent.confirmation import is_consequential_action


def identify_language_node(state: AssistantState) -> Dict[str, Any]:
    text = state.get("user_text", "")
    pref_lang = state.get("language") or "hi"
    lang = detect_language(text, default_lang=pref_lang)
    return {"language": lang}


def detect_intent_node(state: AssistantState) -> Dict[str, Any]:
    text = state.get("user_text", "")
    lang = state.get("language", "hi")
    intent, entities, missing_info = route_intent_and_extract_entities(text, lang)
    return {
        "detected_intent": intent,
        "entities": entities,
        "missing_info": missing_info,
    }


def select_integration_and_validate_node(state: AssistantState) -> Dict[str, Any]:
    intent = state.get("detected_intent", "general_conversation")
    missing_info = state.get("missing_info", [])
    lang = state.get("language", "hi")

    # Integration mapping
    if intent.startswith("grocery_"):
        integration = "instamart"
    elif intent.startswith("ride_"):
        integration = "uber"
    elif intent in ["initiate_call", "contact_lookup", "save_call_note"]:
        integration = "android_device"
    elif intent == "view_activity_history":
        integration = "activity_history"
    else:
        integration = None

    # Handle missing information
    followup = None
    if "destination" in missing_info:
        followup = get_text("missing_destination", lang)
    elif "contact_name" in missing_info:
        followup = get_text("missing_contact", lang)
    elif "item_name" in missing_info:
        followup = get_text("missing_grocery_item", lang)

    return {
        "selected_integration": integration,
        "provider_available": True,
        "followup_question": followup,
    }


def prepare_action_and_response_node(state: AssistantState) -> Dict[str, Any]:
    intent = state.get("detected_intent", "general_conversation")
    lang = state.get("language", "hi")
    entities = state.get("entities", {})
    elder_name = state.get("elder_name", "Meera")
    followup = state.get("followup_question")

    # If missing required information, ask gently
    if followup:
        return {
            "display_message": followup,
            "spoken_response": followup,
            "requires_confirmation": False,
            "pending_action": None,
        }

    # Handle Intent 1: Ride Booking (Consequential)
    if intent == "ride_booking":
        pickup = entities.get("pickup", "Home (B-42 Green Park)")
        destination = entities.get("destination", "Max Super Speciality Hospital")
        fare = "85 - 95"
        summary = f"Auto to {destination}"
        spoken = get_text("ride_booking_confirm", lang, pickup=pickup, destination=destination, fare=f"₹{fare}")
        
        action = {
            "action_id": f"act_ride_{uuid.uuid4().hex[:8]}",
            "type": "book_ride",
            "summary": summary,
            "spoken_summary": spoken,
            "requires_confirmation": True,
            "payload": {
                "pickup": pickup,
                "destination": destination,
                "vehicle_type": "Auto Rickshaw",
                "fare_estimate": f"₹{fare}",
                "provider": "uber",
            },
        }
        return {
            "display_message": spoken,
            "spoken_response": spoken,
            "requires_confirmation": True,
            "pending_action": action,
        }

    # Handle Intent 2: Ride Estimate (Informational)
    if intent == "ride_estimate":
        destination = entities.get("destination", "Max Super Speciality Hospital")
        fare = "85 - 95"
        eta = "4"
        spoken = get_text("ride_estimate", lang, destination=destination, fare=fare, eta=eta)
        return {
            "display_message": spoken,
            "spoken_response": spoken,
            "requires_confirmation": False,
            "pending_action": None,
            "action_result": {"destination": destination, "fare": f"₹{fare}", "eta_minutes": 4},
        }

    # Handle Intent 3: Call Contact (Consequential Device Action)
    if intent == "initiate_call":
        contact_name = entities.get("contact_name", "Ananya Sharma")
        phone = "+91 98712 34560" if "ananya" in contact_name.lower() or "beti" in contact_name.lower() else "+91 98110 12345"
        spoken = get_text("initiate_call_confirm", lang, name=contact_name, phone=phone)
        
        action = {
            "action_id": f"act_call_{uuid.uuid4().hex[:8]}",
            "type": "open_dialer",
            "summary": f"Call {contact_name} ({phone})",
            "spoken_summary": spoken,
            "requires_confirmation": True,
            "payload": {
                "phone_number": phone,
                "contact_name": contact_name,
                "provider": "android_device",
            },
        }
        return {
            "display_message": spoken,
            "spoken_response": spoken,
            "requires_confirmation": True,
            "pending_action": action,
        }

    # Handle Intent 4: Contact Lookup (Informational)
    if intent == "contact_lookup":
        contact_name = entities.get("contact_name", "Ananya Sharma")
        phone = "+91 98712 34560"
        spoken = get_text("contact_lookup", lang, name=contact_name, phone=phone)
        return {
            "display_message": spoken,
            "spoken_response": spoken,
            "requires_confirmation": False,
            "pending_action": None,
            "action_result": {"name": contact_name, "phone": phone},
        }

    # Handle Intent 5: Grocery Checkout (Consequential)
    if intent == "grocery_checkout":
        summary = "Toned Fresh Milk (1L)"
        total = 36
        store = "Swiggy Instamart"
        spoken = get_text("grocery_checkout_confirm", lang, store=store, summary=summary, total=total)
        action = {
            "action_id": f"act_groc_{uuid.uuid4().hex[:8]}",
            "type": "grocery_checkout",
            "summary": f"Order {summary} from {store}",
            "spoken_summary": spoken,
            "requires_confirmation": True,
            "payload": {
                "items": [{"name": summary, "price": total, "quantity": 1}],
                "total": total,
                "provider": "instamart",
            },
        }
        return {
            "display_message": spoken,
            "spoken_response": spoken,
            "requires_confirmation": True,
            "pending_action": action,
        }

    # Handle Intent 6: Grocery Search / Add to Cart
    if intent in ["grocery_search", "grocery_cart"]:
        item = entities.get("item_name", "Toned Fresh Milk (1L)")
        key = "grocery_cart" if intent == "grocery_cart" else "grocery_search"
        spoken = get_text(key, lang, item=item)
        return {
            "display_message": spoken,
            "spoken_response": spoken,
            "requires_confirmation": False,
            "pending_action": None,
            "action_result": {"item": item, "in_stock": True},
        }

    # Handle Intent 7: Grocery Order Tracking
    if intent == "grocery_order_tracking":
        spoken = "आपका किराना ऑर्डर पैक हो गया है और 12 मिनट में पहुँच रहा है।" if lang == "hi" else "आपली किराणा ऑर्डर पॅक झाली आहे आणि १२ मिनिटांत पोहोचत आहे." if lang == "mr" else "Your grocery order is packed and arriving in 12 minutes."
        return {
            "display_message": spoken,
            "spoken_response": spoken,
            "requires_confirmation": False,
            "pending_action": None,
            "action_result": {"status": "packing", "eta_minutes": 12},
        }

    # Handle Intent 8: View Activity History
    if intent == "view_activity_history":
        spoken = get_text("view_activity_history", lang)
        return {
            "display_message": spoken,
            "spoken_response": spoken,
            "requires_confirmation": False,
            "pending_action": None,
        }

    # Handle Intent 9: Save Call Note
    if intent == "save_call_note":
        spoken = get_text("save_call_note", lang)
        return {
            "display_message": spoken,
            "spoken_response": spoken,
            "requires_confirmation": False,
            "pending_action": None,
        }

    # Handle Intent 10: General Conversation
    if intent == "general_conversation":
        spoken = get_text("greeting", lang, name=elder_name)
        return {
            "display_message": spoken,
            "spoken_response": spoken,
            "requires_confirmation": False,
            "pending_action": None,
        }

    # Default: Unsupported Request
    spoken = get_text("unsupported_request", lang)
    return {
        "display_message": spoken,
        "spoken_response": spoken,
        "requires_confirmation": False,
        "pending_action": None,
    }
