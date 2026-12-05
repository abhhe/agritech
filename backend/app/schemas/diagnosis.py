from datetime import datetime
from pydantic import BaseModel


class DiagnosisResponse(BaseModel):
    crop: str
    possible_problem: str
    confidence_or_uncertainty: str
    supporting_symptoms: list[str]
    alternative_causes: list[str]
    immediate_safe_actions: list[str]
    prevention_recommendations: list[str]
    expert_confirmation_needed: bool
    is_multimodal_ai: bool
    provider: str
    disclaimer: str


class DiagnosisHistoryItem(BaseModel):
    id: int
    crop: str
    growth_stage: str
    symptoms: str
    filename: str
    possible_problem: str
    uncertainty_note: str
    expert_needed: bool
    is_fallback: bool
    created_at: datetime

    model_config = {"from_attributes": True}
