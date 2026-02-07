from langchain_core.tools import tool

MOCK_TRIP_POLICIES = {
    "usa": {"destination": "USA", "visa_required": False, "max_daily_allowance": 150, "currency": "USD", "insurance_required": True, "advance_booking_days": 14, "policy_notes": "Domestic travel policy applies. Pre-approval needed for trips > 3 days."},
    "uk": {"destination": "United Kingdom", "visa_required": True, "max_daily_allowance": 130, "currency": "GBP", "insurance_required": True, "advance_booking_days": 21, "policy_notes": "International travel policy. Visa sponsorship available. Business class for flights > 6 hours."},
    "japan": {"destination": "Japan", "visa_required": True, "max_daily_allowance": 18000, "currency": "JPY", "insurance_required": True, "advance_booking_days": 30, "policy_notes": "APAC travel policy. Visa processing takes 2-3 weeks. Pocket WiFi reimbursable."},
    "india": {"destination": "India", "visa_required": True, "max_daily_allowance": 8000, "currency": "INR", "insurance_required": True, "advance_booking_days": 21, "policy_notes": "International travel policy. E-visa available. Vaccinations recommended."},
    "germany": {"destination": "Germany", "visa_required": True, "max_daily_allowance": 120, "currency": "EUR", "insurance_required": True, "advance_booking_days": 21, "policy_notes": "EU travel policy applies. Schengen visa required for non-EU nationals."},
}


@tool
def fetch_trip_policy(destination: str) -> dict:
    """Fetch company travel policy for a specific destination. Available: USA, UK, Japan, India, Germany."""
    dest_key = destination.lower().strip()
    if dest_key in MOCK_TRIP_POLICIES:
        return {"found": True, "data": MOCK_TRIP_POLICIES[dest_key]}
    for key, policy in MOCK_TRIP_POLICIES.items():
        if dest_key in key or key in dest_key or dest_key in policy["destination"].lower():
            return {"found": True, "data": policy}
    available = [p["destination"] for p in MOCK_TRIP_POLICIES.values()]
    return {"found": False, "error": f"No trip policy for '{destination}'. Available: {available}"}
