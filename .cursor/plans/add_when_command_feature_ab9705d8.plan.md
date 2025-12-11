---
name: Add When Command Feature
overview: Add a `when` command that searches the forecast to find the next day matching a specific weather condition, displaying the full forecast details for that day.
todos:
  - id: add_find_condition_helper
    content: Create find_condition_in_forecast() helper function to search forecast days for matching condition
    status: completed
  - id: add_display_single_day
    content: Create display_single_day_forecast() helper function to display a single day forecast
    status: completed
  - id: add_when_command
    content: Add when() command that takes city and condition arguments, searches forecast, and displays matching day
    status: completed
    dependencies:
      - add_find_condition_helper
      - add_display_single_day
  - id: add_when_translations
    content: Add when-info section to locales/en.json with found and not_found messages
    status: completed
---

# Add When Command Feature

## Overview

Add a `when` command that allows users to search through the forecast to find the next day with a specific weather condition (e.g., "sunny", "rain", "cloudy"). The command will display the full forecast details for the first matching day.

## Implementation Steps

### 1. Add Helper Function to Find Condition in Forecast
**File:** `weather_cli/main.py`

- Create `find_condition_in_forecast(data, condition_query, max_days=14)` function:
  - Takes forecast API response, condition search query, and maximum days to search
  - Performs case-insensitive partial matching on condition text
  - Returns the first matching day object, or None if no match found
  - Searches through `data["forecast"]["forecastday"]` array

### 2. Add Helper Function to Display Single Day Forecast
**File:** `weather_cli/main.py`

- Create `display_single_day_forecast(location, day)` function:
  - Takes location data and a single forecast day object
  - Formats and displays forecast information for that day
  - Shows: date, condition, high/low/avg temperatures, humidity, precipitation, chance of rain/snow, max wind speed
  - Uses existing temperature conversion helpers (`convert_temp`, `get_unit_symbol`)
  - Formats date using datetime module
  - Uses translations from `when-info` section for header

### 3. Add When Command
**File:** `weather_cli/main.py`

- Add new `when()` command function:
  - Takes `city: str` as required argument
  - Takes `condition: str` as required positional argument (using `typer.Argument`)
  - Takes `days: int = typer.Option(14, "--days", "-d")` as optional parameter (default 14 to maximize search range)
  - Calls WeatherAPI forecast endpoint with specified days
  - Calls `find_condition_in_forecast()` to search for matching condition
  - If found: calls `display_single_day_forecast()` to show results
  - If not found: displays user-friendly error message using translation

### 4. Add When Translations
**File:** `locales/en.json`

- Add `when-info` section with keys:
  - `found`: Header message when condition is found (format string with location placeholders)
  - `not_found`: Error message when condition is not found (format string with condition and days placeholders)

## Technical Details

- WeatherAPI endpoint: `http://api.weatherapi.com/v1/forecast.json?key={api_key}&q={city}&lang={lang}&days={days}`
- Condition matching: Case-insensitive substring matching (e.g., "rain" matches "Rainy", "Light rain", "Heavy rain")
- Search order: Searches forecast days in chronological order, returns first match
- Default search range: 14 days (maximum for paid tier, covers free tier's 3 days)

## Usage Examples After Implementation

```bash
weather when "New York" "sunny"
weather when "Tokyo" "rain" --days 7
weather when "London" "cloudy"
weather when "Paris" "snow" --days 14
```

## Files to Modify

1. `weather_cli/main.py` - Add helper functions and when command
2. `locales/en.json` - Add when-info translation section

