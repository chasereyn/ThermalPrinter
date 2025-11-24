'''
File to generate the text for the morning report
'''

from dotenv import load_dotenv
load_dotenv()

import os
from datetime import datetime
from .utils import center_text, get_time_greeting, format_text
from .weather import get_weather_data, format_weather_section
from .markets import format_market_section
from .bible import format_bible_section
from .word_of_day import format_word_of_day_section
from .on_this_day import format_on_this_day_section
from .news import format_news_section

WIDTH = 48

def morning_report(date=None, fake_news=True, prod_mode=False):
    """
    Assembles a morning report text string formatted for 48-character wide thermal printer.
    Returns a single string with newlines.
    
    Args:
        date: datetime object to use for date-dependent functions (default: current date/time)
        fake_news: If True, use placeholder news instead of calling Grok (default: True)
        prod_mode: If True, include THINK section at the end (default: False)
    """
    # Use provided date or current date/time
    if date is None:
        date = datetime.now()
    
    report = []
    
    # Get weather data
    api_key = os.getenv('OPENWEATHER_API_KEY')
    weather_data = None
    if api_key:
        weather_data = get_weather_data(units="imperial", date=date)
    
    # Header - Time-appropriate greeting centered
    report.append('')
    greeting = get_time_greeting(date=date)
    # Handle multi-line greeting (e.g., "GOOD MORNING\nHAPPY SUNDAY")
    if '\n' in greeting:
        greeting_lines = greeting.split('\n')
        for line in greeting_lines:
            report.append(center_text(line))
    else:
        report.append(center_text(greeting))
    report.append('')
    
    # Date, time, and city
    date_str = date.strftime('%B %d, %Y')
    time_str = date.strftime('%I:%M %p')
    
    # Use city from weather data if available, otherwise use provided city
    if weather_data and 'city' in weather_data:
        city_display = weather_data['city']
    else:
        # Extract city name from city parameter
        city = os.getenv('CITY')
        city_display = city.split(',')[0] + ', ' + city.split(',')[-1] if ',' in city else city
    
    report.append(center_text(date_str))
    report.append(center_text(time_str))
    report.append(center_text(city_display))
    report.append('')
    report.append('')
    
    # WEATHER section - centered (only if API data is available)
    if weather_data:
        try:
            report.extend(format_weather_section(weather_data, WIDTH))
        except ValueError as e:
            report.append(f"  Weather data unavailable: {str(e)}")
        report.append('')
    else:
        # Show error message if weather data is not available
        report.append('')
        report.append('  Weather data unavailable.')
        report.append('  Check API key and connection.')
        report.append('')
    
    # MARKETS section
    report.append('-' * WIDTH)
    report.append('')
    report.append(center_text('MARKETS'))
    report.append('')
    # Add formatted market lines
    market_lines = format_market_section()
    report.extend(market_lines)
    report.append('')
    report.append('')
    
    # NEWS section
    report.append(center_text('TOP STORIES'))
    report.append('')
    # Add formatted news lines from Grok
    news_lines = format_news_section(fake_news=fake_news)
    report.extend(news_lines)
    report.append('')

    # ON THIS DAY section
    report.append(center_text('ON THIS DAY'))
    report.append('')
    # Add formatted On This Day lines
    history_lines = format_on_this_day_section(date=date)
    report.extend(history_lines)
    report.append('')

    # Word of the Day
    report.append('-' * WIDTH)
    report.append('')
    word_lines = format_word_of_day_section(date=date)
    report.extend(word_lines)
    report.append('')
    report.append('-' * WIDTH)
    
    # Bible Verse
    report.append('')
    # Add formatted Bible verse lines
    bible_lines = format_bible_section()
    report.extend(bible_lines)
    report.append('')
    
    # Goal Advancement Section
    report.append('')
    goal_prompt = 'What is one thing you will do today to advance toward your goal(s)?'
    goal_lines = format_text(goal_prompt, WIDTH)
    report.extend(goal_lines)
    report.append('')
    report.append('')
    report.append('_' * (WIDTH * 5 // 6))
    report.append('')
    report.append('')

    # Remember to Think (only in production mode)
    if prod_mode:
        report.append(center_text('** T H I N K **'))
        report.append('')
    
    # Join all sections with newlines
    return '\n'.join(report)

if __name__ == "__main__":
    print(morning_report())