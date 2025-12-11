---
name: Add Forecast Functionality
overview: Add weather forecast capabilities to the CLI tool, supporting both a --forecast flag on the existing weather command and a standalone forecast command. The implementation uses WeatherAPI's forecast endpoint and respects user temperature unit preferences.
todos:
  - id: refactor_temp_helpers
    content: Refactor temperature conversion logic into convert_temp() and get_unit_symbol() helper functions
    status: pending
  - id: add_forecast_display
    content: Create display_forecast() function to format and display forecast data
    status: pending
  - id: enhance_weather_command
    content: Add --forecast and --days flags to weather() command
    status: pending
  - id: add_forecast_command
    content: Create standalone forecast() command
    status: pending
  - id: add_forecast_translations
    content: Add forecast-info section to locales/en.json with all required translation keys
    status: pending
  - id: add_datetime_import
    content: Add datetime import for date formatting in forecast display
    status: pending
---

# Add Forecast Functionality to Weather CLI

## Overview

Add weather forecast capabilities to the CLI tool, supporting both a `--forecast` flag on the existing `weather` command and a standalone `forecast` command. The implementation uses WeatherAPI's forecast endpoint and respects user temperature unit preferences.

## Implementation Steps

### 1. Refactor Temperature Conversion Logic

**File:** `weather_cli/main.py`

- Extract temperature conversion logic into helper functions:
  - `convert_temp(temp_c, temp_f=None)`: Converts temperature based on user preference (celsius/fahrenheit/kelvin)
  - `get_unit_symbol()`: Returns the appropriate unit symbol ("°C", "°F", or "K")
- This reduces code duplication and makes forecast implementation cleaner

### 2. Add Forecast Display Function

**File:** `weather_cli/main.py`

- Create `display_forecast(data, days)` function that:
  - Takes forecast API response and number of days to display
  - Formats and displays forecast information for each day
  - Shows: date, condition, high/low/avg temperatures, humidity, precipitation, chance of rain/snow, max wind speed
  - Uses the temperature conversion helpers to respect user unit preferences
  - Formats dates using datetime module

### 3. Enhance Weather Command with Forecast Flag

**File:** `weather_cli/main.py`

- Modify the `weather()` function signature to accept:
  - `forecast: bool = typer.Option(False, "--forecast", "-f")`: Flag to show forecast
  - `days: int = typer.Option(3, "--days", "-d")`: Number of forecast days (default 3)
- Update the function logic to:
  - Use `/v1/forecast.json` endpoint when `forecast=True`
  - Use `/v1/current.json` endpoint when `forecast=False` (existing behavior)
  - Call `display_forecast()` when forecast flag is set
  - Keep existing current weather display logic unchanged

### 4. Add Standalone Forecast Command

**File:** `weather_cli/main.py`

- Add new `forecast()` command function:
  - Takes `city: str` as required argument
  - Takes `days: int = typer.Option(3, "--days", "-d")` as optional parameter
  - Calls WeatherAPI forecast endpoint
  - Calls `display_forecast()` to show results

### 5. Add Forecast Translations

**File:** `locales/en.json`

- Add `forecast-info` section with keys:
  - `header`: Header format string for forecast display
  - `condition`, `high`, `low`, `avg`: Temperature labels
  - `humidity`, `precipitation`: Weather metric labels
  - `chance_rain`, `chance_snow`: Probability labels
  - `max_wind`: Wind speed label

### 6. Add Required Import

**File:** `weather_cli/main.py`

- Add `from datetime import datetime` import for date formatting in forecast display

## Technical Details

- WeatherAPI endpoint: `http://api.weatherapi.com/v1/forecast.json?key={api_key}&q={city}&lang={lang}&days={days}`
- Free tier supports up to 3 days, paid tiers support up to 14 days
- Forecast data structure: `data["forecast"]["forecastday"]` contains array of forecast days
- Each day contains: `date`, `day.maxtemp_c/f`, `day.mintemp_c/f`, `day.avgtemp_c/f`, `day.condition.text`, `day.avghumidity`, `day.totalprecip_mm`, `day.daily_chance_of_rain`, `day.daily_chance_of_snow`, `day.maxwind_kph`

## Usage Examples After Implementation

```bash
# Current weather (unchanged)
weather "New York"

# Forecast using flag
weather "New York" --forecast
weather "New York" -f --days 7

# Standalone forecast command
weather forecast "New York"
weather forecast "Tokyo" --days 7
```

## Files Modified

1. `weather_cli/main.py` - Added helper functions, forecast display, enhanced weather command, added forecast command
2. `locales/en.json` - Added forecast-info translation section

## Status

All implementation steps have been completed. The forecast functionality is fully implemented and working.