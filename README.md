# Thermal Printer Morning Report

A Python project that generates and prints personalized morning reports to a thermal printer. Includes weather, markets, news, Bible verses, word of the day, and more.

## Setup

1. Install dependencies:
```bash
uv sync
```

2. Create a `.env` file with your API keys:
```
OPENWEATHER_API_KEY=your_key_here
XAI_API_KEY=your_key_here
CITY=San Francisco,CA,US
RASPBERRY_PI=false  # Set to true on Raspberry Pi
PROD=false  # Set to true for production (real news, THINK section)
HOST=127.0.0.1  # Server host address
```

## Usage

### Run the server:
```bash
python server.py
```

### Print morning report:
- Visit `http://localhost:8000/morning-report` in your browser
- Or run directly: `python print_morning_report.py`

### Test printer:
- Visit `http://localhost:8000/test` in your browser
- Or run directly: `python test.py`

## Features

- Weather forecasts (OpenWeatherMap)
- Market data (VOO, QQQ, BTC, TSLA, AAPL)
- News summaries (xAI Grok API)
- Bible verses
- Word of the day
- Historical events ("On This Day")
- Time-based greetings with holiday/moon phase detection
- QR codes for Wikipedia links

