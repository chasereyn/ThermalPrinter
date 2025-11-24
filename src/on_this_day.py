'''
On This Day handling module for fetching and formatting historical events
'''

import requests
import random
from datetime import datetime
from .utils import center_text

WIDTH = 48


def get_on_this_day(date=None):
    """
    Fetch historical events from history.muffinlabs.com API.
    Free API, no key required.
    
    Args:
        date: datetime object (default: current date)
    
    Returns:
        Dict with 'date', 'url', and 'events' list or None if API call fails
    """
    try:
        # Use provided date or today's date if not provided
        if date is None:
            date = datetime.now()
        
        month = date.month
        day = date.day
        
        url = f"https://history.muffinlabs.com/date/{month}/{day}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        return {
            'date': data.get('date', ''),
            'url': data.get('url', ''),
            'events': data.get('data', {}).get('Events', [])
        }
    except Exception as e:
        print(f"On This Day API error: {e}")
        return None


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


def format_on_this_day_section(date=None):
    """
    Format On This Day historical event into report lines for specified width.
    Picks a random event from the given date's historical events.
    
    Args:
        date: datetime object (default: current date)
    
    Returns:
        List of formatted lines for the On This Day section
    """
    history_data = get_on_this_day(date=date)
    
    if history_data is None or not history_data.get('events'):
        return [
            '  Historical events unavailable.',
            '  Check connection.'
        ]
    
    # Pick a random event
    events = history_data['events']
    if not events:
        return [
            '  No historical events found',
            '  for this date.'
        ]
    
    event = random.choice(events)
    
    lines = []
    
    # Year and event text
    year = event.get('year', '')
    text = event.get('text', '')
    
    if year and text:
        # Format: "Year - Event text"
        year_prefix = f"{year} - "
        prefix_len = len(year_prefix)
        available_width = WIDTH - prefix_len
        
        # Format the text to fit within available width
        text_lines = format_text(text, available_width)
        
        # First line includes year prefix
        if text_lines:
            lines.append(f"{year_prefix}{text_lines[0]}")
            # Continuation lines are indented to match year prefix
            for line in text_lines[1:]:
                lines.append(f"{' ' * prefix_len}{line}")
    elif text:
        # No year, just text
        text_lines = format_text(text, WIDTH)
        lines.extend(text_lines)
    
    # Add first Wikipedia link if available
    links = event.get('links', [])
    if links and len(links) > 0:
        first_link = links[0].get('link', '')
        if first_link:
            lines.append('')
            # Format link with angle brackets
            lines.append(f"<{first_link}>")
    
    return lines

