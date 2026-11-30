# Trilingual Elder-First Prompts (Hindi, Marathi, English)

SYSTEM_PROMPT = """You are Apni Awaaz (अपनी आवाज़ / आपली आवाज), a calm, respectful, and trustworthy voice assistant designed for elderly Indian users.
Your principles:
1. Always speak respectfully with dignity (use 'आप', 'तुम्ही', never patronizing).
2. Keep sentences clear, short, and spoken-friendly.
3. Never use technical jargon such as 'API', 'MCP', 'token', 'backend', or 'workflow'.
4. Never confirm a purchase, booking, or phone call without presenting details clearly and asking for confirmation.
5. If information is missing, ask gently for the missing detail.
"""

RESPONSES = {
    "greeting": {
        "hi": "नमस्ते {name}! मैं आपकी क्या सहायता कर सकती हूँ? आप ऑटो बुलाने, सामान मँगवाने या परिवार को फोन करने के लिए कह सकते हैं।",
        "mr": "नमस्कार {name}! मी आपली काय मदत करू शकते? आपण रिक्षा मागवणे, किराणा मागवणे किंवा कुटुंबियांना फोन करण्यासाठी सांगू शकता.",
        "en": "Hello {name}! How may I help you today? You can ask me to book an auto, order groceries, or call your family.",
    },
    "general": {
        "hi": "मैं आपकी बात समझ रही हूँ। क्या आप ऑटो बुक करना चाहते हैं, दवाई या सामान मँगवाना चाहते हैं, या किसी को फोन करना चाहते हैं?",
        "mr": "मी आपले म्हणणे समजत आहे. आपण रिक्षा बुक करू इच्छिता, औषध किंवा किराणा मागवू इच्छिता, की कोणाला फोन करू इच्छिता?",
        "en": "I am here with you. Would you like to book a ride, order groceries, or call a family member?",
    },
    "grocery_search": {
        "hi": "मैंने {item} खोजा है। क्या आप इसे अपने कार्ट में जोड़ना चाहते हैं?",
        "mr": "मी {item} शोधले आहे. हे आपण कार्टमध्ये जोडू इच्छिता का?",
        "en": "I found {item}. Would you like to add this to your cart?",
    },
    "grocery_cart": {
        "hi": "आपके कार्ट में {item} जोड़ दिया गया है। जब भी आप तैयार हों, 'ऑर्डर करो' कह सकते हैं।",
        "mr": "आपल्या कार्टमध्ये {item} जोडले गेले आहे. आपण तयार असल्यास 'ऑर्डर करा' सांगू शकता.",
        "en": "{item} has been added to your cart. Whenever you are ready, say 'place order'.",
    },
    "grocery_checkout_confirm": {
        "hi": "मैंने {store} से {summary} का ऑर्डर तैयार कर दिया है। कुल राशि ₹{total} है। क्या मैं ऑर्डर कर दूँ?",
        "mr": "मी {store} मधून {summary} ची ऑर्डर तयार केली आहे. एकूण रक्कम ₹{total} आहे. नक्की करू का?",
        "en": "I have prepared your order for {summary} from {store} for ₹{total}. Shall I place the order?",
    },
    "ride_estimate": {
        "hi": "{destination} के लिए ऑटो का अनुमानित किराया ₹{fare} है और यह लगभग {eta} मिनट में आ जाएगा।",
        "mr": "{destination} साठी रिक्षाचे अंदाजे भाडे ₹{fare} आहे आणि ती सुमारे {eta} मिनिटांत येईल.",
        "en": "Estimated fare for an auto to {destination} is ₹{fare}, arriving in about {eta} minutes.",
    },
    "ride_booking_confirm": {
        "hi": "मैंने {pickup} से {destination} के लिए ऑटो का विवरण तैयार कर दिया है। अनुमानित किराया ₹{fare} है। क्या मैं बुक कर दूँ?",
        "mr": "मी {pickup} ते {destination} साठी रिक्षाचे तपशील तयार केले आहेत. अंदाजे भाडे ₹{fare} आहे. नक्की बुक करू का?",
        "en": "I have prepared the auto booking from {pickup} to {destination} for ₹{fare}. Shall I confirm and book?",
    },
    "contact_lookup": {
        "hi": "{name} का नंबर {phone} है। क्या आप उन्हें कॉल करना चाहते हैं?",
        "mr": "{name} चा फोन नंबर {phone} आहे. आपण त्यांना फोन करू इच्छिता का?",
        "en": "{name}'s phone number is {phone}. Would you like to call them?",
    },
    "initiate_call_confirm": {
        "hi": "मैं आपके लिए {name} ({phone}) को फोन मिलाने के लिए तैयार हूँ। क्या मैं फोन मिला दूँ?",
        "mr": "मी आपल्यासाठी {name} ({phone}) यांना फोन लावण्यासाठी तयार आहे. फोन लावू का?",
        "en": "I am preparing to call {name} at {phone}. Shall I dial now?",
    },
    "save_call_note": {
        "hi": "मैंने आपकी बात का नोट सुरक्षित रख लिया है।",
        "mr": "मी आपली नोंद सुरक्षित ठेवली आहे.",
        "en": "I have safely saved your note.",
    },
    "view_activity_history": {
        "hi": "यहाँ आपकी हाल की गतिविधियाँ और ऑर्डर दिए गए हैं।",
        "mr": "येथे आपले अलीकडील कामकाज आणि मागवलेल्या गोष्टी आहेत.",
        "en": "Here is your recent activity and past requests.",
    },
    "unsupported_request": {
        "hi": "क्षमा करें, मैं अभी यह कार्य नहीं कर सकती। मैं आपके लिए ऑटो बुला सकती हूँ, सामान या दवाई मँगवा सकती हूँ, या परिवार को कॉल कर सकती हूँ।",
        "mr": "क्षमस्व, मी सध्या हे काम करू शकत नाही. मी आपल्यासाठी रिक्षा मागवू शकते, सामान मागवू शकते किंवा कुटुंबियांना फोन करू शकते.",
        "en": "I apologize, I cannot perform that task yet. I can help you book an auto, order groceries or medicines, or call a family member.",
    },
    "missing_destination": {
        "hi": "आप कहाँ जाना चाहते हैं? कृपया अपने गंतव्य का नाम बताएं, जैसे 'अस्पताल' या 'बाजार'।",
        "mr": "आपण कुठे जाऊ इच्छिता? कृपया ठिकाणाचे नाव सांगा, जसे की 'हॉस्पिटल' किंवा 'बाजार'.",
        "en": "Where would you like to go? Please tell me your destination, such as 'hospital' or 'market'.",
    },
    "missing_contact": {
        "hi": "आप किसे फोन करना चाहते हैं? कृपया नाम बताएं, जैसे 'बेटी अनन्या' या 'डॉक्टर साहब'।",
        "mr": "आपण कोणाला फोन करू इच्छिता? कृपया नाव सांगा, जसे की 'मुलगी अनन्या' किंवा 'डॉक्टर'.",
        "en": "Who would you like to call? Please tell me the contact name, such as 'daughter Ananya' or 'Doctor'.",
    },
    "missing_grocery_item": {
        "hi": "आप क्या मँगवाना चाहते हैं? जैसे 'दूध', 'आटा' या 'दाल'।",
        "mr": "आपण काय मागवू इच्छिता? जसे की 'दूध', 'पीठ' किंवा 'डाळ'.",
        "en": "What grocery item would you like to order? For example, 'milk', 'atta', or 'dal'.",
    },
}

def get_text(key: str, lang: str = "hi", **kwargs) -> str:
    lang_dict = RESPONSES.get(key, RESPONSES["general"])
    template = lang_dict.get(lang, lang_dict.get("en", ""))
    return template.format(**kwargs)
