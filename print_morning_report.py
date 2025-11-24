'''
Print morning report to thermal printer
Chase Reynolds
2025-11-09
'''

from dotenv import load_dotenv
load_dotenv()

import os
import re
from src.utils import get_printer
from src.morning_report import morning_report as generate_morning_report


def print_morning_report(date=None, fake_news=None, prod_mode=None):
    """
    Generate and print the morning report to the thermal printer.
    
    Args:
        date: datetime object to use for date-dependent functions (default: current date/time)
        fake_news: If True, use placeholder news instead of calling Grok (default: from PROD env var)
        prod_mode: If True, include THINK section (default: from PROD env var)
    
    Returns:
        dict: Status information about the print operation
    """
    try:
        # Determine fake_news and prod_mode based on PROD environment variable if not provided
        if fake_news is None or prod_mode is None:
            prod_env = os.getenv('PROD', 'false').lower()
            if fake_news is None:
                fake_news = prod_env not in ['true', '1', 'yes']
            if prod_mode is None:
                prod_mode = prod_env in ['true', '1', 'yes']
        
        # Generate the morning report text
        report_text = generate_morning_report(date=date, fake_news=fake_news, prod_mode=prod_mode)
        
        # Print to thermal printer
        printer = get_printer()
        
        # Process text line by line, replacing URLs in angle brackets with QR codes
        lines = report_text.split('\n')
        url_pattern = re.compile(r'<([^>]+)>')  # Matches <URL> pattern
        
        for line in lines:
            # Check if line contains a URL in angle brackets
            match = url_pattern.search(line)
            if match:
                url = match.group(1)
                # Split line into parts before and after the URL
                parts = url_pattern.split(line)
                
                # Print text before the URL
                if parts[0]:
                    printer.text(parts[0] + '\n')
                
                # Print QR code for the URL (centered, size 8)
                printer.set(align='center')
                printer.qr(url, size=8, native=True)
                printer.text('\n')
                # Reset alignment to left for subsequent text
                printer.set(align='left')
                
                # Print text after the URL (if any)
                if len(parts) > 2 and parts[2]:
                    printer.text(parts[2] + '\n')
            else:
                # No URL in this line, print normally
                printer.text(line + '\n')
        
        printer.cut()
        printer.close()
        
        return {
            "status": "success",
            "message": "Morning report printed successfully!",
            "fake_news": fake_news,
            "prod_mode": prod_mode
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to print morning report: {str(e)}"
        }


if __name__ == "__main__":
    result = print_morning_report()
    print(f"Morning report print: {result['status']}")
    if result['status'] == 'success':
        print(f"Fake news: {result['fake_news']}")
        print(f"Prod mode: {result['prod_mode']}")
    else:
        print(f"Error: {result['message']}")

