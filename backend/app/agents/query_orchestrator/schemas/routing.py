"""Rule-based patterns for the hybrid router (fast classification without LLM calls)."""

SMALL_TALK_PATTERNS = [
    r"^(hi|hello|hey|howdy|greetings|good\s*(morning|afternoon|evening)|what'?s\s*up|yo)\b",
    r"^(how are you|how do you do|nice to meet you)",
    r"^(thanks|thank you|thx|ty|cheers)\b",
    r"^(bye|goodbye|see you|take care|cya)\b",
    r"^(who are you|what are you|what can you do)\b",
    r"^(tell me a joke|say something funny)",
]

TOOL_PATTERNS = {
    "get_lead_status": [
        r"lead[- _]?(id|status|info|detail)",
        r"(status|info|detail).*(lead|LEAD)",
        r"LEAD-\d+",
        r"(what|check|get|show|find).*(lead|prospect)",
    ],
    "get_pricing": [
        r"(price|pricing|cost|how much|plan|subscription|starter|professional|enterprise)",
        r"(what|how).*(cost|price|plan)",
        r"(upgrade|downgrade).*(plan)",
    ],
    "fetch_trip_policy": [
        r"(travel|trip|flight|visa|destination).*(policy|rule|allowance|guideline)",
        r"(policy|rule|allowance).*(travel|trip|flight|destination)",
        r"(travel|trip).*(to|for)\s+\w+",
    ],
}

OUT_OF_SCOPE_PATTERNS = [
    r"(write|generate|create)\s+(code|program|script|essay|story|poem)",
    r"(translate|conversion)\s+.*(language|code)",
    r"(weather|stock|sports|news|politics)\b",
    r"(recipe|cook|food|restaurant)\b",
    r"(math|calculate|equation|solve)\b",
]
