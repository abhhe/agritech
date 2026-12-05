from fastapi import APIRouter

from app.schemas.weather import WeatherResponse
from app.services.weather_service import BIHAR_DISTRICTS, get_weather_for_district

router = APIRouter(prefix="/weather", tags=["weather"])


@router.get("/districts")
def list_districts():
    return {"districts": list(BIHAR_DISTRICTS.keys())}


@router.get("", response_model=WeatherResponse)
async def fetch_weather(district: str = "Patna"):
    return await get_weather_for_district(district)
