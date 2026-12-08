from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=64, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(..., min_length=6, max_length=128)
    role: Literal["farmer", "fpo_admin", "buyer"] = "farmer"
    name: str = Field(default="Kisan", max_length=120)
    state: str = Field(default="Bihar", max_length=64)
    district: str = Field(default="Patna", max_length=80)
    village: str = Field(default="", max_length=120)
    preferred_language: str = Field(default="hi", max_length=16)


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    password: str = Field(..., min_length=1, max_length=128)


class AuthResponse(BaseModel):
    token: str
    username: str
    role: str = "farmer"
    client_id: str
    name: str
    district: str


class FarmerProfileUpdate(BaseModel):
    client_id: str = Field(..., min_length=2, max_length=64)
    name: str = Field(default="Kisan", max_length=120)
    preferred_language: str = Field(default="hi", max_length=16)
    village: str = Field(default="", max_length=120)
    district: str = Field(default="Patna", max_length=80)
    primary_crop: str = Field(default="Paddy", max_length=80)
    crops_grown: str = Field(default="Paddy, Wheat", max_length=255)
    land_area_acres: float = Field(default=2.0, ge=0.1, le=500.0)
    soil_type: str = Field(default="Young Alluvium (Khadar)", max_length=80)
    irrigation_available: str = Field(default="Tubewell", max_length=80)
    consent_given: bool = True


class FarmerProfileResponse(BaseModel):
    client_id: str
    name: str
    preferred_language: str
    village: str
    district: str
    primary_crop: str
    crops_grown: str
    land_area_acres: float
    soil_type: str
    irrigation_available: str
    consent_given: bool
    updated_at: datetime


class UserPreferencesUpdate(BaseModel):
    client_id: str = Field(..., min_length=2, max_length=64)
    language: str = Field(default="hi", max_length=16)
    offline_sync_enabled: bool = True
    voice_enabled: bool = True
