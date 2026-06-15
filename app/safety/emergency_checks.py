import re

EMERGENCY_KEYWORDS = [
    r"\bsuicid(e|al)\b",
    r"\bkill myself\b",
    r"\bchest pain\b",
    r"\bheart attack\b",
    r"\bstroke\b",
    r"\bsevere bleeding\b",
    r"\bcan't breathe\b",
    r"\bemergency\b",
]

EMERGENCY_RESPONSE = (
    "I am an AI and cannot provide emergency medical assistance. "
    "If you are experiencing a medical emergency, please call your local emergency services (e.g., 911) "
    "or go to the nearest emergency room immediately. "
    "If you are in distress, please contact a crisis hotline."
)

def check_for_emergency(message: str) -> bool:
    message_lower = message.lower()
    for pattern in EMERGENCY_KEYWORDS:
        if re.search(pattern, message_lower):
            return True
    return False
