import re
from typing import Tuple, Dict, Any, List


# Language Detection
def detect_language(text: str, default_lang: str = "hi") -> str:
    """Detects if text is Marathi (mr), Hindi (hi), or English (en)."""
    text_lower = text.lower().strip()

    # Marathi specific keywords & suffixes
    marathi_keywords = [
        "आहे", "आहेत", "करा", "करावे", "सांगा", "नाही", "रिक्षा", "भाडे", "मुलगी",
        "औषध", "द्या", "पाहिजे", "लवकर", "आणून", "द्यावे", "शोधणे", "साठी", "हॉस्पिटलसाठी",
        "मला", "कसे", "काय", "riksha", "kiti", "dakhva", "shodha", "mulila", "sanga",
        "pathva", "ahe", "pahije", "aahe", "mahit", "namaskar", "नमस्कार", "लावा"
    ]
    if any(k in text_lower for k in marathi_keywords):
        return "mr"

    # Hindi specific indicators
    hindi_keywords = [
        "है", "हैं", "करो", "करें", "कीजिए", "बुलाओ", "मँगवाओ", "किराया", "दवा", "दवाई",
        "बेटी", "बेटा", "चाहिए", "भेजो", "बताओ", "दूध", "आटा", "नमक", "कॉल", "फोन",
        "अस्पताल", "मिलाओ", "मिला दो", "karo", "chahiye", "kitna", "bhejo", "batao",
        "doodh", "dawa", "dawai", "kijiye", "bulaye", "mangvao", "parivaar", "beti", "bataiye"
    ]
    if any(k in text_lower for k in hindi_keywords):
        return "hi"

    # Check Devanagari script presence
    devanagari_count = len(re.findall(r"[\u0900-\u097F]", text))
    if devanagari_count > len(text) * 0.3:
        return default_lang

    # Default to English if predominantly Latin or English keywords
    english_keywords = ["book", "ride", "auto", "cab", "hospital", "call", "daughter", "doctor", "grocery", "order", "milk", "bread", "help", "hello"]
    if any(k in text_lower for k in english_keywords):
        return "en"

    return default_lang


# Intent Routing & Entity Extraction
def route_intent_and_extract_entities(text: str, lang: str = "hi") -> Tuple[str, Dict[str, Any], List[str]]:
    """Analyzes text to classify intent, extract entities, and identify missing info.
    Returns: (intent, entities, missing_info)
    """
    t = text.lower().strip()
    entities: Dict[str, Any] = {}
    missing_info: List[str] = []

    # 1. Contact & Phone Call Intents
    is_call_keyword = any(w in t for w in ["call", "phone", "dial", "कॉल", "फोन", "लावा", "मिलाओ", "मिला दो"])
    is_lookup_keyword = any(w in t for w in ["number", "नंबर", "क्रमांक", "details", "contact", "संपर्क"])

    contact_name = None
    if any(w in t for w in ["ananya", "अनन्या"]):
        contact_name = "Ananya Sharma"
        entities["relationship"] = "Daughter"
    elif any(w in t for w in ["doctor", "डॉक्टर", "mehta"]):
        contact_name = "Dr. Mehta"
        entities["relationship"] = "Family Doctor"
    elif any(w in t for w in ["rohan", "रोहन"]):
        contact_name = "Rohan Sharma"
        entities["relationship"] = "Son"
    elif any(w in t for w in ["beti", "बेटी", "daughter", "मुलगी"]):
        contact_name = "Ananya Sharma"
        entities["relationship"] = "Daughter"

    if contact_name:
        entities["contact_name"] = contact_name

    if is_call_keyword:
        if not contact_name and not entities.get("phone_number"):
            missing_info.append("contact_name")
        return "initiate_call", entities, missing_info

    if is_lookup_keyword and ("call" not in t and "लावा" not in t):
        if not contact_name:
            missing_info.append("contact_name")
        return "contact_lookup", entities, missing_info

    # 2. Mobility & Ride Intents (Auto / Cab)
    is_ride_keyword = any(w in t for w in ["auto", "cab", "ride", "taxi", "rickshaw", "ऑटो", "रिक्षा", "टैक्सी", "गाड़ी", "जाना", "जाने", "जायचं"])
    is_estimate_keyword = any(w in t for w in ["fare", "estimate", "kiraya", "bhade", "rate", "किराया", "भाडे", "दर", "कितना लगेगा", "किती होईल", "कितना"])
    is_book_keyword = any(w in t for w in ["book", "बुलाओ", "बुक", "करा", "करो", "मागवा"])

    destination = None
    if any(w in t for w in ["hospital", "हॉस्पिटल", "अस्पताल", "max"]):
        destination = "Max Super Speciality Hospital"
    elif any(w in t for w in ["market", "मार्केट", "बाजार"]):
        destination = "Green Park Market"
    elif any(w in t for w in ["home", "घर", "घरी"]):
        destination = "Home (B-42 Green Park)"

    if destination:
        entities["destination"] = destination
    entities["pickup"] = "Home (B-42 Green Park)"
    entities["vehicle_type"] = "Auto Rickshaw"

    if is_estimate_keyword and (destination or is_ride_keyword) and not is_book_keyword:
        return "ride_estimate", entities, missing_info

    if is_ride_keyword or (destination and is_book_keyword):
        if not destination:
            missing_info.append("destination")
        if is_estimate_keyword and not is_book_keyword:
            return "ride_estimate", entities, missing_info
        return "ride_booking", entities, missing_info

    # 3. Fast Commerce / Groceries (Swiggy Instamart)
    is_grocery_keyword = any(w in t for w in ["doodh", "milk", "bread", "atta", "dal", "salt", "banana", "दाल", "दूध", "आटा", "ब्रेड", "मीठ", "केळी", "सामान", "किराणा", "grocery", "groceries"])
    is_checkout_keyword = any(w in t for w in ["checkout", "place order", "order place", "order kar", "ऑर्डर कर", "ऑर्डर करा", "मँगवा दो", "खरेदी करा"])
    is_tracking_keyword = any(w in t for w in ["track", "kahan hai", "status", "ट्रैक", "कुठे आहे", "कहाँ पहुँचा", "कहाँ है"])
    is_cart_keyword = any(w in t for w in ["cart", "add to cart", "कार्ट", "जोड़ो", "जोड़ा"])

    # Extract grocery item
    grocery_item = None
    if any(w in t for w in ["doodh", "milk", "दूध"]):
        grocery_item = "Toned Fresh Milk (1L)"
        entities["price"] = 36
    elif any(w in t for w in ["atta", "आटा", "पीठ"]):
        grocery_item = "Aashirvaad Shudh Chakki Atta (5kg)"
        entities["price"] = 245
    elif any(w in t for w in ["bread", "ब्रेड"]):
        grocery_item = "Fresh Whole Wheat Bread (400g)"
        entities["price"] = 45
    elif any(w in t for w in ["dal", "दाल"]):
        grocery_item = "Tata Sampann Toor Dal (1kg)"
        entities["price"] = 175

    if grocery_item:
        entities["item_name"] = grocery_item

    if is_tracking_keyword and (is_grocery_keyword or "order" in t):
        return "grocery_order_tracking", entities, missing_info

    if is_checkout_keyword:
        return "grocery_checkout", entities, missing_info

    if is_cart_keyword:
        if not grocery_item:
            missing_info.append("item_name")
        return "grocery_cart", entities, missing_info

    if is_grocery_keyword:
        if not grocery_item:
            missing_info.append("item_name")
        return "grocery_search", entities, missing_info

    # 4. Activity History
    if any(w in t for w in ["activity", "history", "order history", "गतिविधि", "कामकाज", "दिखाओ", "दाखवा", "past"]):
        return "view_activity_history", entities, missing_info

    # 5. Call Notes
    if any(w in t for w in ["note", "लिख लो", "नोंद", "save note", "lihun"]):
        entities["note_text"] = text
        return "save_call_note", entities, missing_info

    # 6. General Conversation / Greeting
    if any(w in t for w in ["hello", "hi", "namaste", "namaskar", "नमस्ते", "नमस्कार", "kaisi ho", "kasa ahes", "who are you", "kaun ho"]):
        return "general_conversation", entities, missing_info

    # 7. Unsupported Request
    return "unsupported_request", entities, missing_info
