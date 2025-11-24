'''
Weather handling module for fetching and formatting weather data
'''

import os
import requests
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()


def get_weather_symbol(condition_code):
    """Map OpenWeather condition codes to text symbols."""
    # Weather condition codes from OpenWeatherMap
    if condition_code in [800]:  # Clear sky
        return '*'
    elif condition_code in [801, 802]:  # Few/Scattered clouds
        return '~'
    elif condition_code in [803, 804]:  # Broken/Overcast clouds
        return '='
    elif condition_code in [300, 301, 302, 310, 311, 312, 313, 314, 321, 500, 501, 502, 503, 504, 511, 520, 521, 522, 531]:  # Rain
        return 'R'
    elif condition_code in [200, 201, 202, 210, 211, 212, 221, 230, 231, 232]:  # Thunderstorm
        return 'T'
    elif condition_code in [600, 601, 602, 611, 612, 613, 615, 616, 620, 621, 622]:  # Snow
        return 'S'
    elif condition_code in [701, 711, 721, 731, 741, 751, 761, 762, 771, 781]:  # Mist/Fog
        return 'F'
    else:
        return '='


def format_condition(description):
    """Format weather condition description to fit width."""
    # Capitalize and truncate if needed
    formatted = description.title()
    if len(formatted) > 15:
        formatted = formatted[:12] + '...'
    return formatted


def get_weather_data(units="imperial", date=None):
    """
    Fetch weather data from OpenWeatherMap API.
    Returns dict with current, hourly, and daily forecast data.
    Falls back to None if API call fails.
    
    Args:
        units: Temperature units (default: "imperial")
        date: datetime object for reference time (default: current time)
    """
    try:
        if date is None:
            date = datetime.now()
        
        base_url = "https://api.openweathermap.org/data/2.5"
        
        # Get current weather
        current_url = f"{base_url}/weather"
        current_params = {
            "q": os.getenv('CITY'),
            "appid": os.getenv('OPENWEATHER_API_KEY'),
            "units": units
        }
        current_response = requests.get(current_url, params=current_params, timeout=10)
        current_response.raise_for_status()
        current_data = current_response.json()
        
        # Get forecast (5-day, 3-hour intervals)
        forecast_url = f"{base_url}/forecast"
        forecast_params = {
            "q": os.getenv('CITY'),
            "appid": os.getenv('OPENWEATHER_API_KEY'),
            "units": units
        }
        forecast_response = requests.get(forecast_url, params=forecast_params, timeout=10)
        forecast_response.raise_for_status()
        forecast_data = forecast_response.json()
        
        # Extract hourly forecasts (next 6-8 hours)
        hourly_forecasts = []
        now = date
        for item in forecast_data.get('list', [])[:8]:  # Get first 8 (24 hours of 3-hour intervals)
            dt = datetime.fromtimestamp(item['dt'])
            if dt >= now:
                hourly_forecasts.append({
                    'time': dt,
                    'temp': round(item['main']['temp']),
                    'condition': item['weather'][0]['main'],
                    'condition_code': item['weather'][0]['id'],
                    'description': item['weather'][0]['description'],
                    'precipitation': item.get('rain', {}).get('3h', 0) + item.get('snow', {}).get('3h', 0)
                })
        
        # Get daily summary (rest of day)
        daily_items = forecast_data.get('list', [])[3:8]  # Skip first few, get rest of day
        evening_temp = None
        overnight_temp = None
        has_precipitation = False
        total_precip = 0
        
        for item in daily_items:
            temp = round(item['main']['temp'])
            precip = item.get('rain', {}).get('3h', 0) + item.get('snow', {}).get('3h', 0)
            if precip > 0:
                has_precipitation = True
                total_precip += precip
            
            dt = datetime.fromtimestamp(item['dt'])
            hour = dt.hour
            if 18 <= hour < 22 and evening_temp is None:
                evening_temp = temp
            elif hour >= 22 or hour < 6:
                if overnight_temp is None:
                    overnight_temp = temp
        
        return {
            'city': current_data['name'],
            'current_temp': round(current_data['main']['temp']),
            'current_condition': current_data['weather'][0]['main'],
            'current_description': current_data['weather'][0]['description'],
            'current_code': current_data['weather'][0]['id'],
            'hourly': hourly_forecasts[:6],  # Next 6 hours
            'evening_temp': evening_temp,
            'overnight_temp': overnight_temp,
            'has_precipitation': has_precipitation,
            'precipitation_amount': round(total_precip, 2)
        }
    except Exception as e:
        print(f"Weather API error: {e}")
        return None


def format_weather_section(weather_data, width=48):
    """
    Format weather data into report lines for specified width.
    Requires weather_data from API - no fallback data.
    
    Args:
        weather_data: Weather data dict from get_weather_data()
        width: Width of the report in characters (default: 48)
    """
    def center_text(text):
        """Center text within width characters."""
        padding = (width - len(text)) // 2
        return ' ' * padding + text
    
    if weather_data is None:
        raise ValueError("Weather data is required - API call failed or no API key provided")
    
    lines = []
    
    # Hourly forecast
    lines.append(center_text('Hourly Forecast'))
    lines.append('')
    
    if not weather_data.get('hourly'):
        lines.append('  No hourly forecast available')
    else:
        for forecast in weather_data['hourly']:
            time = forecast['time']
            hour_str = time.strftime('%I %p').lstrip('0')
            # Pad to 5 characters to align single-digit and double-digit hours
            hour_str_padded = f"{hour_str:>5}"
            temp = forecast['temp']
            condition = format_condition(forecast['description'])
            
            # Format: " 10 AM:  62°F  Clear" or "  1 PM:  62°F  Clear"
            line = f" {hour_str_padded}:  {temp}°F  {condition}"
            lines.append(line)
    
    lines.append('')
    
    # Rest of day
    lines.append(center_text('Rest of Day'))
    lines.append('')
    
    if weather_data.get('evening_temp'):
        lines.append(f"  Evening: {weather_data['evening_temp']}°F")
    
    if weather_data.get('overnight_temp'):
        lines.append(f"  Overnight: {weather_data['overnight_temp']}°F")
    
    # Precipitation
    if weather_data.get('has_precipitation'):
        precip = weather_data.get('precipitation_amount', 0)
        if precip > 0:
            lines.append(f"  Precipitation: {precip}mm expected")
        else:
            lines.append('  Precipitation: Possible')
    else:
        lines.append('  Precipitation: None expected')
    
    return lines

