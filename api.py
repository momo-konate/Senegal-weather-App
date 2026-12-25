"""Appels aux API météo et astronomie."""
import requests

from config import TIMEZONE


def _get_json(url, params):
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json()


def get_solar_data(lat, lng, date):
    payload = _get_json("https://api.sunrise-sunset.org/v2",
                        {"lat": lat, "lng": lng, "date": date, "tz": TIMEZONE})
    if payload.get("status") == "ERROR":
        raise ValueError(payload.get("message", "Erreur API solaire"))
    return payload.get("results", payload)


def get_weather_data(lat, lng):
    return _get_json("https://api.open-meteo.com/v1/forecast", {
        "latitude": lat,
        "longitude": lng,
        "current": ("temperature_2m,relative_humidity_2m,apparent_temperature,"
                    "cloud_cover,pressure_msl,wind_speed_10m"),
        "hourly": "temperature_2m",
        "forecast_days": 2,
        "timezone": TIMEZONE,
    })
