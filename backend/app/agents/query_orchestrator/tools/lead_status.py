from langchain_core.tools import tool

MOCK_LEADS = {
    "LEAD-001": {"lead_id": "LEAD-001", "name": "Acme Corp", "status": "qualified", "score": 85, "stage": "negotiation", "assigned_to": "Sarah Chen", "last_contact": "2025-01-15"},
    "LEAD-002": {"lead_id": "LEAD-002", "name": "TechStart Inc", "status": "new", "score": 42, "stage": "prospecting", "assigned_to": "Mike Ross", "last_contact": "2025-01-20"},
    "LEAD-003": {"lead_id": "LEAD-003", "name": "Global Solutions", "status": "won", "score": 95, "stage": "closed-won", "assigned_to": "Sarah Chen", "last_contact": "2025-01-10"},
    "LEAD-004": {"lead_id": "LEAD-004", "name": "DataFlow Ltd", "status": "lost", "score": 30, "stage": "closed-lost", "assigned_to": "John Doe", "last_contact": "2024-12-28"},
}


@tool
def get_lead_status(lead_id: str = None, id: str = None) -> dict:
    """Get the current status and details of a sales lead by its ID. Example IDs: LEAD-001, LEAD-002, LEAD-003, LEAD-004."""
    # Accept both parameter names for flexibility
    lead_id = lead_id or id
    if not lead_id:
        return {"found": False, "error": "Lead ID is required"}
    
    lead_id = lead_id.upper().strip()
    if lead_id in MOCK_LEADS:
        return {"found": True, "data": MOCK_LEADS[lead_id]}
    return {"found": False, "error": f"No lead found with ID '{lead_id}'"}
