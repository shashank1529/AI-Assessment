from .lead_status import get_lead_status
from .pricing import get_pricing
from .trip_policy import fetch_trip_policy
from app.config import settings

TOOLS = [get_lead_status, get_pricing, fetch_trip_policy]

TOOL_MAP = {t.name: t for t in TOOLS}


def get_tool_descriptions() -> str:
    """Return formatted tool descriptions for LLM prompts."""
    lines = []
    for t in TOOLS:
        lines.append(f"- {t.name}: {t.description}")
    return "\n".join(lines)


def validate_tool_name(tool_name: str) -> tuple[bool, str]:
    """Validate a tool name against the allow-list."""
    if tool_name not in settings.allowed_tools:
        return False, f"Tool '{tool_name}' is not in the allow-list. Allowed: {settings.allowed_tools}"
    if tool_name not in TOOL_MAP:
        return False, f"Tool '{tool_name}' not found in registry."
    return True, ""
