from __future__ import annotations
import httpx
from core.config import AppConfig


async def get_weather(config: AppConfig) -> dict:
    key = config.integrations.openweathermap.api_key
    city = config.user.location.city
    country = config.user.location.country
    units = config.integrations.openweathermap.units
    if not key:
        return {"error": "OpenWeatherMap API key missing"}
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": f"{city},{country}", "appid": key, "units": units}
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(url, params=params)
        r.raise_for_status()
        return r.json()
