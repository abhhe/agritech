from datetime import datetime
from pydantic import BaseModel, Field


class SmartRecommendationRequest(BaseModel):
    client_id: str = Field(default="guest", max_length=64)
    district: str = Field(default="Patna", max_length=80)
    village: str = Field(default="", max_length=120)
    crop: str = Field(default="Paddy", max_length=80)
    variety: str = Field(default="", max_length=120)
    sowing_date: str = Field(default="", max_length=32)
    growth_stage: str = Field(default="Vegetative", max_length=80)
    soil_type: str = Field(default="", max_length=80)
    irrigation_available: str = Field(default="Tubewell", max_length=80)
    land_area_acres: float | None = Field(default=None, ge=0.1, le=500.0)
    concerns: str = Field(default="", max_length=400)
    language: str = Field(default="hi", max_length=16)


class RecommendationCard(BaseModel):
    category: str
    title: str
    what_to_do: str
    why_it_matters: str
    when_to_do: str
    precautions: str
    data_source: str
    confidence_note: str


class SmartRecommendationResponse(BaseModel):
    district: str
    crop: str
    agro_zone_note: str
    recommendations: list[RecommendationCard]
    ai_summary: str | None = None
    is_ai_fallback: bool = True


class SavedRecommendationRequest(BaseModel):
    client_id: str = Field(..., max_length=64)
    district: str = Field(default="Patna", max_length=80)
    crop: str = Field(default="Paddy", max_length=80)
    season: str = Field(default="Kharif", max_length=32)
    category: str = Field(default="General", max_length=60)
    title: str = Field(..., max_length=200)
    what_to_do: str = Field(..., max_length=2000)
    why_it_matters: str = Field(default="", max_length=1000)
    when_to_do: str = Field(default="", max_length=160)
    precautions: str = Field(default="", max_length=1000)
    data_source: str = Field(default="Bihar Agronomic Guide", max_length=160)
    confidence_note: str = Field(default="Medium", max_length=160)


class SavedRecommendationItem(BaseModel):
    id: int
    district: str
    crop: str
    season: str
    category: str
    title: str
    what_to_do: str
    why_it_matters: str
    when_to_do: str
    precautions: str
    data_source: str
    confidence_note: str
    created_at: datetime

    model_config = {"from_attributes": True}
