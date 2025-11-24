'''
Bible handling module for fetching and formatting Bible verses
'''

import os
import requests
import random
from .utils import center_text, format_text

WIDTH = 48


def load_verses_from_file(filename='verses.txt'):
    """
    Load Bible verse references from a text file.
    Each line should contain one verse reference.
    Looks for the file in the project root (one level up from src/).
    
    Args:
        filename: Path to the verses file (default: 'verses.txt')
    
    Returns:
        List of verse references, or empty list if file not found
    """
    verses = []
    try:
        # Get the directory where this script is located (src/)
        script_dir = os.path.dirname(os.path.abspath(__file__))
        # Go up one level to project root
        project_root = os.path.dirname(script_dir)
        file_path = os.path.join(project_root, filename)
        
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                verse = line.strip()
                if verse:  # Skip empty lines
                    verses.append(verse)
    except FileNotFoundError:
        print(f"Warning: {filename} not found in project root. Using default verses.")
        # Fallback to a default verse if file not found
        verses = ["Psalm 118:24"]
    except Exception as e:
        print(f"Error reading {filename}: {e}")
        verses = ["Psalm 118:24"]
    
    return verses


# Load verses from file
POPULAR_VERSES = load_verses_from_file()


def get_bible_verse(reference=None):
    """
    Fetch a Bible verse from bible-api.com.
    
    Args:
        reference: Bible verse reference (e.g., "Psalm 118:24" or "John 3:16")
                  If None, selects a random verse from popular verses
    
    Returns:
        Dict with 'text', 'reference', and 'book' or None if API call fails
    """
    if reference is None:
        reference = random.choice(POPULAR_VERSES)
    
    try:
        # Format reference for API (replace spaces with +)
        api_reference = reference.replace(" ", "+")
        url = f"https://bible-api.com/{api_reference}"
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        return {
            'text': data.get('text', ''),
            'reference': data.get('reference', reference),
            'book': data.get('book', {}).get('name', '')
        }
    except Exception as e:
        print(f"Bible API error: {e}")
        return None


def format_bible_section(reference=None):
    """
    Format Bible verse into report lines for specified width.
    
    Args:
        reference: Bible verse reference (default: None for random verse)
    
    Returns:
        List of formatted lines for the Bible section
    """
    verse_data = get_bible_verse(reference)
    
    if verse_data is None:
        return [
            '  Bible verse unavailable.',
            '  Check connection.'
        ]
    
    lines = []
    
    # Format the verse text using utility function
    verse_lines = format_text(verse_data['text'], WIDTH)
    
    # Add quotes around the verse
    for i, line in enumerate(verse_lines):
        if i == 0:
            lines.append(f'"{line}')
        elif i == len(verse_lines) - 1:
            lines.append(f'{line}"')
        else:
            lines.append(line)
    
    lines.append('')
    
    # Add reference (centered)
    lines.append(center_text(verse_data['reference']))
    
    return lines

