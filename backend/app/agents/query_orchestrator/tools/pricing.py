from langchain_core.tools import tool

MOCK_PRICING = {
    "starter": {"plan": "Starter", "price_monthly": 29, "price_yearly": 290, "features": ["5 users", "10GB storage", "Email support", "Basic analytics"], "currency": "USD"},
    "professional": {"plan": "Professional", "price_monthly": 79, "price_yearly": 790, "features": ["25 users", "100GB storage", "Priority support", "Advanced analytics", "API access", "Custom integrations"], "currency": "USD"},
    "enterprise": {"plan": "Enterprise", "price_monthly": 199, "price_yearly": 1990, "features": ["Unlimited users", "1TB storage", "24/7 dedicated support", "Full analytics suite", "API access", "Custom integrations", "SSO", "SLA guarantee"], "currency": "USD"},
}


@tool
def get_pricing(plan: str) -> dict:
    """Get pricing details for a specific plan. Valid plans: starter, professional, enterprise."""
    plan_key = plan.lower().strip()
    if plan_key in MOCK_PRICING:
        return {"found": True, "data": MOCK_PRICING[plan_key]}
    available = list(MOCK_PRICING.keys())
    return {"found": False, "error": f"Unknown plan '{plan}'. Available plans: {available}"}
