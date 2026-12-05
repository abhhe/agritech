from pydantic import BaseModel


class ForecastDay(BaseModel):
    date: str
    day_label: str
    temp_max_c: float
    temp_min_c: float
    rain_mm: float
    condition: str


class WeatherResponse(BaseModel):
    available: bool
    location: str
    temperature_c: float | None = None
    humidity_pct: int | None = None
    rainfall_mm: float | None = None
    wind_kmh: float | None = None
    condition: str | None = None
    warnings: list[str] = []
    forecast: list[ForecastDay] = []
    source: str
    last_updated: str
    error_message: str | None = None
