'''
Server for the printer
Chase Reynolds
2025-11-09
'''

from dotenv import load_dotenv
load_dotenv()

import fastapi
import uvicorn
import textwrap
import os
from PIL import Image
from fastapi import UploadFile, File
from fastapi.exceptions import HTTPException
from src.weather import get_weather_data
from src.bible import get_bible_verse, format_bible_section
from src.utils import get_printer
from test import print_test
from print_morning_report import print_morning_report

WIDTH = 48

app = fastapi.FastAPI(
    title="Printer API",
    description="API for controlling and printing to RONGTA 80mm Series Printer",
    version="1.0.0"
)


@app.get("/")
def root():
    return {"message": "Printer server is running on port 8000. Use /docs to see the API documentation."}


@app.get("/test")
def test():
    """
    Test endpoint to print a test message to the thermal printer.
    Visit: http://localhost:8000/test
    """
    try:
        result = print_test()
        return result
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to print test: {str(e)}"
        }


@app.post("/quick-message")
def quick_message(message: str):
    printer = get_printer()
    for line in textwrap.wrap(message, width=48):
        printer.text(line + "\n")

    printer.cut()
    printer.close()

    return {"message": message}


@app.post("/quick-image")
def quick_image(image: UploadFile = File(...)):
    # Validate file type
    if not image.content_type in ["image/png", "image/jpeg"]:
        raise HTTPException(status_code=400, detail="Only PNG and JPG files are supported")
    
    # Open and process the image
    img = Image.open(image.file)
    
    # Calculate new height to preserve aspect ratio
    # Max width for 80mm printer is typically 576 pixels
    max_width = 576
    aspect_ratio = img.height / img.width
    new_height = int(max_width * aspect_ratio)
    
    # Resize image preserving aspect ratio
    img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
    
    # Convert to black and white for better printing
    img = img.convert("1")
    
    printer = get_printer()
    printer.image(img, impl="bitImageRaster")
    printer.cut()
    printer.close()
    return {"message": "Image printed successfully!"}


@app.get("/test-weather")
def test_weather(city: str = "San Francisco,CA,US"):
    """
    Test endpoint to verify OpenWeatherMap API key is working.
    Visit: http://localhost:8000/test-weather?city=San Francisco,CA,US
    """
    api_key = os.getenv('OPENWEATHER_API_KEY')
    
    if not api_key:
        return {
            "status": "error",
            "message": "OPENWEATHER_API_KEY environment variable not found",
            "hint": "Make sure you've set the OPENWEATHER_API_KEY environment variable"
        }
    
    try:
        weather_data = get_weather_data(api_key, city)
        
        if weather_data is None:
            return {
                "status": "error",
                "message": "Failed to fetch weather data",
                "api_key_present": True,
                "api_key_length": len(api_key)
            }
        
        return {
            "status": "success",
            "message": "Weather API key is working!",
            "city": weather_data.get('city'),
            "current_temp": weather_data.get('current_temp'),
            "current_condition": weather_data.get('current_condition'),
            "current_description": weather_data.get('current_description'),
            "hourly_forecasts": len(weather_data.get('hourly', [])),
            "evening_temp": weather_data.get('evening_temp'),
            "overnight_temp": weather_data.get('overnight_temp'),
            "has_precipitation": weather_data.get('has_precipitation'),
            "sample_hourly": weather_data.get('hourly', [])[:3] if weather_data.get('hourly') else []
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "api_key_present": True,
            "api_key_length": len(api_key) if api_key else 0
        }


@app.get("/test-bible")
def test_bible():
    """
    Test endpoint to verify Bible API is working.
    Tests with a preselected verse: Psalm 118:24
    Visit: http://localhost:8000/test-bible
    """
    preselected_verse = "Psalm 118:24"
    
    try:
        verse_data = get_bible_verse(preselected_verse)
        
        if verse_data is None:
            return {
                "status": "error",
                "message": "Failed to fetch Bible verse",
                "reference": preselected_verse
            }
        
        # Also test formatting
        formatted_lines = format_bible_section(preselected_verse)
        
        return {
            "status": "success",
            "message": "Bible API is working!",
            "reference": verse_data.get('reference'),
            "book": verse_data.get('book'),
            "text": verse_data.get('text'),
            "formatted_lines": formatted_lines,
            "formatted_preview": "\n".join(formatted_lines)
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "reference": preselected_verse
        }
        

@app.get("/morning-report")
def morning_report_endpoint():
    """
    Generate and print the morning report to the thermal printer.
    Uses PROD environment variable to determine if real news should be fetched.
    PROD=true: Uses real Grok API for news
    PROD=false or not set: Uses placeholder news
    
    Returns:
        JSON response with status and message
    """
    result = print_morning_report()
    return result


if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")
    uvicorn.run("server:app", host=host, port=8000, reload=True)