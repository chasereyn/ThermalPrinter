'''
Word of the Day handling module for fetching and formatting daily words
'''

import requests
from datetime import datetime
from .utils import center_text

WIDTH = 48


def get_word_of_day(date=None):
    """
    Fetch Word of the Day from WOTD API (api.wotd.site/query).
    Free API, no key required.
    
    Args:
        date: datetime object or date string in DD-MM-YYYY format (default: today's date)
    
    Returns:
        Dict with 'word', 'definition', 'pos' (part of speech), and 'ipa' or None if API call fails
    """
    try:
        # Format date as DD-MM-YYYY
        if date is None:
            today = datetime.now()
            date_str = today.strftime('%d-%m-%Y')
        elif isinstance(date, datetime):
            date_str = date.strftime('%d-%m-%Y')
        else:
            date_str = date
        
        url = f"https://api.wotd.site/query?date={date_str}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        return {
            'word': data.get('word', ''),
            'definition': data.get('definition', ''),
            'pos': data.get('pos', ''),  # Part of speech
            'ipa': data.get('ipa', '')   # IPA pronunciation
        }
    except Exception as e:
        print(f"Word of the Day API error: {e}")
        return None


def format_word_text(text, width=48):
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


def format_word_of_day_section(date=None):
    """
    Format Word of the Day into report lines for specified width.
    
    Args:
        date: datetime object (default: current date)
    
    Returns:
        List of formatted lines for the Word of the Day section
    """
    word_data = get_word_of_day(date=date)
    
    if word_data is None:
        return [
            '  Word of the Day unavailable.',
            '  Check connection.'
        ]
    
    lines = []
    
    # Word (centered)
    lines.append(center_text(word_data['word'].upper()))
    lines.append('')
    
    # Part of Speech (if available)
    if word_data.get('pos'):
        lines.append(f"Part of Speech: {word_data['pos']}")
        lines.append('')
    
    # Definition
    if word_data.get('definition'):
        # Account for "Definition: " prefix (11 chars) when wrapping
        prefix_len = len("Definition: ")
        available_width = WIDTH - prefix_len
        definition_lines = format_word_text(word_data['definition'], available_width)
        for i, line in enumerate(definition_lines):
            if i == 0:
                lines.append(f"Definition: {line}")
            else:
                # Indent continuation lines to match "Definition: " length
                lines.append(f"{' ' * prefix_len}{line}")
        lines.append('')
    
    return lines

