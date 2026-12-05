"""Weather Service (Open-Meteo primary + MET Norway live fallback, 30-min cache).

Never invents live weather. If Open-Meteo is rate-limited or unreachable on
shared hosting IPs, falls back to the genuine MET Norway Locationforecast API.
If both live providers fail or WEATHER_MODE != 'open-meteo', returns
available=False with an informative error state.
"""

from collections import defaultdict
from datetime import datetime, timedelta, timezone
import time
import httpx

from app.core.config import get_settings
from app.schemas.weather import ForecastDay, WeatherResponse

USER_AGENT = "KisanSaathiAI/1.0 (https://github.com/abhhe/agritech)"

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

_CACHE_TTL_SECONDS = 1800
_weather_cache: dict[str, tuple[float, WeatherResponse]] = {}


def _build_warnings(forecast: list[ForecastDay]) -> list[str]:
    warnings: list[str] = []
    max_rain = max((f.rain_mm for f in forecast), default=0.0)
    max_temp = max((f.temp_max_c for f in forecast), default=0.0)
    if max_rain >= 30.0:
        warnings.append(f"Heavy rainfall ({max_rain:.1f} mm) forecast in next 3 days — check field drainage.")
    if max_temp >= 40.0:
        warnings.append(f"High temperature ({max_temp:.1f}°C) forecast — irrigate early morning or evening.")
    return warnings


async def _fetch_open_meteo(
    client: httpx.AsyncClient, lat: float, lon: float, clean_district: str, now_str: str
) -> WeatherResponse:
    resp = await client.get(
        "https://api.open-meteo.com/v1/forecast",
        headers={"User-Agent": USER_AGENT},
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

    return WeatherResponse(
        available=True,
        location=f"{clean_district}, Bihar",
        temperature_c=float(current.get("temperature_2m", 0.0)),
        humidity_pct=int(current.get("relative_humidity_2m", 0)),
        rainfall_mm=float(current.get("precipitation", 0.0)),
        wind_kmh=float(current.get("wind_speed_10m", 0.0)),
        condition="Live Forecast",
        warnings=_build_warnings(forecast),
        forecast=forecast,
        source="Open-Meteo Live API",
        last_updated=now_str,
    )


async def _fetch_met_no(
    client: httpx.AsyncClient, lat: float, lon: float, clean_district: str, now_str: str
) -> WeatherResponse:
    resp = await client.get(
        "https://api.met.no/weatherapi/locationforecast/2.0/compact",
        headers={"User-Agent": USER_AGENT},
        params={"lat": round(lat, 4), "lon": round(lon, 4)},
    )
    resp.raise_for_status()
    data = resp.json()
    series = data.get("properties", {}).get("timeseries", [])
    if not series:
        raise ValueError("Empty MET Norway timeseries")

    first = series[0].get("data", {})
    instant = first.get("instant", {}).get("details", {})
    next_1h = first.get("next_1_hours", {}).get("details", {})
    next_6h = first.get("next_6_hours", {}).get("details", {})
    rain_now = float(next_1h.get("precipitation_amount", next_6h.get("precipitation_amount", 0.0)) or 0.0)

    ist_offset = timedelta(hours=5, minutes=30)
    by_day: dict[str, dict[str, list[float]]] = defaultdict(lambda: {"temps": [], "rain": []})
    for entry in series[:72]:
        t_raw = entry.get("time", "")
        if not t_raw:
            continue
        dt_ist = datetime.fromisoformat(t_raw.replace("Z", "+00:00")) + ist_offset
        day_key = dt_ist.strftime("%Y-%m-%d")
        d_obj = entry.get("data", {})
        temp = d_obj.get("instant", {}).get("details", {}).get("air_temperature")
        if temp is not None:
            by_day[day_key]["temps"].append(float(temp))
        p_amt = d_obj.get("next_1_hours", {}).get("details", {}).get("precipitation_amount")
        if p_amt is not None:
            by_day[day_key]["rain"].append(float(p_amt))

    forecast: list[ForecastDay] = []
    for idx, day_key in enumerate(sorted(by_day.keys())[:3]):
        temps = by_day[day_key]["temps"] or [float(instant.get("air_temperature", 0.0))]
        rain_sum = round(sum(by_day[day_key]["rain"]), 1)
        forecast.append(
            ForecastDay(
                date=day_key,
                day_label=["Today", "Tomorrow", "Day After"][idx],
                temp_max_c=round(max(temps), 1),
                temp_min_c=round(min(temps), 1),
                rain_mm=rain_sum,
                condition="Rain Expected" if rain_sum >= 2.0 else "Clear / Partly Cloudy",
            )
        )

    wind_ms = float(instant.get("wind_speed", 0.0) or 0.0)
    return WeatherResponse(
        available=True,
        location=f"{clean_district}, Bihar",
        temperature_c=round(float(instant.get("air_temperature", 0.0) or 0.0), 1),
        humidity_pct=int(round(float(instant.get("relative_humidity", 0.0) or 0.0))),
        rainfall_mm=round(rain_now, 1),
        wind_kmh=round(wind_ms * 3.6, 1),
        condition="Live Forecast",
        warnings=_build_warnings(forecast),
        forecast=forecast,
        source="MET Norway Live API",
        last_updated=now_str,
    )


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
    last_exc: Exception | None = None
    async with httpx.AsyncClient(timeout=8.0) as client:
        for fetcher in (_fetch_open_meteo, _fetch_met_no):
            try:
                result = await fetcher(client, lat, lon, clean_district, now_str)
                _weather_cache[clean_district] = (now, result)
                return result
            except Exception as exc:
                last_exc = exc

    return WeatherResponse(
        available=False,
        location=f"{clean_district}, Bihar",
        source="Open-Meteo / MET Norway Live API",
        last_updated=now_str,
        error_message=f"Live weather service is currently unavailable ({type(last_exc).__name__ if last_exc else 'Error'}).",
    )
