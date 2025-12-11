import typer
import time
from yaspin import yaspin
import requests
from dotenv import load_dotenv
import os
import json
from datetime import datetime

app = typer.Typer()
load_dotenv()

def load_translation():
    lang = os.getenv("TOOL_LANGUAGE", "en")
    try:
        with open(f"locales/{lang}.json", "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"Translation file for '{lang}' not found. Falling back to English.")
        with open("locales/en.json", "r", encoding="utf-8") as file:
            return json.load(file)

translations = load_translation()

api_key = os.getenv('API_KEY')
lang = os.getenv('TOOL_LANGUAGE', 'en')
temp_unit = os.getenv('TEMPERATURE_UNIT', 'celsius')

def convert_temp(temp_c, temp_f=None):
    """Convert temperature based on user preference"""
    if temp_unit.lower() == 'fahrenheit':
        return temp_f if temp_f is not None else (temp_c * 9/5) + 32
    elif temp_unit.lower() == 'kelvin':
        return round(temp_c + 273.15, 2)
    else:
        return temp_c

def get_unit_symbol():
    """Get the temperature unit symbol"""
    if temp_unit.lower() == 'fahrenheit':
        return "°F"
    elif temp_unit.lower() == 'kelvin':
        return "K"
    else:
        return "°C"

def display_forecast(data, days=3):
    """Display forecast information"""
    location = data["location"]
    forecast_days = data["forecast"]["forecastday"][:days]
    
    print("\n")
    print(translations["forecast-info"]["header"].format(
        name=location["name"],
        region=location["region"],
        country=location["country"]
    ))
    print("=" * 60)
    
    unit = get_unit_symbol()
    
    for day in forecast_days:
        date_obj = datetime.strptime(day["date"], "%Y-%m-%d")
        date_str = date_obj.strftime("%A, %B %d, %Y")
        
        max_temp = convert_temp(day["day"]["maxtemp_c"], day["day"]["maxtemp_f"])
        min_temp = convert_temp(day["day"]["mintemp_c"], day["day"]["mintemp_f"])
        avg_temp = convert_temp(day["day"]["avgtemp_c"], day["day"]["avgtemp_f"])
        
        print(f"\n📅 {date_str}")
        print(f"   {translations['forecast-info']['condition']}: {day['day']['condition']['text']}")
        print(f"   {translations['forecast-info']['high']}: {max_temp}{unit}")
        print(f"   {translations['forecast-info']['low']}: {min_temp}{unit}")
        print(f"   {translations['forecast-info']['avg']}: {avg_temp}{unit}")
        print(f"   {translations['forecast-info']['humidity']}: {day['day']['avghumidity']}%")
        print(f"   {translations['forecast-info']['precipitation']}: {day['day']['totalprecip_mm']} mm")
        print(f"   {translations['forecast-info']['chance_rain']}: {day['day']['daily_chance_of_rain']}%")
        print(f"   {translations['forecast-info']['chance_snow']}: {day['day']['daily_chance_of_snow']}%")
        print(f"   {translations['forecast-info']['max_wind']}: {day['day']['maxwind_kph']} km/h")
    
    print("\n")

def find_condition_in_forecast(data, condition_query, max_days=14):
    """Find the next day in forecast matching a condition"""
    forecast_days = data["forecast"]["forecastday"]
    condition_query_lower = condition_query.lower()
    
    for day in forecast_days:
        day_condition = day["day"]["condition"]["text"].lower()
        if condition_query_lower in day_condition:
            return day
    return None

def display_single_day_forecast(location, day):
    """Display forecast information for a single day"""
    print("\n")
    print(translations["when-info"]["found"].format(
        name=location["name"],
        region=location["region"],
        country=location["country"]
    ))
    print("=" * 60)
    
    unit = get_unit_symbol()
    date_obj = datetime.strptime(day["date"], "%Y-%m-%d")
    date_str = date_obj.strftime("%A, %B %d, %Y")
    
    max_temp = convert_temp(day["day"]["maxtemp_c"], day["day"]["maxtemp_f"])
    min_temp = convert_temp(day["day"]["mintemp_c"], day["day"]["mintemp_f"])
    avg_temp = convert_temp(day["day"]["avgtemp_c"], day["day"]["avgtemp_f"])
    
    print(f"\n📅 {date_str}")
    print(f"   {translations['forecast-info']['condition']}: {day['day']['condition']['text']}")
    print(f"   {translations['forecast-info']['high']}: {max_temp}{unit}")
    print(f"   {translations['forecast-info']['low']}: {min_temp}{unit}")
    print(f"   {translations['forecast-info']['avg']}: {avg_temp}{unit}")
    print(f"   {translations['forecast-info']['humidity']}: {day['day']['avghumidity']}%")
    print(f"   {translations['forecast-info']['precipitation']}: {day['day']['totalprecip_mm']} mm")
    print(f"   {translations['forecast-info']['chance_rain']}: {day['day']['daily_chance_of_rain']}%")
    print(f"   {translations['forecast-info']['chance_snow']}: {day['day']['daily_chance_of_snow']}%")
    print(f"   {translations['forecast-info']['max_wind']}: {day['day']['maxwind_kph']} km/h")
    print("\n")

@app.command()
def weather(
    city: str,
    forecast: bool = typer.Option(False, "--forecast", "-f", help="Show forecast instead of current weather"),
    days: int = typer.Option(3, "--days", "-d", help="Number of forecast days (1-3 for free tier, up to 14 for paid)")
):
    """
    Get current weather or forecast for a city.
    
    Examples:
    - weather "New York"                    # Current weather
    - weather "New York" --forecast         # 3-day forecast
    - weather "New York" -f --days 7       # 7-day forecast
    """
    spinner = yaspin()
    spinner.start()
    
    if forecast:
        # Use forecast endpoint
        res = requests.get(f"http://api.weatherapi.com/v1/forecast.json?key={api_key}&q={city}&lang={lang}&days={days}")
    else:
        # Use current weather endpoint
        res = requests.get(f"http://api.weatherapi.com/v1/current.json?key={api_key}&q={city}&lang={lang}")
    
    spinner.stop()
    data = res.json()
    
    if forecast:
        display_forecast(data, days)
    else:
        # Current weather display (existing logic)
        temp = convert_temp(data["current"]["temp_c"], data["current"]["temp_f"])
        feels_like = convert_temp(data["current"]["feelslike_c"], data["current"]["feelslike_f"])
        unit_symbol = get_unit_symbol()

        weather_data = {
            "name": data["location"]["name"],
            "region": data["location"]["region"],
            "country": data["location"]["country"],
            "lat": data["location"]["lat"],
            "lon": data["location"]["lon"],
            "localtime": data["location"]["localtime"],
            "temp": temp,
            "feels_like": feels_like,
            "temp_unit": unit_symbol,
            "condition": data["current"]["condition"]["text"],
            "humidity": data["current"]["humidity"],
            "pressure": data["current"]["pressure_mb"],
            "wind_speed": data["current"]["wind_kph"],
            "wind_dir": data["current"]["wind_dir"],
            "precipitation": data["current"]["precip_mm"],
            "uv_index": data["current"]["uv"]
        }

        print("\n")
        print(translations["weather-info"]["location"].format(**weather_data))
        print(translations["weather-info"]["localtime"].format(**weather_data))
        print(translations["weather-info"]["temperature"].format(**weather_data))
        print(translations["weather-info"]["condition"].format(**weather_data))
        print(translations["weather-info"]["humidity"].format(**weather_data))
        print(translations["weather-info"]["pressure"].format(**weather_data))
        print(translations["weather-info"]["wind"].format(**weather_data))
        print(translations["weather-info"]["precipitation"].format(**weather_data))
        print(translations["weather-info"]["uv"].format(**weather_data))
        print("\n")

@app.command()
def forecast(
    city: str,
    days: int = typer.Option(3, "--days", "-d", help="Number of forecast days (1-3 for free tier, up to 14 for paid)")
):
    """
    Get weather forecast for a city.
    
    Examples:
    - forecast "New York"           # 3-day forecast
    - forecast "Tokyo" --days 7      # 7-day forecast
    """
    spinner = yaspin()
    spinner.start()
    
    res = requests.get(f"http://api.weatherapi.com/v1/forecast.json?key={api_key}&q={city}&lang={lang}&days={days}")
    
    spinner.stop()
    data = res.json()
    display_forecast(data, days)

@app.command()
def when(
    city: str,
    condition: str = typer.Argument(..., help="Weather condition to search for (e.g., 'sunny', 'rain', 'cloudy')"),
    days: int = typer.Option(14, "--days", "-d", help="Maximum days to search (default 14)")
):
    """
    Find the next day in the forecast with a specific weather condition.
    
    Examples:
    - weather when "New York" "sunny"
    - weather when "Tokyo" "rain" --days 7
    """
    spinner = yaspin()
    spinner.start()
    
    res = requests.get(f"http://api.weatherapi.com/v1/forecast.json?key={api_key}&q={city}&lang={lang}&days={days}")
    
    spinner.stop()
    data = res.json()
    
    matching_day = find_condition_in_forecast(data, condition, days)
    
    if matching_day:
        display_single_day_forecast(data["location"], matching_day)
    else:
        print(f"\n{translations['when-info']['not_found'].format(condition=condition, days=days)}\n")

if __name__ == "__main__":
    app()
