'''
Utility functions for the printer
'''

from dotenv import load_dotenv
load_dotenv()

import os
import holidays
import ephem
from datetime import datetime
from escpos.printer import Win32Raw, Usb

WIDTH = 48

def center_text(text):
    """Center text within WIDTH characters."""
    padding = (WIDTH - len(text)) // 2
    return ' ' * padding + text


def get_moon_phase_message(date=None):
    """
    Returns a moon phase message if the given date is a new or full moon.
    
    Args:
        date: datetime object (default: current date/time)
    
    Returns:
        Moon phase message string (e.g., "FULL MOON") or None
    """
    try:
        if date is None:
            date = datetime.now()
        observer = ephem.Observer()
        observer.date = date
        
        moon = ephem.Moon(observer)
        phase = moon.phase  # Phase in degrees (0-360)
        
        # New moon: phase close to 0° (within 2 degrees)
        # Full moon: phase close to 180° (within 2 degrees)
        if phase < 2.0 or phase > 358.0:
            return "NEW MOON"
        elif 178.0 < phase < 182.0:
            return "FULL MOON"
    except Exception as e:
        print(f"Moon phase calculation error: {e}")
    
    return None


def get_holiday_message(date=None):
    """
    Returns a holiday message if the given date is a recognized holiday.
    
    Args:
        date: datetime object (default: current date/time)
    
    Returns:
        Holiday message string (e.g., "MERRY CHRISTMAS") or None
    """
    if date is None:
        date = datetime.now()
    us_holidays = holidays.UnitedStates(years=date.year)
    
    # Check if the date is a holiday
    holiday_name = us_holidays.get(date.date())
    
    if holiday_name:
        # Map holiday names to greeting messages
        holiday_messages = {
            "New Year's Day": "HAPPY NEW YEAR",
            "Martin Luther King Jr. Day": "HAPPY MLK DAY",
            "Presidents' Day": "HAPPY PRESIDENTS' DAY",
            "Memorial Day": "HAPPY MEMORIAL DAY",
            "Independence Day": "HAPPY 4TH OF JULY",
            "Labor Day": "HAPPY LABOR DAY",
            "Columbus Day": "HAPPY COLUMBUS DAY",
            "Veterans Day": "HAPPY VETERANS DAY",
            "Thanksgiving": "HAPPY THANKSGIVING",
            "Christmas Day": "MERRY CHRISTMAS",
            "Christmas": "MERRY CHRISTMAS",
        }
        
        # Try to find a custom message, otherwise use the holiday name
        message = holiday_messages.get(holiday_name)
        if message:
            return message
        
        # Fallback: format the holiday name
        return f"HAPPY {holiday_name.upper()}"
    
    return None


def get_time_greeting(date=None):
    """
    Returns an appropriate greeting based on the time of day.
    Morning: 5:00 AM - 11:59 AM
    Afternoon: 12:00 PM - 4:59 PM
    Evening: 5:00 PM - 4:59 AM
    If it's Sunday, includes "Happy Sunday" as well.
    If it's a holiday, includes the holiday message.
    
    Args:
        date: datetime object (default: current date/time)
    """
    if date is None:
        date = datetime.now()
    hour = date.hour
    is_sunday = date.weekday() == 6  # Monday is 0, Sunday is 6
    
    if 5 <= hour < 12:
        greeting = 'GOOD MORNING'
    elif 12 <= hour < 17:
        greeting = 'GOOD AFTERNOON'
    else:  # 17 (5 PM) to 4:59 AM
        greeting = 'GOOD EVENING'
    
    # Check for holidays and moon phases
    holiday_message = get_holiday_message(date=date)
    moon_message = get_moon_phase_message(date=date)
    
    # Build multi-line greeting if needed
    additional_messages = []
    
    if is_sunday:
        additional_messages.append('HAPPY SUNDAY')
    
    if holiday_message:
        additional_messages.append(holiday_message)
    
    if moon_message:
        additional_messages.append(moon_message)
    
    if additional_messages:
        return greeting + '\n' + '\n'.join(additional_messages)
    
    return greeting


def format_text(text, width=48):
    """
    Format text to fit within width, breaking at word boundaries.
    
    Args:
        text: The text to format
        width: Maximum width in characters (default: 48)
    
    Returns:
        List of formatted lines
    """
    lines = []
    words = text.split()
    current_line = []
    
    for word in words:
        # Check if adding this word would exceed width
        if current_line:
            test_line = ' '.join(current_line) + ' ' + word
        else:
            test_line = word
        
        if len(test_line) <= width:
            current_line.append(word)
        else:
            # Save current line and start new one
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
    
    # Add the last line
    if current_line:
        lines.append(' '.join(current_line))
    
    return lines


def get_printer():
    """
    Get printer instance based on RASPBERRY_PI environment variable.
    Returns Usb printer if RASPBERRY_PI=true, otherwise Win32Raw.
    
    Returns:
        Printer instance (Usb or Win32Raw)
    """
    raspberry_pi = os.getenv('RASPBERRY_PI', 'false').lower()
    if raspberry_pi in ['true', '1', 'yes']:
        return Usb(0x0fe6, 0x811e)
    else:
        return Win32Raw("RONGTA 80mm Series Printer")