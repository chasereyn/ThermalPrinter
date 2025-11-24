'''
News handling module for fetching and formatting news using xAI Grok API
'''

from dotenv import load_dotenv
load_dotenv()

import os
import requests
from .utils import format_text

WIDTH = 48


def get_news_from_grok(api_key, num_stories=4):
    """
    Fetch news summaries from xAI Grok API using the direct API endpoint.
    
    Args:
        api_key: xAI API key
        num_stories: Number of news stories to get (default: 4)
    
    Returns:
        List of news bullet points or None if API call fails
    """
    try:
        # Prompt Grok to get today's top news stories
        prompt = f"""Please provide {num_stories} brief bullet points about the most recent news stories from yesterday or early this morning only. 
Only include news that happened within the last 24 hours - nothing older.
Each bullet point should be concise and fit on 2 lines of 48 characters each.
Format as simple bullet points, one per line, starting with "• ".
Focus on breaking news and the most important recent developments from yesterday or early this morning.
Keep it quick and surface-level - don't go deep into research or analysis, just provide the key facts briefly so you can respond to the user quickly."""
        
        url = "https://api.x.ai/v1/responses"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        data = {
            "model": "grok-4-fast",
            "input": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "tools": [
                {
                    "type": "web_search"
                }
            ]
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        
        result = response.json()
        
        # Extract content from the response
        # The API response structure: result['output'] is a list
        # The message is at result['output'][1] (second item, type='message')
        # The text is at result['output'][1]['content'][0]['text']
        content = None
        if isinstance(result, dict) and 'output' in result:
            output = result['output']
            if isinstance(output, list) and len(output) > 1:
                # Find the message item (usually the second item)
                for item in output:
                    if isinstance(item, dict) and item.get('type') == 'message' and item.get('role') == 'assistant':
                        # Get content from the message
                        if 'content' in item and isinstance(item['content'], list) and len(item['content']) > 0:
                            # Find the output_text item
                            for content_item in item['content']:
                                if isinstance(content_item, dict) and content_item.get('type') == 'output_text':
                                    content = content_item.get('text')
                                    break
                        break
        
        if not content:
            print(f"Unexpected API response structure: {result}")
            return None
        
        # Parse bullet points from the response
        # Split by lines and filter for bullet points
        lines = content.strip().split('\n')
        bullet_points = []
        
        for line in lines:
            line = line.strip()
            # Look for bullet points (•, -, *, or numbered)
            if line.startswith('•') or line.startswith('-') or line.startswith('*'):
                # Remove the bullet and clean up
                text = line.lstrip('•-* ').strip()
                if text:
                    bullet_points.append(text)
            elif line and not line.startswith('#') and len(line) > 10:
                # If it's a substantial line without a bullet, add it
                bullet_points.append(line)
        
        return bullet_points[:num_stories] if bullet_points else None
        
    except Exception as e:
        print(f"Grok API error: {e}")
        return None


def format_news_section(fake_news=True):
    """
    Format news bullet points into report lines for specified width.
    
    Args:
        fake_news: If True, use placeholder news instead of calling Grok (default: True)
    
    Returns:
        List of formatted lines for the news section
    """
    # Use fake news by default (set fake_news=False to call Grok)
    if fake_news:
        news_items = [
            "Tech stocks rally on strong earnings reports",
            "Local weather service predicts mild winter ahead",
            "New study reveals benefits of morning routines",
            "City council approves new community center project"
        ]
    else:
        api_key = os.getenv('XAI_API_KEY')
        
        if not api_key:
            return [
                '  News unavailable.',
                '  XAI_API_KEY not set.'
            ]
        
        news_items = get_news_from_grok(api_key)
    
    if not news_items:
        return [
            '  News unavailable.',
            '  Check API key and connection.'
        ]
    
    lines = []
    
    for item in news_items:
        # Format each news item to fit width
        # Add bullet point prefix
        formatted_lines = format_text(item, WIDTH - 2)  # Account for "• " prefix
        
        for i, line in enumerate(formatted_lines):
            if i == 0:
                lines.append(f"• {line}")
            else:
                # Indent continuation lines
                lines.append(f"  {line}")
        lines.append('')
    
    return lines

