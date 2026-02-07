from pydantic import BaseModel, Field


class LeadStatusInput(BaseModel):
    lead_id: str = Field(..., min_length=1, max_length=50, description="Unique lead identifier")
    id: str = Field(None, min_length=1, max_length=50, description="Alternative parameter name for lead ID")


class PricingInput(BaseModel):
    plan: str = Field(..., description="Plan name: starter, professional, or enterprise")


class TripPolicyInput(BaseModel):
    destination: str = Field(..., min_length=1, max_length=100, description="Travel destination country or city")
