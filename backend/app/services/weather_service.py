"""Weather Service (Honest Open-Meteo integration with 15-min cache).

Never invents live weather. If Open-Meteo is unreachable or WEATHER_MODE is
set to 'unavailable', returns available=False with an informative error state.
"""

from datetime import datetime, timezone
import time
import httpx

from app.core.config import get_settings
from app.schemas.weather import ForecastDay, WeatherResponse

BIHAR_DISTRICTS: dict[str, tuple[float, float]] = {
    "Patna": (25.5941, 85.1376),
    "Muzaffarpur": (26.1197, 85.3910),
    "Rohtas": (24.9488, 84.0167),
    "Purnia": (25.7771, 87.4753),
    "Gaya": (24.7914, 85.0002),
    "Darbhanga": (26.1542, 85.8918),
    "Bhagalpur": (25.2425, 86.9842),
    "West Champaran": (26.8065, 84.5020),
    "East Champaran": (26.6470, 84.9089),
    "Katihar": (25.5394, 87.5678),
    "Nalanda": (25.1982, 85.5149),
    "Begusarai": (25.4182, 86.1272),
}

_CACHE_TTL_SECONDS = 900
_weather_cache: dict[str, tuple[float, WeatherResponse]] = {}


async def get_weather_for_district(district: str) -> WeatherResponse:
    clean_district = district if district in BIHAR_DISTRICTS else "Patna"
    settings = get_settings()
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    if settings.WEATHER_MODE.lower() != "open-meteo":
        return WeatherResponse(
            available=False,
            location=f"{clean_district}, Bihar",
            source="Open-Meteo (Disabled in configuration)",
            last_updated=now_str,
            error_message="Live weather integration is disabled (WEATHER_MODE != open-meteo). Live data is unavailable.",
        )

    now = time.time()
    cached = _weather_cache.get(clean_district)
    if cached and (now - cached[0]) < _CACHE_TTL_SECONDS:
        return cached[1]

    lat, lon = BIHAR_DISTRICTS[clean_district]
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
                    "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
                    "forecast_days": 3,
                    "timezone": "Asia/Kolkata",
                },
            )
            resp.raise_for_status()
            data = resp.json()

        current = data.get("current", {})
        daily = data.get("daily", {})
        days = daily.get("time", [])
        forecast: list[ForecastDay] = []
        for idx, d in enumerate(days[:3]):
            rain_val = float((daily.get("precipitation_sum") or [0, 0, 0])[idx] or 0.0)
            forecast.append(
                ForecastDay(
                    date=d,
                    day_label=["Today", "Tomorrow", "Day After"][idx],
                    temp_max_c=float((daily.get("temperature_2m_max") or [0, 0, 0])[idx] or 0.0),
                    temp_min_c=float((daily.get("temperature_2m_min") or [0, 0, 0])[idx] or 0.0),
                    rain_mm=rain_val,
                    condition="Rain Expected" if rain_val >= 2.0 else "Clear / Partly Cloudy",
                )
            )

        warnings: list[str] = []
        max_rain = max((f.rain_mm for f in forecast), default=0.0)
        max_temp = max((f.temp_max_c for f in forecast), default=0.0)
        if max_rain >= 30.0:
            warnings.append(f"Heavy rainfall ({max_rain:.1f} mm) forecast in next 3 days — check field drainage.")
        if max_temp >= 40.0:
            warnings.append(f"High temperature ({max_temp:.1f}°C) forecast — irrigate early morning or evening.")

        result = WeatherResponse(
            available=True,
            location=f"{clean_district}, Bihar",
            temperature_c=float(current.get("temperature_2m", 0.0)),
            humidity_pct=int(current.get("relative_humidity_2m", 0)),
            rainfall_mm=float(current.get("precipitation", 0.0)),
            wind_kmh=float(current.get("wind_speed_10m", 0.0)),
            condition="Live Forecast",
            warnings=warnings,
            forecast=forecast,
            source="Open-Meteo Live API",
            last_updated=now_str,
        )
        _weather_cache[clean_district] = (now, result)
        return result
    except Exception as exc:
        return WeatherResponse(
            available=False,
            location=f"{clean_district}, Bihar",
            source="Open-Meteo Live API",
            last_updated=now_str,
            error_message=f"Live weather service is currently unavailable ({type(exc).__name__}).",
        )
