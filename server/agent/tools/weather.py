import httpx
from pydantic import BaseModel, Field

from agent.tools.tool import Tool

# Open-Meteo is free and needs no API key.
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# Open-Meteo describes the sky with a number, the WMO weather code.
WEATHER_CODES = {
    0: "clear sky",
    1: "mainly clear",
    2: "partly cloudy",
    3: "overcast",
    45: "fog",
    48: "freezing fog",
    51: "light drizzle",
    53: "drizzle",
    55: "heavy drizzle",
    61: "light rain",
    63: "rain",
    65: "heavy rain",
    71: "light snow",
    73: "snow",
    75: "heavy snow",
    80: "light showers",
    81: "showers",
    82: "heavy showers",
    95: "thunderstorm",
    96: "thunderstorm with hail",
    99: "thunderstorm with heavy hail",
}


class WeatherArgs(BaseModel):
    city: str = Field(description="The name of the city, e.g. Islamabad")


def get_weather(args: WeatherArgs) -> str:
    try:
        # 1. Turn the city name into a latitude and longitude.
        places = httpx.get(
            GEOCODING_URL, params={"name": args.city, "count": 1}, timeout=10
        ).json()
        if not places.get("results"):
            return f"I couldn't find a city called {args.city}."
        place = places["results"][0]

        # 2. Ask for the weather there right now.
        forecast = httpx.get(
            FORECAST_URL,
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m,apparent_temperature,relative_humidity_2m,"
                "wind_speed_10m,weather_code",
            },
            timeout=10,
        ).json()
    except httpx.HTTPError as error:
        # The model gets text back either way, so it can tell the user.
        return f"The weather service didn't answer: {error}"

    now = forecast["current"]
    sky = WEATHER_CODES.get(now["weather_code"], "unknown conditions")
    return (
        f"{place['name']}, {place.get('country', '')} at {now['time']} local time: {sky}, "
        f"{now['temperature_2m']}°C (feels like {now['apparent_temperature']}°C), "
        f"humidity {now['relative_humidity_2m']}%, wind {now['wind_speed_10m']} km/h"
    )


weather_tool = Tool(
    name="get_weather",
    description="Get the current weather in a city",
    args=WeatherArgs,
    execute=get_weather,
)
